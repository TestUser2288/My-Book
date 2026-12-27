# Introduction: statistics or machine learning?

> "A good model is not the one that explains the past best, but the one that is least wrong about what it has not seen yet."

## Where Volume II left us

Volume II taught you to **build and interpret models**: a regression line, a logistic model, a survival model, a forecast. The central question was: *what do the data say about the mechanism that produced them?* A coefficient had a meaning, a confidence interval had another, and the assumptions of the model were checked with diagnostics.

This volume shifts the question slightly. The owner of a shop does not only want to know *why* some customers leave; she wants to **spot, this month, the ones who are about to leave**, so that she can write to them before it is too late. She is not asking for a coefficient: she is asking for a list, and a reason to trust it.

> 💡 **Intuition.** To explain is to look **backward**: to understand what happened. To predict is to look **forward**: to announce what has not taken place yet. The first is judged by the quality of the understanding, the second by the quality of the announcements, *checked on cases that the model has never seen*. The two approaches use the same mathematics; they do not set the same requirement.

## Explain or predict?

### Two questions about the same data

Take the shop's twelve thousand customers (introduced in the next section) and one question: *will the customer leave within 90 days?* There are two ways to answer it.


- **The explanatory approach** (Volume II, section 2.2): fit a logistic model and **read its coefficients**. Here, 30 more days without an order multiply the odds of leaving by about 1.17 (by 1.94 for one standard deviation of recency, that is, 124 days), "all else being equal", with a confidence interval and assumptions that we check. The object that matters is the coefficient.
- **The predictive approach**: the values of the coefficients do not matter. We set aside a quarter of the customers, fit a model on the other three quarters, then **measure its quality on the customers set aside**. The object that matters is the score on new cases (here the AUC, which is 0.5 for a worthless model and 1 for a perfect one: section 5.1).

The result of the second approach is instructive. On the customers set aside, the logistic model reaches an AUC of **0.87** and a model made of boosted trees (chapter 2) reaches **0.90**: both are useful, but the second ranks the customers better. Notice too what the same models do on the customers used to fit them: there, the AUC of boosting climbs to 0.99, while that of the logistic model stays at 0.87. The 0.99 is a compliment the model pays itself; only the 0.90, on customers it has never seen, is an honest measurement, and the gap between the two is the sign that a flexible model can partly **learn by heart** (chapter 1, section 1.3). Nor could boosting give us "the" coefficient of recency: its predictions come out of a hundred trees, not out of a formula. This is the central tradeoff of the volume: **accurate predictions are often paid for with a loss of readability**, which we will learn to make up for (chapter 5, section 5.3).

### Two cultures that meet

Both approaches are equally old, but they grew up in different cultures. The table below is a **useful caricature**: in practice, good projects borrow from both.

| | Statistics (Volume II) | Machine learning (Volume III) |
|---|---|---|
| **Typical question** | What is the effect of this variable? Is this difference due to chance? | What will this customer be worth tomorrow? Is this order fraudulent? |
| **Goal** | understand a mechanism, quantify an uncertainty | predict new cases, as accurately as possible |
| **Assumptions** | an explicit probability model (normality, independence, linearity…) | few assumptions about the shape; we only assume cases **drawn from the same source** |
| **Evaluation** | tests, confidence intervals, residual diagnostics | **score on data never seen before** (test set, cross-validation) |
| **Interpretability** | built in: a coefficient has a meaning | to be rebuilt: importances, local explanations |
| **Data** | a few hundred to a few thousand rows, a few chosen variables | thousands to millions of rows, dozens of variables, some with no obvious meaning |
| **Main risk** | a misspecified model, false assumptions | **overfitting** and **data leakage** |

These two worlds have more in common than people say. Regularization (Volume II, section 1.5), cross-validation (Volume II, section 1.4.3) and logistic regression (Volume II, section 2.2) are already machine learning tools. Conversely, a predictive model that nobody dares to explain will not be used: interpretability and fairness are part of the evaluation, not a luxury (chapter 5).

> ⚠️ **To predict is not to explain, and even less to cause.** A model that predicts customer churn well does not say that *changing* the recency would change the churn. Knowing which action would trigger the desired effect is a causal question, treated in Volume II (chapter 7, optional). We will repeat it every time the temptation is strong.

## Who is this volume for?

For readers of Volumes I and II, or for those who have an equivalent background: basic statistics (confidence intervals, tests, bootstrap), linear and logistic regression, a little algebra and calculus, and some practice of Python. Each time a result from the earlier volumes is used, we say so ("Volume II, section 2.2"), so that you can go back and reread it.

| What you need to know | Where to review it |
|---|---|
| Gradient, gradient descent | Volume I, section 1.3 (especially 1.3.3) |
| Law of large numbers, central limit theorem | Volume I, section 2.4 |
| Confidence intervals, bootstrap | Volume I, section 3.3 (especially 3.3.5) |
| Hypothesis tests, p-values, multiple testing | Volume I, sections 3.4 and 3.5 |
| pandas, charts | Volume I, sections 4.4 and 4.5 |
| Linear regression, overfitting, information criteria, cross-validation | Volume II, sections 1.1 and 1.4 |
| Regularization (Ridge, Lasso) | Volume II, section 1.5 |
| Logistic regression, ROC and AUC | Volume II, section 2.2 |
| PCA, clustering (k-means) | Volume II, sections 3.1 and 3.3 |

## The map of the volume

The volume has **five main chapters**, which follow the life cycle of a project, and **four optional extra chapters**. Each chapter has its counterpart in the volume's **Exercises and Applications Workbook**.

```text
   1. WORKFLOW            2. MODELS                 3. WITHOUT LABELS
   frame, split,          from linear models        group, summarize,
   validate, compare      to boosted trees          reduce the dimension
          │                      │                         │
          └──────────┬───────────┴─────────────────────────┘
                     ▼
   4. FEATURES AND IMBALANCE               5. EVALUATION, CALIBRATION, INTERPRETABILITY
   prepare the data, create features,      measure properly, reliable probabilities,
   handle rare classes                     explain, stay fair

   ➕ Optional: Chapter 6: Anomaly and Fraud Detection
               Chapter 7: Recommender Systems
               Chapter 8: Semi-Supervised and Active Learning
               Chapter 9: Foundations of Reinforcement Learning

   Workbook: the volume project (a complete pipeline on a real dataset) and the self-assessment
```

| Chapter | Central question | You will be able to… |
|---|---|---|
| **1. The machine learning workflow** | How do we know that a model will work on new cases? | frame a problem, split the data, validate without cheating, compare with a baseline |
| **2. Supervised learning** | Which family of models should we choose, and why? | use linear models, trees, forests and gradient boosting, and understand their strengths and limits |
| **3. Unsupervised learning** | What do we do when there is nothing to predict? | validate a clustering, reduce the dimension, visualize |
| **4. Features and imbalance** | How do we prepare the data, and what if the event is rare? | encode, transform, create features, weight or resample |
| **5. Evaluation and interpretability** | Is my model good, reliable, understandable, fair? | choose the right metric, calibrate, explain (SHAP, LIME), detect biases |
| ➕ **6. Anomalies and fraud** | How do we spot what is very rare, without always knowing what it looks like? | use isolation forests, densities, autoencoders |
| ➕ **7. Recommendation** | Which product should we offer to which customer? | build and evaluate a recommender system |
| ➕ **8. Semi-supervised and active learning** | How do we learn when labels are expensive? | make use of unlabeled data and choose what to label |
| ➕ **9. Reinforcement learning** | How do we learn by acting? | reason with multi-armed bandits and Q-learning |
| **Workbook: project** | Can we put it all together on a real dataset? | carry out a complete pipeline from start to finish |

> 🧭 **The extra chapters.** Chapters 6 to 9, along with every section marked ➕, are **optional**: you can read the first five chapters without them. They are there for those who want to go further.

## Six ideas that run through the whole volume

Before we start, here are six ideas that run through every chapter. They are worth more than any formula.

1. **Generalization is the only goal.** A model has value only on cases it has never seen. Fitting the training data perfectly proves nothing, and can even be a bad sign (chapter 1).
2. **The test set is sacred.** We set it aside at the very beginning, touch it only once, at the end, and tune nothing with it. Each time we look at it before we have finished, it becomes a little less reliable.
3. **Data leakage is pitfall number one.** A model can get a magnificent score because it had access, directly or not, to what it is supposed to predict. The trap is discreet and its effects are spectacular: it is detected by method, not by instinct.
4. **A baseline before sophistication.** Before trying a complex model, we measure what a silly rule (always predict the majority class) and a simple model can do. A complex model that does no better has no place.
5. **The metric must fit the decision.** There is no "good metric" in the absolute: if a missed fraud costs a hundred times more than a false alarm, the measure must reflect it (chapter 5).
6. **Interpretability and fairness are part of the evaluation.** An accurate model that we can neither explain nor control, or that treats groups of customers differently without a valid reason, is not a good model (chapter 5).

## How to work with this volume

### A book, and its workbook

This volume is made of **two books that go together**:

- **the book** (the one you are reading) explains the ideas: intuition, an example worked by hand, a proof when it sheds light, pitfalls, a summary;
- **the Exercises and Applications Workbook** contains everything you practice on: solved exercises, guided applications on data, and the project that closes the volume, with its self-assessment.

The book points to the workbook with a line at the end of the relevant sections:

> 📒 **Practice.** Workbook, chapter 2: application 2.1, exercises 2.1 to 2.4.

Read the section in the book first; then, if you want the idea to stick, move on to the workbook. You can also read the book on its own: nothing that is essential to understanding has been moved out.

### The rhythm of a section

For each concept: an **intuition**, a **tiny example worked by hand**, the **proof** when it sheds light, the **pitfalls**, then a **summary**. The callouts have fixed symbols:

| Callout | Role |
|---|---|
| 💡 **Intuition** | the idea in everyday language |
| 📐 **Proof** | the rigorous reasoning (you can skip it on a first reading) |
| ⚠️ **Pitfall** | the classic mistake and how to avoid it |
| 🧪 **Experiment / remark** | a simulation or a comment |
| ✅ **Key takeaways** | the summary of the section |
| 🧭 **Guide** | a reading guide, or an optional section |
| 📒 **Practice** | the pointer to the exercises and applications in the workbook |

### The code in this book

This is not a programming book: code appears only when it helps you understand, typically a short call that shows how to ask a library for a model. Formulas, proofs and algorithms are explained in mathematics and in plain English. The figures, simulations and numerical checks are indeed produced by code, but that code is **hidden** in the sources: it is run every time the book is built, so that **every number quoted is reproducible**. The full versions are in the workbook and in the book's repository.

### Simulated data, and a real dataset

The shop's data are **simulated**, as in the earlier volumes. This is a deliberate choice: when we simulate, we know the **truth** (which variables matter, how they interact), which lets us check that a method recovers it, or understand why it recovers it poorly. At the end of the important studies, we reveal what had been programmed. But reality is rougher: this is why we also use a **real, public dataset** (30,000 customers of a bank, next section), for which nobody knows the truth.

> ⚠️ **Simulated does not mean easy.** A simulated dataset is *cleaner* than reality. When you apply these methods to real datasets, expect more cleaning and checking (Volume I, workbook, volume project, step 1).

### Reproducing a machine learning result

The models in this volume involve chance (splitting the data, trees drawn at random, initializations). We **always** fix the seeds (`random_state=0`): this is what makes the book reproducible. But two things escape this control: the **versions of the libraries** (an optimization algorithm that changes, a rounding) and **parallel computing**. It is therefore normal for your results to differ by a few units in the last decimal; a conclusion that changed from one version to the next would not be a conclusion. In your own work, always record the versions, the seed and the data split along with the results: without them, nobody can reproduce what you found.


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


Out of 60,000 orders, 486 are fraudulent (0.81%), split into 287 frauds of type 1 and 199 of type 2. Here, the rule "no order is fraudulent" is right in 99.2% of the cases: **accuracy** (the proportion of correct answers) is a misleading measure, which motivates part of chapter 5.

## The purchases: `interactions.csv` and `products_ml.csv`

`interactions.csv` is in **long format**: one row for each (customer, product) pair with at least one purchase. The columns are `customer_id`, `product_id`, `purchases` and `rating` (a rating from 1 to 5, given for only about one row in four). `products_ml.csv` describes the 150 products: `category` (A to D), `price` in \$ and `is_new` (1 for recent products).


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


Out of 30,000 customers, 6,636 (22.1%) default. The status of the latest repayment is very informative: 50.3% of the customers who were already late in September default, against 13.8% of the others. This dataset also contains **sensitive attributes** (sex, marital status, age, level of education): this is why we will use it for the optional section on fairness (section 5.4), with all the care that the subject calls for.

## The datasets that ship with scikit-learn

The scikit-learn library also ships with **real, classic** datasets, so they are available offline. The first two are used in a few illustrations; the other two are there for you to practice on:

| Dataset | Contents | Used in |
|---|---|---|
| `load_digits` | 1,797 images, 8 × 8 pixels, of handwritten digits | dimensionality reduction (chapter 3), semi-supervised learning (chapter 8) |
| `load_breast_cancer` | 569 tumors, 30 measurements, benign or malignant | workbook: checking the installation, exercise 4.14 |
| `load_wine` | 178 wines, 13 chemical measurements, 3 grape varieties | to explore on your own (classification) |
| `load_diabetes` | 442 patients, 10 variables, progression of the disease | to explore on your own (regression) |


## The working environment

This volume uses the tools of the earlier volumes, with machine learning libraries on top. Here are the installation commands (not run here: they install packages on *your* machine). The first four packages are **pinned** to the version that produced the outputs of the book.

```bash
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


---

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


Of the 12,000 customers, **14.0%** have left (about 1,685): the problem is **imbalanced** (we will come back to this in chapter 4), and four features have missing values, for 12% to 15% of the customers depending on the feature (the average order value is missing for 1,630 customers, who placed no order). Throughout the chapter, two deliberately very different models serve as a common thread: a **logistic regression** (the model of Volume II, section 2.2) and a **gradient boosting** model (an ensemble of trees, studied in detail in section 2.4: here we use it as a high-performing black box). They play the part of two "candidates" to be compared rigorously.

> 🧭 **How to read this chapter.** The code that produces the figures and the numbers quoted is **run but hidden**: the book shows only short excerpts when they help you understand. The complete applications, with all their code, are in the **workbook**.


## 1.1 Framing the problem and splitting the data

Before any algorithm is chosen, a machine learning project starts with three decisions that weigh more than any hyperparameter: **what we predict** (and for which row of the table), **from what information** (and at what moment), and **how we will judge the result**. This section sets up the mathematical framework, then shows why we set data aside and how a framing mistake, **data leakage**, can make an unusable model look like an excellent one.

### 1.1.1 A tiny example, entirely by hand

Eight customers of the shop, one feature (the number of days since the last order), and a model that gives each customer a **probability of churn** $\hat p$:

| Customer | Recency (days) | Left? ($y$) | Predicted probability $\hat p$ |
|---|---:|---:|---:|
| A | 20 | 0 | 0.05 |
| B | 35 | 0 | 0.10 |
| C | 60 | 0 | 0.20 |
| D | 90 | 1 | 0.30 |
| E | 120 | 0 | 0.40 |
| F | 150 | 1 | 0.60 |
| G | 200 | 1 | 0.80 |
| H | 300 | 1 | 0.90 |

How can we tell whether this model is good? It depends on **what we call "good"**. Here are three measures, computed by hand.

**The error rate.** Let us predict "left" when $\hat p>0.5$. The model predicts that F, G and H leave and that the others stay. It is wrong only about D (left, predicted to stay): 7 correct answers out of 8, that is, an **accuracy** of $7/8=0.875$.

**The log loss.** It punishes a probability that is confident and wrong far more than one that is cautious and wrong:
$$\mathrm{LL}=-\frac18\sum_{i=1}^8\bigl[y_i\ln\hat p_i+(1-y_i)\ln(1-\hat p_i)\bigr].$$
The eight terms $-\ln(\text{probability given to what really happened})$ are: A $-\ln0.95=0.051$; B $0.105$; C $0.223$; D $-\ln0.3=1.204$; E $-\ln0.6=0.511$; F $-\ln0.6=0.511$; G $0.223$; H $0.105$. Their sum is $2.934$, hence $\mathrm{LL}=2.934/8\approx0.367$. Notice that **D alone accounts for 41%** of the total: the model was fairly sure that D would stay (it gave them a 30% risk), and D left.

**The AUC.** It is the probability that a customer who left, drawn at random, was given a **higher** probability than a customer who stayed, drawn at random. There are $4\times4=16$ pairs (left, stayed). Customer D (0.30) beats A, B and C but not E: 3 pairs won out of 4. F, G and H (0.60, 0.80, 0.90) beat all four customers who stayed: 12 pairs out of 12. Total: $15/16=0.9375$.


Three measures, three readings: 87.5% correct answers, a loss of 0.367, an ability to rank customers of 0.94. None of them is "the" truth: they answer different questions (*how many decisions are right? are the probabilities well judged? is the order good?*). Keeping this idea in mind avoids many misunderstandings.

### 1.1.2 The framework: prediction, loss, risk

Let us make this formal. Each observation is a pair $(x,y)$: $x$ gathers the **input features** and $y$ is the **target**. We assume that these pairs are drawn independently from the same unknown distribution $P$. A **predictor** is a function $f$ that maps $x$ to a prediction $f(x)$. A **loss function** $\ell(y,f(x))\ge0$ measures the cost of a prediction (squared error, log loss, 0-1 error…).

The **risk** of $f$ is its average loss **over the whole population**, that is, over the customers to come:
$$R(f)=\mathbb E_{(x,y)\sim P}\bigl[\ell(y,f(x))\bigr].$$
We cannot compute it, since $P$ is unknown. All we have is a sample $S=\{(x_i,y_i)\}_{i=1}^n$ and the **empirical risk**
$$\widehat R_S(f)=\frac1n\sum_{i=1}^n\ell\bigl(y_i,f(x_i)\bigr).$$
Learning means choosing $\hat f$ in a family $\mathcal F$ of possible predictors (straight lines, trees of depth 5, and so on) by minimizing $\widehat R_S$: this is **empirical risk minimization**. What we care about, however, is $R(\hat f)$, the risk **on customers the model has not seen**. The difference $R(\hat f)-\widehat R_S(\hat f)$ is called the **generalization gap**.

> 📐 **Why the training error is optimistic.** Two facts, both easy to prove.
>
> **(1) If $f$ does not depend on the sample $S$**, then $\widehat R_S(f)$ is an **unbiased** estimator of $R(f)$. Indeed, by linearity of expectation and because each $(x_i,y_i)$ follows the distribution $P$:
> $$\mathbb E\bigl[\widehat R_S(f)\bigr]=\frac1n\sum_i\mathbb E\bigl[\ell(y_i,f(x_i))\bigr]=R(f).$$
> This is the situation of a **test set**: a predictor that is already frozen, evaluated on data that had no influence on it.
>
> **(2) If $\hat f$ is chosen *by minimizing* $\widehat R_S$**, the estimator becomes optimistic. Let $f^\star$ be the best predictor of the family in terms of the true risk ($R(f^\star)\le R(f)$ for every $f\in\mathcal F$). By construction $\widehat R_S(\hat f)\le\widehat R_S(f^\star)$; taking expectations and using fact (1) for the **fixed** predictor $f^\star$:
> $$\mathbb E\bigl[\widehat R_S(\hat f)\bigr]\ \le\ \mathbb E\bigl[\widehat R_S(f^\star)\bigr]=R(f^\star)\ \le\ \mathbb E\bigl[R(\hat f)\bigr].$$
> So **on average, the training error is below the true error** of $\hat f$. The richer the family $\mathcal F$, the larger the gap can be. $\blacksquare$

This is the reason why this whole chapter exists: **we cannot judge a model on the data used to build it.** We need *fresh* data, or methods that simulate freshness (section 1.2).

### 1.1.3 The loss is not the metric

Two neighboring notions must be told apart, because they are confused all the time:

- The **loss** is what the algorithm **minimizes** during training. It has to be convenient: differentiable, convex if possible (the log loss for a logistic regression, the squared error for a regression).
- The **metric** is what the **user** wants to maximize in real life. It can be discontinuous and hard to optimize, and it depends on the business: "among the hundred customers the owner will call this week, how many are really about to leave?"

| Business question | Typical training loss | Decision metric |
|---|---|---|
| Which customers should we call? | log loss | precision on the 100 highest scores |
| How much will we sell next month? | squared error | mean error in \$ (MAE) |
| Is this transaction fraudulent? | weighted log loss | total cost of missed frauds and false alarms |

Chapter 5 covers metrics in detail. Here, let us remember one **basic pitfall**: accuracy is misleading when the classes are imbalanced. In our table, 14.0% of the customers leave; a "model" that always answers "they stay" therefore gets **86.0% accuracy** without having learned anything. A score of 88% only makes sense when compared with this benchmark (section 1.4).

### 1.1.4 The unit of analysis and the moment of prediction

A well-framed project first answers four simple questions, which we make ourselves write down:

1. **What does a row represent?** Here: *one customer, seen on a given date*. Not "the customer" in general, but their state on December 31, 2025.
2. **At what moment do we predict?** The model will be used on December 31 to decide whom to call in January. The prediction date $t_0$ is therefore December 31.
3. **What is known at $t_0$?** Everything that happened **up to** $t_0$: the order history, the tickets, the reported satisfaction. Nothing of what will happen afterwards.
4. **When is the target known?** The 90-day churn will not be known until **March 31**: there is a **labeling delay**. To build the training set, we had to place ourselves in the past, at a date $t_0$ old enough for the following 90 days to have gone by.


![Timeline of a prediction problem: the input features belong to the past of the prediction date; the target is observed during the next 90 days and is known only on March 31.](figures/ch01-timeline.png)

> ⚠️ **The question that prevents disasters.** For each input feature, ask yourself: *"on the date when I will use the model, does this value already exist?"* If the answer is "no" or "not sure", the feature is off limits. This question alone would have been enough to save most of the ML projects that fail at deployment time.

### 1.1.5 Splitting the data: training, validation, test

Since the training error is optimistic (section 1.1.2), we keep aside some data that the model will not see while it is being built. We distinguish **three roles**, which correspond to three different questions:

| Set | Role | Question | Who uses it |
|---|---|---|---|
| **Training** | fit the parameters of the model | "which coefficients, which trees?" | the algorithm |
| **Validation** | compare models, tune the hyperparameters | "which one should we choose?" | **you**, many times |
| **Test** | estimate the final performance of the chosen model | "how good will it be in production?" | **you, only once** |

A helpful analogy: training is the **exercises** you do while studying; validation is the **practice exams**, which you can take several times to adjust your method; the test is **the final exam**. If you look at the final exam paper to adapt your studying, the grade no longer measures anything. As soon as the test set has influenced a decision (choosing a model, setting a threshold, dropping a feature), it becomes a validation set, and there is no test set anymore.

**How should we split?** There are several ways, and they are not interchangeable:

- **Random**, when the rows are independent: we draw at random, for example 75% for training and 25% for the test.
- **Stratified**, when the target is rare: we keep the same proportion of churners (14%) in each set. Otherwise, a small test set could contain only 10% of them, or as many as 18%, by chance.
- **Temporal**, when the future must be predicted from the past: we train on the older periods and test on the recent ones. A random draw would mix past and future and would be too favorable (section 1.2.3).
- **Grouped**, when several rows concern the same entity (several orders from the same customer, several photos of the same object): all the rows of an entity go to the same side, otherwise the model "recognizes" the entity instead of generalizing.

Throughout the chapter, we set aside **25% of the customers** (3,000) for the final test, keeping the proportion of churners. The training set (9,000 customers) is used for all the experiments; the test set will be opened only **once**, in section 1.4.

```python
from sklearn.model_selection import train_test_split

X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.25, stratify=y, random_state=0)
print(X_tr.shape, X_te.shape, y_tr.mean().round(4), y_te.mean().round(4))
```
<!--output-->
```text
(9000, 19) (3000, 19) 0.1404 0.1403
```

The result: 9,000 training customers (14.04% churners) and 3,000 test customers (14.03%). The argument `random_state=0` fixes the seed: the same split will be obtained at every run, which is essential for an experiment to be **reproducible**.

> 💡 **How large should the test set be?** The smaller it is, the more uncertain the final grade. For an accuracy close to 0.9 measured on $n$ customers, the standard error is about $\sqrt{0.9\times0.1/n}$: 0.5 points for $n=3{,}000$ but 1.7 points for $n=300$ (a 95% interval extends about twice as far on each side). On a rare problem (14% positives), it is the number of **positives** in the test that counts: here, about 420. We will measure this uncertainty precisely in section 1.4.

> 📒 **Practice.** Workbook, chapter 1: application 1.1, exercises 1.1 to 1.3.

### 1.1.6 Data leakage

**Data leakage** is any situation in which the model, while it is being built, has access to information that it will not have when it is really used. It is the most common reason why projects with brilliant results collapse in production. It comes in several forms:

- **Target leakage**: an input feature contains the answer, directly or indirectly (a "reason for cancellation" recorded *after* the customer has left).
- **Test set contamination**: a processing step that *learns* from the data (computing a mean, selecting features, scaling) is applied **before** the split, to the whole dataset.
- **Temporal leakage**: we predict the past with the future (section 1.2.3).
- **Duplicates and shared entities**: the same customer appears on both sides of the split.

**A concrete case: the `orders_after_target` column.** Our table contains the number of orders placed in the **three months after** the prediction date. It looks harmless: a number of orders like any other. Let us add it to the input features and measure the performance by cross-validation (the method of section 1.2).


![Left: the cross-validated AUC goes from 0.89 to 0.92 when we add the column of future orders. Right: this column becomes the most "important" feature of the model.](figures/ch01-leakage.png)

The AUC goes from 0.890 to 0.922: a gain of three points, which would delight any team. And the trap column becomes the most important feature of the model (right-hand figure). **It is a mirage.** The number of orders in the following three months is precisely what we are trying to predict: a customer who no longer orders has, by definition, zero orders afterwards. On December 31, this column **does not exist yet**. The "with" model therefore cannot be used: in production, it would receive missing or made-up values, and its real performance would collapse to that of the "without" model, or even lower (it has leaned on information that never arrives).

> ⚠️ **An imperfect leak detector.** You often hear that a feature that is "too good to be true" gives the leak away. Here, it is discreet: taken alone, the trap column has an AUC of 0.76, in **second place** out of 16 features, just behind the amount spent (0.77); nothing outlandish, and ranking the features by their individual predictive power would not have flagged it. What gives it away is (1) **the calendar audit** ("when is this value known?") and (2) the **jump** in performance when we add it, combined with its outsized importance. Target leakage is a mistake of **reasoning**, rarely visible in the numbers alone.

**A second case: contamination through feature selection.** Here is a classic experiment. We generate 100 fictitious customers with 2,000 features of **pure noise** and a target drawn by coin flip: there is nothing to find. We keep the 10 features most correlated with the target, then estimate the performance by cross-validation.


By selecting the features **on all the data before** validating, we get an AUC of **0.88** on a dataset that contains nothing but noise. By redoing the selection **inside each fold** (in a *pipeline*), we drop to 0.60, which, with 100 observations, is the normal scatter around chance (0.5). The difference between 0.88 and 0.60 measures the contamination: the validation data had "voted" in the choice of features.

> ✅ **Key takeaways.**
> - A model is judged on data **it has not seen**, because the training error is on average **optimistic** (proof in 1.1.2).
> - One row = one unit of analysis at a **prediction date**; every feature must be **known on that date**. The calendar audit is the best defense against leakage.
> - Three roles: **training** (fit), **validation** (choose, often), **test** (evaluate, **only once**).
> - Any processing step that *learns* from the data (imputation, scaling, selection, target encoding) is part of the model: it must be **fitted on the training set only**, inside a pipeline.
> - The loss guides the algorithm, the **metric** guides the decision; accuracy alone is misleading on imbalanced classes.


## 1.2 Cross-validation

Setting a test set aside (section 1.1) protects us from optimism, but it is expensive: those customers take no part in training, and the grade we get depends on the **luck of the split**. When we need to **choose** between models or to tune them, we need many reliable evaluations. **Cross-validation** is the standard answer: it uses each observation sometimes for training and sometimes for validation, without ever mixing the two roles in the same evaluation.

### 1.2.1 A single split is not enough

Let us take a small sample of 2,000 customers and measure the AUC of a logistic regression on a 20% validation set (400 customers, 56 of whom left). Let us do it **200 times**, with 200 different random splits. The model, the data and the metric are the same; only the luck of the split changes.


![Distribution of the AUC of the same logistic regression over 200 different random splits of a sample of 2,000 customers.](figures/ch01-split-variability.png)

Depending on the split, the AUC ranges from **0.79 to 0.91**, with a central 95% interval of 0.82 to 0.91. Two analysts using different seeds could publish opposite conclusions about the same model and, given two models that are close, choose the one that luck favored. A single split is a **noisy** measuring instrument. With 56 churners in the validation set, this is no surprise: the measurement rests on a small number of events.

### 1.2.2 $k$-fold cross-validation

The idea: instead of one split, we make $k$ of them, **systematically**, so that each customer is used exactly once for validation.

1. We shuffle the data and cut them into $k$ parts of equal size, the **folds**.
2. For each fold $j=1,\dots,k$: we **train** the model on the other $k-1$ folds, and measure its loss on fold $j$, which was not used for training.
3. We **average** the $k$ measurements:
$$\mathrm{CV}_k=\frac1k\sum_{j=1}^k\ \frac1{|F_j|}\sum_{i\in F_j}\ell\bigl(y_i,\ \hat f^{(-j)}(x_i)\bigr),$$
where $\hat f^{(-j)}$ is the model trained **without** fold $F_j$.


![5-fold cross-validation: in each round, one fold (orange) is used for validation and the other four (blue) for training.](figures/ch01-kfold-diagram.png)

**Worked by hand.** The extreme case $k=n$ (each observation is a fold of its own) is called **leave-one-out** cross-validation (LOO). Take three order amounts $y=(2,\ 4,\ 9)$ and a very simple "model": predict the **mean of the training data**. The error on the training data is, with $\bar y=5$: $\frac{(2-5)^2+(4-5)^2+(9-5)^2}{3}=\frac{26}{3}\approx8.67$. Now for the LOO validation:

- remove 2 and predict with the mean of (4, 9), that is, 6.5: error $-4.5$;
- remove 4 and predict with the mean of (2, 9), that is, 5.5: error $-1.5$;
- remove 9 and predict with the mean of (2, 4), that is, 3: error $6$.

The LOO squared error is $\frac{20.25+2.25+36}{3}=19.5$, **more than double** the training error (8.67). We see the optimism of section 1.1.2 at work. And there is a pretty formula here: if we remove $y_i$, the mean of the others is $\frac{n\bar y-y_i}{n-1}$, so the error is $y_i-\frac{n\bar y-y_i}{n-1}=\frac{n}{n-1}(y_i-\bar y)$; the LOO error is thus the training error multiplied by $\left(\frac n{n-1}\right)^2=2.25$, and $2.25\times8.67=19.5$. (For linear regression, there is likewise an exact formula that avoids retraining $n$ times: **PRESS**, seen in Volume II, section 1.4.)


In practice, on the shop's data, a 5-fold cross-validation of the logistic regression takes three lines:

```python
from sklearn.model_selection import cross_val_score

scores = cross_val_score(logit_model(), X_tr, y_tr, cv=5, scoring="roc_auc")
print(scores.round(3), scores.mean().round(3))
```
<!--output-->
```text
[0.873 0.858 0.87  0.836 0.862] 0.86
```

The five folds give AUCs from 0.84 to 0.87; the estimate we keep is their mean, **0.860**. Here, `cv=5` cuts the data into five *stratified* folds (same proportion of churners in each), the default behavior for a classifier.

> 💡 **What cross-validation really estimates.** Each of the $k$ models is trained on $\frac{k-1}k$ of the data; the mean therefore estimates the performance of a model trained on **slightly less** data than the full set. It is an estimate of the learning *procedure* ("train this type of model on this amount of data"), not of the particular final model that you will deliver after retraining on everything.

**How many folds?** There is a tradeoff. With few folds ($k=2$), each model sees half of the data: it is worse than the final model, and the validation is **pessimistic** (bias). With many folds, the bias disappears, but the trained models are almost identical, so the errors are highly correlated, and the computation costs $k$ training runs. Let us check on our data: we draw 10 subsamples of 1,000 customers; for each one, we compare the cross-validation estimate with the **true performance** of the model trained on these 1,000 customers, measured on the remaining 8,000.


With $k=2$, the estimate is **pessimistic** by 1 point of AUC and more scattered (standard deviation 0.021). From $k=5$ on, the bias is of the order of a thousandth, smaller than the scatter, and increasing $k$ further brings nothing measurable. Hence the practical rule: **$k=5$ or $k=10$**. Leave-one-out is mostly reserved for very small datasets or for models with a formula that avoids retraining.

### 1.2.3 The variants: stratified, repeated, grouped, temporal

The way we cut the folds is not a detail: it must **reproduce the situation of real use**. The following variants answer four different situations.

| Variant | When to use it | Idea |
|---|---|---|
| **Stratified** | rare target or imbalanced classes | same proportion of each class in every fold |
| **Repeated** | small dataset, unstable measurement | redo the validation $m$ times with different splits |
| **Grouped** | several rows per entity (customer, store, patient) | all the rows of an entity are in the same fold |
| **Temporal** | predicting the future from the past | train on the past, validate on the near future |

**Repeated.** Redoing 5 folds 20 times (with 20 different splits) reduces the noise due to the splitting itself. On our 9,000 customers, that noise is already tiny: the standard deviation of the means across repetitions is only 0.0007 of AUC. Repetition is useful for **small** datasets.


**Grouped.** Suppose we want to know how the model will behave in a **city it has never seen**. We then put each city entirely inside a single fold.

```python
from sklearn.model_selection import GroupKFold

cities = df.loc[X_tr.index, "city"]
cv_city = cross_val_score(logit_model(), X_tr, y_tr, groups=cities, cv=GroupKFold(5), scoring="roc_auc")
print(cv_city.mean().round(4))
```
<!--output-->
```text
0.8577
```

The "by city" AUC (0.858) is barely below that of the stratified validation (0.860): in our data, the effect of the city is modest. In a dataset where the same **customer** appears on several rows (several orders), the difference would be huge, because the model would recognize the customer instead of generalizing.

**Temporal.** This is the variant where the mistake is the most common, and the most costly. Take a monthly series simulated over 12 years (trend, seasonality, correlated noise) and a model that predicts each month from the values 1, 2, 3 and 12 months earlier. Three estimates of the error (RMSE):


![Two ways of splitting a time series: random folds (left, the model sees months that come after those it has to predict) and temporal folds (right, training always comes before validation).](figures/ch01-cv-schemes.png)

**Random** cross-validation announces an error of **3.5**: it is almost twice too optimistic. **Temporal** validation announces 7.3, close to the error actually observed on the last 24 months (6.75). The reason is simple: when the months are shuffled, the model trains on months that are **neighbors** of the month to predict (the month before and the month after look alike), which it will never be able to do in production, where the future is unknown. This is **temporal leakage**.

> ⚠️ **Decision rule.** Before choosing a cross-validation scheme, ask the question: *"in production, what will be known about what surrounds me?"* If the future is not known, the validation must respect the order of time; if the rows of the same entity arrive together, they must stay together.

### 1.2.4 How far can we trust the estimate?

Cross-validation gives a **number**, not a certainty. Two sources of noise are mixed in it: the splitting (which repetition reduces) and, above all, **the sample itself**, that is, the fact that we observed these 9,000 customers and not others. The second source is the more important one, and no amount of computation can reduce it.

It is tempting to compute a standard error from the $k$ fold scores: $\hat\sigma/\sqrt k$. **This is not valid.** The $k$ models are trained on data that overlap almost entirely: the $k$ measurements are not independent, and the formula assumes that they are. A theoretical result (Bengio and Grandvalet, 2004) even shows that **there is no universal unbiased estimator** of the variance of cross-validation. Let us check numerically. We cut our 9,000 customers into 12 disjoint blocks of 750; on each one, we run a 5-fold validation. The 12 estimates are independent: their scatter is the **true** uncertainty of a cross-validation on 750 customers.


The true uncertainty (standard deviation 0.0145) differs from the "naive" standard error computed from the folds (0.0215): here, the latter is too **pessimistic**; in other situations, it is too optimistic. The message is clear: **never present $\hat\sigma/\sqrt k$ as an error bar.** To compare two models or report an interval, section 1.4 presents suitable tools (corrected t-test, bootstrap of the test set). Above all, remember an order of magnitude: with a few hundred to a few thousand customers, **differences of less than one point of AUC cannot be interpreted**.

### 1.2.5 Nested cross-validation: a preview

One last trap awaits as soon as we use cross-validation to **choose**: one model out of ten, one hyperparameter value out of a hundred. The best score obtained is then itself the result of a **selection**, and therefore optimistic (this is exactly the argument of the proof in 1.1.2, applied to validation). The remedy is **nested cross-validation**:

1. an **outer loop** splits the data into folds; each outer fold is a temporary test set;
2. for each outer fold, an **inner loop** (another cross-validation, on the outer training data only) chooses the best model or setting;
3. the model chosen this way is evaluated **on the outer fold**, which the selection has never seen;
4. the mean of the outer evaluations estimates the performance of **the whole procedure** "choose, then train".

The cost is multiplicative ($k_{\text{out}}\times k_{\text{in}}\times$ the number of candidates), but it is the price of an honest estimate. We will put it to work in section 1.5, where we will see, on a dataset of pure noise, how far tuning can fool itself.

> ✅ **Key takeaways.**
> - A single split is a **noisy** instrument: on 400 validation customers, the AUC ranges from 0.79 to 0.91 depending on the seed.
> - **$k$-fold cross-validation** uses each observation for validation exactly once; **$k=5$ or $10$** is a good compromise (bias of the order of a thousandth for $k\ge5$, pessimistic for $k=2$).
> - The split must **imitate real use**: stratified (rare classes), grouped (repeated entities), **temporal** (predicting the future). A random validation on a time series announces an error of 3.5 instead of 7.
> - The **standard deviation across folds is not an error bar**: the folds are not independent.
> - When cross-validation is used to **choose**, its best score is optimistic: use **nested** validation.

> 📒 **Practice.** Workbook, chapter 1: applications 1.2 to 1.4, exercises 1.4 to 1.6.


## 1.3 The bias-variance tradeoff and overfitting

Why does a very flexible model, able to follow the smallest details of the training data, often predict **less well** than a simpler one? And why does a model that is too simple fail as well? This section answers with a very elegant mathematical result, the **bias-variance decomposition**, then shows it at work on a numerical example, on polynomials, and on the shop's data.

### 1.3.1 Two ways of being wrong

Imagine an archer. She may aim **systematically** to the same side of the target: her arrows are grouped together, but far from the center. That is a **bias** problem. She may also have a shaky hand: her arrows are spread around the center, with no preferred direction, but widely scattered. That is a **variance** problem. A good archer has little of either; between two bad archers, you cannot say which one is "less bad" without knowing what you want.

In machine learning, the "target" is the true relationship $f(x)$ between the input features and what we predict. The "archer" is **the algorithm**, which receives a randomly drawn training set $D$ and produces a predictor $\hat f_D$. If we gave it another dataset (other customers, same general characteristics), it would produce another predictor. Two questions then arise:

- **On average** over all possible training sets, does the predictor aim right? If not, it has a **bias**.
- From one training set to another, does the predictor change a lot? If so, it has a large **variance**.

### 1.3.2 Worked by hand: estimating a mean

The smallest possible example has no input features. We want to estimate an unknown quantity $\mu=2$ (an average order value, in tens of dollars) from $n=4$ observations with variance $\sigma^2=4$. The usual estimator is the mean $\bar y$: it is **unbiased** (on average it equals $\mu$) and its variance is $\sigma^2/n=4/4=1$. Its mean squared error is therefore $\mathrm{MSE}=\text{bias}^2+\text{variance}=0+1=1$.

Now let us try a **deliberately biased** estimator: $0.8\,\bar y$, which "pulls" the mean towards zero.

- Its expected value is $0.8\mu=1.6$: the **bias** is $1.6-2=-0.4$, so $\text{bias}^2=0.16$.
- Its variance is $0.8^2\times1=0.64$.
- Its mean squared error is $0.16+0.64=\mathbf{0.80}$.

**The biased estimator is better than the unbiased one** (0.80 against 1). We accepted a small bias in exchange for a large drop in variance. In general, the estimator $c\,\bar y$ has error $(c-1)^2\mu^2+c^2\sigma^2/n$, which is smallest for
$$c^\star=\frac{\mu^2}{\mu^2+\sigma^2/n}=\frac{4}{4+1}=0.8.$$
The noisier the data (large $\sigma^2/n$), the more we should shrink. This is exactly the principle of **regularization** (Volume II, section 1.5): we "pull" the coefficients towards zero to reduce the variance.


A simulation of 400,000 draws confirms it: the mean squared error is 1.00 for the mean and 0.80 for the shrunken estimator.

### 1.3.3 The bias-variance decomposition

Let us move to the general case. We observe $y=f(x)+\varepsilon$, where $f$ is the true function and $\varepsilon$ is noise with expected value zero and variance $\sigma^2$, independent of the training set $D$. Let us fix a point $x$ and consider the prediction $\hat f(x)=\hat f_D(x)$, which is random because $D$ is. The squared error for a new observation $y$ at this point, **averaged over the noise and over the choice of $D$**, breaks down as follows.

> 📐 **Theorem (bias-variance decomposition).**
> $$\mathbb E\bigl[(y-\hat f(x))^2\bigr]\;=\;\underbrace{\sigma^2}_{\text{irreducible noise}}\;+\;\underbrace{\bigl(\mathbb E[\hat f(x)]-f(x)\bigr)^2}_{\text{bias}^2}\;+\;\underbrace{\mathbb E\bigl[(\hat f(x)-\mathbb E[\hat f(x)])^2\bigr]}_{\text{variance}}.$$
>
> *Proof.* Write $y-\hat f=\varepsilon+(f-\hat f)$ and expand the square:
> $$\mathbb E\bigl[(y-\hat f)^2\bigr]=\mathbb E[\varepsilon^2]+\mathbb E\bigl[(f-\hat f)^2\bigr]+2\,\mathbb E\bigl[\varepsilon\,(f-\hat f)\bigr].$$
> The first term is $\sigma^2$. The last one is zero: $\varepsilon$ is independent of $\hat f$ (which depends only on $D$) and has expected value zero, so $\mathbb E[\varepsilon(f-\hat f)]=\mathbb E[\varepsilon]\,\mathbb E[f-\hat f]=0$. For the middle term, add and subtract $\mathbb E[\hat f]$:
> $$f-\hat f=\bigl(f-\mathbb E[\hat f]\bigr)+\bigl(\mathbb E[\hat f]-\hat f\bigr).$$
> When we expand, the cross term contains the factor $\mathbb E\bigl[\mathbb E[\hat f]-\hat f\bigr]=0$ and disappears, hence
> $$\mathbb E\bigl[(f-\hat f)^2\bigr]=\bigl(f-\mathbb E[\hat f]\bigr)^2+\mathbb E\bigl[(\hat f-\mathbb E[\hat f])^2\bigr]=\text{bias}^2+\text{variance}.\quad\blacksquare$$

Three readings of this formula:

1. The term $\sigma^2$ is a **floor**: no model can do better than the noise in the data (in classification, it is called the Bayes error). If a team announces an error *below* the known noise, it has made a mistake or cheated (data leakage, section 1.1.6).
2. The bias measures the **systematic gap** between what the algorithm can represent and reality; it goes down when the model becomes **more flexible**.
3. The variance measures the **sensitivity** to the sample; it goes up when the model becomes **more flexible** (more parameters than the data can pin down).

The consequence is the **bias-variance tradeoff**: we cannot minimize both at the same time, and the best model is a balance.

> ⚠️ **Two clarifications.** The decomposition above is exact for the **squared error**. For classification (0-1 loss) there are similar decompositions, but they are trickier; the intuition remains valid. And with very oversized modern models (large neural networks), the test error is sometimes seen to **go down again** as complexity keeps growing (the "double descent" phenomenon): the classical tradeoff is a valuable framework, not a universal law.

### 1.3.4 Seeing the tradeoff: a polynomial of increasing degree

Let us make this visible. The true function is $f(x)=\sin(1.5\pi x)$ on $[0,1]$ and the noise has standard deviation $\sigma=0.3$ (so $\sigma^2=0.09$). A "training set" contains 30 points drawn at random. For each polynomial degree from 1 to 7, we **simulate 500 training sets**, fit a polynomial to each, and measure, at 200 points of $[0,1]$, the average squared bias and the average variance of the prediction.


![Bias and variance of a polynomial of increasing degree. Left: 12 fits (blue) of degree 1, 3 and 7 on different training sets, and the true function (orange). Right: squared bias, variance and expected error as a function of the degree.](figures/ch01-bias-variance.png)

The three panels on the left show **bundles of arrows**: degree 1 always gives more or less the same line, but it is far from the curve (high bias, low variance); degree 7 gives very different curves from one training set to another (high variance); degree 3 follows the curve well and varies little from one training set to another. On the right, the tradeoff: the bias collapses as early as degree 3, the variance grows, and the expected error is smallest at **degree 3** (0.111, to be compared with the floor of 0.09). Further on, things get worse quickly: the variance exceeds 5 at degree 8 and 1,000 at degree 9, because, with 30 points, a polynomial of degree 9 can oscillate wildly in the regions without data.

### 1.3.5 Underfitting, overfitting

The usual vocabulary names the two extremes:

- **Underfitting**: the model is **too rigid** to represent the structure of the data; bias dominates. The training **and** validation errors are both high.
- **Overfitting**: the model is **too flexible**; it has learned the noise of the training sample; variance dominates. The training error is low, the validation error much higher.

Let us reproduce this on the shop's data, with a decision tree that we allow to grow deeper and deeper (a deeper tree asks more questions in a row: it is a more flexible model; chapter 2 covers it in detail). For each depth from 1 to 20, we measure the AUC on the training data and by cross-validation.


![AUC of a decision tree on the training data (blue) and in cross-validation (orange) according to its depth: underfitting on the left, overfitting on the right.](figures/ch01-complexity.png)

This is the classic signature: the training AUC only ever **rises** with complexity (it reaches 1.00: the deep tree has memorized all the customers); the validation AUC rises, peaks at depth **4** (0.864), then **collapses** (0.68 at depth 20). A tree of depth 20 is "perfect" on what it has seen and, on what it has not seen, worse than a tree that asks a single question (0.71). The right complexity is read **on the validation curve**, never on the training curve.

### 1.3.6 Learning curves: diagnosing your model

The previous curve varies the complexity. A **learning curve** varies the **amount of training data**, and answers a manager's question: *"if we collected twice as much data, would it help?"* We train the model on 200, 500, 1,000, 2,000, 4,000 and then 6,000 customers, and plot the training and validation AUC.

```python
from sklearn.model_selection import learning_curve

sizes, train, val = learning_curve(logit_model(), X_tr, y_tr, train_sizes=[200, 1000, 6000], cv=3, scoring="roc_auc")[:3]
print(sizes, train.mean(1).round(3), val.mean(1).round(3))
```
<!--output-->
```text
[ 200 1000 6000] [0.935 0.887 0.868] [0.831 0.851 0.86 ]
```


![Learning curves of three models on the shop's data: training AUC (blue) and validation AUC (orange) according to the number of customers used for training.](figures/ch01-learning-curves.png)

Each shape reads like a diagnosis:

- **Logistic regression**: the two curves **meet** at a modest level (0.87 and 0.86 with 6,000 customers). Small gap, capped performance: the model is **too rigid** (bias). Adding customers will hardly help; we need a more expressive model or better features.
- **Deep tree**: the training AUC is 1.00 from the start, while the validation AUC stays around 0.65 to 0.69, even with a lot of data: the gap is immense (variance). We must **constrain** the model (limit its depth, section 1.3.5) or average it (forests, chapter 2).
- **Gradient boosting**: the training AUC is perfect (1.00) but **the validation AUC keeps rising** with the data (from 0.83 to 0.89), a sign that **more data would help**. The gap between the two curves is large, but it is not a flaw here: what matters is the level of the validation curve, where boosting is clearly ahead.

> 💡 **The gap trap.** A large gap between training and validation is not, on its own, proof of a bad model: a powerful model can memorize the training data and generalize very well (this is the case of boosting above). What we look at is **the validation**, and whether it **improves** when we add data.

### 1.3.7 What to do when the model does not generalize?

| Diagnosis | Symptom | Remedies |
|---|---|---|
| **High bias** (underfitting) | training and validation both poor, curves that meet | more flexible model, **better features** (chapter 4), less regularization |
| **High variance** (overfitting) | excellent training, clearly lower validation | **more data**, simpler model, **regularization**, early stopping (section 1.5), **averaging models** (bagging, chapter 2) |
| **Irreducible noise** | all models level off at the same height | accept the limit; look for **new information** rather than a better algorithm |

> ✅ **Key takeaways.**
> - $\mathbb E[(y-\hat f)^2]=\sigma^2+\text{bias}^2+\text{variance}$: a noise floor, a systematic error, a sensitivity to the sample.
> - Making a model more flexible **reduces the bias and increases the variance**; the best model is a **compromise**. A slightly biased estimator can beat an unbiased one (example: $0.8\bar y$).
> - **Underfitting**: everything is poor. **Overfitting**: training is excellent, validation mediocre. We choose the complexity on the **validation curve**.
> - A **learning curve** tells you whether you lack data (the validation is still rising) or flexibility (the curves meet at a low level).

> 📒 **Practice.** Workbook, chapter 1: applications 1.5 and 1.6, exercises 1.7 and 1.8.


## 1.4 Baselines and experimental rigor

A score only means something when it is **compared** with something else. "Our model reaches an AUC of 0.89" does not say whether this is remarkable or mediocre, and even less whether the difference from the previous model is real or down to chance. This section gives three tools for rigor: **baseline models** (what we have to beat), **comparisons with uncertainty** (by how much do we beat it, and is it real?), and the **reporting protocol** (how to present a result honestly).

### 1.4.1 The baseline: the opponent to beat

Before training anything sophisticated, we build very simple **baseline models**, which set the level you get "for free". A complex model that does not beat them has no reason to exist.

| Baseline | Principle | What it tells you |
|---|---|---|
| **Naive** | always the majority class, or always the average probability (14% churn) | the "no information" level |
| **Business rule** | a score built from a single obvious feature (here: the older the last order, the riskier the customer) | what an expert gets without a model |
| **Simple model** | a logistic regression | what a standard, interpretable linear model brings |
| **Current model** | what is already in production, if there is one | the bar to clear for the project to be useful |

Let us measure them on the training data by 5-fold cross-validation, with four metrics: the AUC, the average precision (area under the precision-recall curve, which equals the prevalence of 14% for a model without information), the log loss and the accuracy.

```python
from sklearn.dummy import DummyClassifier

naive = cross_val_score(DummyClassifier(strategy="most_frequent"), X_tr, y_tr, cv=5, scoring="accuracy")
print("accuracy of the naive model:", naive.mean().round(3))
```
<!--output-->
```text
accuracy of the naive model: 0.86
```


```text
                       AUC  average precision  log loss  accuracy
naive (prevalence)   0.500              0.140     0.406     0.860
rule: recency alone  0.742              0.329       NaN       NaN
logistic regression  0.860              0.564     0.288     0.883
gradient boosting    0.888              0.617     0.270     0.892
```

Three readings:

1. The naive model gets an accuracy of **0.860** and an AUC of **0.500**: it has learned nothing and yet is "wrong" in only 14% of the cases. Its log loss (0.406) is that of a coin biased at 14.04%: $-[0.1404\ln0.1404+0.8596\ln0.8596]\approx0.406$, which you can check by hand.
2. The **business rule** (recency alone) already gives an AUC of 0.74: it captures a real part of the signal. This is the level of "an analyst with a spreadsheet".
3. Logistic regression climbs to 0.860, gradient boosting to 0.888. Accuracy, on the other hand, hardly moves (0.860 → 0.883 → 0.892): we see once more why **it is a poor judge** on an imbalanced problem.

> 💡 **The right reflex.** Always present a result in the form "*X, against Y for the baseline*". A gain of 0.03 of AUC over a logistic regression can be worth thousands of dollars or nothing at all depending on the business: it is up to the owner, not the algorithm, to say so. But without the baseline, the question cannot even be asked.

### 1.4.2 Comparing two models: is the difference real?

Gradient boosting beats logistic regression by 0.03 of AUC. But we have seen (section 1.2.4) that a cross-validation is noisy: is this difference **real**, or could it have appeared by chance? Here are three tools, which answer slightly different questions.

**The common principle: paired comparison.** We evaluate **both models on the same splits** and study the **difference** of the scores, split by split. This removes the shared variability (an "easy" split is easy for both) and keeps only what really separates the models.

**(1) The corrected $t$-test (Nadeau and Bengio, 2003).** We repeat $J=15$ random 75% / 25% splits of the training set ($n_1=6{,}750$ customers to train, $n_2=2{,}250$ to validate) and record the AUC difference $d_j$ on each split. The usual $t$-test treats the $J$ differences as **independent**: $t=\bar d\big/\sqrt{s_d^2/J}$. This is wrong, because the training sets of the different splits overlap a lot: the differences are correlated, the variance of their mean is **underestimated**, and the tests conclude too often that there is a difference. Nadeau and Bengio correct the variance by enlarging it with a term linked to the ratio of the sizes:
$$t=\frac{\bar d}{\sqrt{\left(\dfrac1J+\dfrac{n_2}{n_1}\right)s_d^2}},\qquad\text{to be compared with a Student distribution with }J-1\text{ degrees of freedom.}$$
Here $\frac1J+\frac{n_2}{n_1}=\frac1{15}+\frac{2{,}250}{6{,}750}=0.067+0.333=0.4$: the correction multiplies the variance by about 6 compared with the naive formula ($0.4$ instead of $1/15=0.067$).


On our data: mean AUC difference $\bar d=0.030$, standard deviation of the differences $s_d=0.0065$. The naive test gives $t=17.7$ (absurdly significant). The corrected test gives **$t=7.2$**, still very significant, with a **95% confidence interval of 0.021 to 0.038** for the AUC difference. Honest conclusion: boosting is better than logistic regression, by **two to four points of AUC** on these data; it is not down to chance.

**(2) McNemar's test.** It compares two **classifiers** (decisions, not scores) on the **same** dataset. We look only at the customers on whom the two models **disagree**: $b$ customers where model A is right and B wrong, $c$ customers where A is wrong and B right. Under the hypothesis "the two models have the same accuracy", these disagreements fall on either side like coin flips, and
$$\chi^2=\frac{(|b-c|-1)^2}{b+c}\quad\text{approximately follows a }\chi^2\text{ distribution with 1 degree of freedom.}$$
On a validation set of 2,700 customers, with the rule "contact the customer if the estimated risk exceeds 25%":


The two models disagree on $b+c=331$ customers: logistic regression is right and boosting wrong for 120 of them; it is the other way around for 211. If the two models were equivalent, we would expect about 165 on each side. The calculation gives $\chi^2=\dfrac{(|120-211|-1)^2}{331}=\dfrac{90^2}{331}=24.5$, that is, a p-value of the order of $10^{-6}$: the difference is real. (The accuracy goes from 83.8% to 87.2%.)

**(3) The bootstrap of the validation set.** We draw 1,000 validation sets "of the same size" **with replacement** from the 2,700 customers, and for each one we recompute the AUC difference between the two models, **on the same draw** (pairing). The scatter of these 1,000 differences gives a confidence interval. Here, the observed difference is 0.0235, and the 95% interval runs from **0.011 to 0.036**: it excludes zero.

**Which tool for which question?**

| Tool | Question | What it captures | Limitation |
|---|---|---|---|
| Corrected $t$-test | is **method** A better than B on this type of data? | variability due to training **and** to evaluation | assumes many splits; approximate |
| McNemar | do two **decisions** differ? | variability of the evaluation, at a fixed threshold | a single threshold, does not measure the quality of the scores |
| Bootstrap of the evaluation set | by how much do the **scores** (AUC, loss…) differ? | variability due to the **size** of the evaluation set | **ignores** the variability due to training |

None of them is "the right one": we choose according to the question, and it is better to present two that agree. Above all, remember the habit: **always give an interval along with a performance difference**, and conclude only if it excludes negligible values.

### 1.4.3 Seeds, reproducibility and variability

Many algorithms use randomness: initialization, subsampling of rows or features, internal split for early stopping. Their result depends on a random **seed**. Let us measure what this changes: we train the same gradient boosting model 10 times (with early stopping, which draws an internal validation part at random) on the same training set, with 10 different seeds, and evaluate it each time on the same validation set.


The AUC ranges from 0.881 to 0.890 depending on the seed (standard deviation 0.0025): **a spread of nine thousandths for one and the same model**. Two practical consequences:

- A performance difference **below about 0.005 of AUC** between two randomized models is within the noise of the seeds: draw no conclusion from it.
- For a published result, we **fix the seed** (reproducibility: everyone gets the same number) **and** report the mean and standard deviation over several seeds (honesty: the number is not a constant of nature).

Reproducibility also requires **recording everything**: library versions, splits (saved, not redrawn on the fly), parameters, and a **pipeline** that chains the preprocessing and the model so that no step is forgotten or applied in the wrong order.

### 1.4.4 The test set, only once

After all this work on the training set (comparisons, cross-validation, seeds), it remains to put the model to the test on the **test set** of 3,000 customers set aside in section 1.1, **once**. The protocol is strict:

1. all decisions (model, features, settings, threshold) are made **beforehand**, on the training and validation data;
2. we train the final model on **the whole training set**;
3. we evaluate it **only once** on the test set, and report the result **with its interval** (bootstrap of the test set);
4. we change nothing afterwards on the basis of this result.


![Final AUC of the two models on the test set (colored dots, with 95% bootstrap confidence interval), and cross-validation estimate (gray diamonds).](figures/ch01-final-test.png)

Final result, on customers nobody had looked at: **logistic regression 0.866** (95% interval: 0.848 to 0.883); **gradient boosting 0.900** (0.883 to 0.914); difference of **0.034** (0.022 to 0.046). The cross-validation estimates (0.860 and 0.888, gray diamonds) do fall within these intervals: the workflow has kept its promise. Notice the **width** of the intervals: despite 3,000 test customers, the AUC is known only to within about ±0.016 (there are only about 420 churners). A model announced at "0.8996" is announced with two digits too many: "0.90 ± 0.015" is the right way to present it.

> ⚠️ **If the test result disappoints you.** The temptation is to "touch up" the model and test again. But as soon as a test result guides a decision, the test set is used up: we no longer have an honest estimate. In a real study, you document the disappointing result as it is, or you set aside a **new**, fresh test set.

### 1.4.5 Reporting honestly: a checklist

Let us sum up the rigor of the chapter in a list, to go through before presenting a result to a colleague or to management.

| Item | Question to ask yourself | Example in this chapter |
|---|---|---|
| **Problem** | what is a row? the prediction date? the target, and when is it known? | customer on December 31, churn within 90 days |
| **Leakage** | is every feature known on the prediction date? is the preprocessing inside the pipeline? | `orders_after_target` excluded |
| **Split** | does it imitate real use (time, groups, strata)? | 75% / 25% stratified |
| **Baseline** | what are we comparing with? | naive, recency rule, logistic regression |
| **Metric** | suited to the business? completed beyond accuracy? | AUC, average precision, log loss |
| **Uncertainty** | interval? differences tested? multiple seeds? | bootstrap, corrected $t$-test, 10 seeds |
| **Test** | opened only once? | yes, section 1.4.4 |
| **Limitations** | what can the model not do? | simulated data; 420 churners in the test |

> ✅ **Key takeaways.**
> - A score is judged against a **baseline**: naive, business rule, simple model. The accuracy of a naive model (0.860) puts that of boosting (0.892) back in perspective.
> - Comparing two models means comparing **paired differences** and attaching an **interval** to them: **corrected** $t$-test (the naive $t$ is too optimistic: 17.7 instead of 7.2), McNemar for decisions, bootstrap of the evaluation set for scores.
> - A randomized model varies with its **seed** (standard deviation of 0.0025 of AUC here): fix it, but report the variability too.
> - The **test set** is opened **once**, with its interval; the AUC on a set of 3,000 customers is known to within about ±0.016.

> 📒 **Practice.** Workbook, chapter 1: application 1.7, exercises 1.9 and 1.10.


## 1.5 ➕ Going further: hyperparameter tuning

> 🧭 **Optional section.** It takes a closer look at something the following chapters do all the time: choosing the settings of a model. You can skip it on a first reading; the trap of section 1.5.5 is worth reading, however.

A machine learning model has two kinds of "knobs". The first are **learned** from the data; the second are **set by you before training**. Tuning the second kind well often changes the performance a lot, but it is done with a method, and there is a trap.

### 1.5.1 Parameters and hyperparameters

- **Parameters** are the numbers that the algorithm **learns**: the coefficients of a logistic regression, the questions asked at the nodes of a tree.
- **Hyperparameters** are the settings that **you choose** before training and that govern the flexibility of the model: the strength of the regularization, the maximum depth of a tree, the learning rate of a boosting model. They control the bias-variance tradeoff of section 1.3.

| Model | Examples of hyperparameters | Effect |
|---|---|---|
| Logistic regression | regularization setting $C$ | small $C$: rigid model (bias), large $C$: flexible (variance) |
| Decision tree | maximum depth, minimum leaf size | deep: flexible |
| Gradient boosting | number of iterations, learning rate, number of leaves per tree, $\ell_2$ regularization | more iterations or leaves: more flexible |

Tuning means looking for the combination that **maximizes the validation score**: an expensive function (each evaluation is a cross-validation), with no formula, that we can only evaluate by trying it. This is **black-box optimization**.

### 1.5.2 Grid search and random search

The first idea is **grid search**: we list a few values for each hyperparameter and try **every combination**. Three values for four hyperparameters already make $3^4=81$ combinations, multiplied by the number of folds: the cost grows **exponentially** with the number of hyperparameters.

**Random search** draws the combinations at random within intervals, for a fixed budget. Bergstra and Bengio (2012) showed why it is often more efficient: **in practice, few hyperparameters really matter** for a given problem, and we do not know in advance which ones. With a grid of $3\times3=9$ trials, each hyperparameter is tested at only **three** distinct values; with 9 random draws, it is tested at **nine** distinct values. If only one of the two matters, random search has explored three times as many values of it.

**A calculation by hand.** Suppose that 5% of the space of settings is "excellent". Each random draw falls in this zone with probability $0.05$, so $n$ independent draws **miss** the zone with probability $0.95^n$. The probability of hitting it at least once is $1-0.95^n$: $0.37$ for $n=9$, and it takes $n=59$ draws to reach 95% (since $0.95^{59}\approx0.05$). **The budget needed does not depend on the number of hyperparameters**: this is the decisive advantage over the grid.


Let us try it on churn prediction, with gradient boosting, on a subsample of 5,000 customers (to stay fast) and a 3-fold cross-validation. The grid: three learning rates × three tree sizes = 9 trials.

```python
from sklearn.model_selection import GridSearchCV, RandomizedSearchCV

cv = StratifiedKFold(3, shuffle=True, random_state=0)
grid = {"learning_rate": [0.03, 0.1, 0.3], "max_leaf_nodes": [8, 31, 63]}
gs = GridSearchCV(hgb_model(), grid, cv=cv, scoring="roc_auc").fit(X5, y5)
print(gs.best_params_, round(gs.best_score_, 4))
```
<!--output-->
```text
{'learning_rate': 0.03, 'max_leaf_nodes': 8} 0.8975
```


On these data, the grid finds a setting with an AUC of **0.8975** (learning rate 0.03, trees with 8 leaves); the 9 combinations range from 0.874 to 0.8975, which shows that **tuning matters** (up to 2.3 points). Five random searches of 9 trials, with different seeds, find between 0.892 and 0.897 (mean 0.895), **no better** than the grid. This is not a failure of the method: with 9 trials and a small space, the grid happened to be well placed. The advantage of random search appears when the space has **many** hyperparameters or when we do not know where to look.

> 💡 **Where is the right setting?** Here, the best model is **simple** (8 leaves per tree, slow learning). No surprise: the signal boils down to a few thresholds (section 1.3), and a model that is too flexible would fit the noise. This observation echoes the lesson of the bias-variance tradeoff: the right setting is the one that the **validation** points to, not the one that looks most powerful.

### 1.5.3 Bayesian optimization: learning from previous trials

Grid search and random search **learn nothing** from their trials: the twentieth draw does not know that the first nineteen were bad in such and such a region. **Bayesian optimization** uses the history to decide where to try next: we build a **surrogate model** of the validation score as a function of the hyperparameters (a Gaussian process or, in Optuna, density estimators), then try the point that looks **most promising**, balancing *exploitation* (close to the good points we know) and *exploration* (where we know nothing).

The most widespread method in current libraries is the **TPE** (*Tree-structured Parzen Estimator*). Its idea fits in three sentences: we separate the trials already made into two groups, the **good** ones (by default in Optuna, the best 10% of the scores) and the **others**; we estimate the density $\ell(x)$ of the settings among the good ones and the density $g(x)$ among the others; we then try the setting $x$ that **maximizes the ratio $\ell(x)/g(x)$**, that is, a setting "typical of the good trials and rare among the bad ones".

```python
import optuna

def objective(trial):
    p = {"learning_rate": trial.suggest_float("learning_rate", 0.01, 0.5, log=True),
         "max_leaf_nodes": trial.suggest_int("max_leaf_nodes", 4, 128),
         "l2_regularization": trial.suggest_float("l2_regularization", 1e-3, 10, log=True),
         "min_samples_leaf": trial.suggest_int("min_samples_leaf", 5, 100)}
    return cross_val_score(hgb_model(**p), X5, y5, cv=cv, scoring="roc_auc").mean()

study = optuna.create_study(direction="maximize", sampler=optuna.samplers.TPESampler(seed=0))
study.optimize(objective, n_trials=30)
print(round(study.best_value, 4))
```
<!--output-->
```text
0.8951
```


![Optimization of 4 hyperparameters of a gradient boosting model in 30 trials: best score reached after each trial (lines) and score of each trial (dots), for Optuna's TPE (blue) and for random search (orange).](figures/ch01-search.png)

(The TPE starts with 10 **random** trials, identical here to those of random search since the seed is the same: this is why the first ten dots of the figure coincide.) Both methods end at the same level: **0.895** for the TPE, **0.898** for random search, a difference of 0.003, within the noise of the measurement (section 1.4.3). In this experiment, **the TPE did no better than chance**; the first ten trials of the two methods have the same mean (0.886), but the **last ten** of the TPE have a mean of 0.893, against 0.888 for random search: it did learn to focus on the good regions, though that was not enough, here, to beat the best lucky draw. This result is a good example of **experimental honesty**: we cannot conclude that a "smarter" method always wins, especially with a budget of 30 trials for 4 hyperparameters. Bayesian optimization mostly keeps its promises when **each trial is very expensive** (neural networks, large datasets) and the budget is of the order of a few dozen trials.

### 1.5.4 Early stopping

For models built **iteration after iteration** (boosting, neural networks), the **number of iterations** is itself a hyperparameter, and a very effective regularizer: with too few, the model underfits; with too many, it overfits. **Early stopping** saves us from having to guess it: we set aside a small part of the data (15% here), follow the loss on this part at each iteration, and **stop when it no longer goes down** for a fixed number of iterations (the "patience", here 10).


![Log loss of a gradient boosting model on the training data (blue) and on the internal validation part (orange) according to the number of iterations; early stopping interrupts training shortly after the validation minimum.](figures/ch01-early-stopping.png)

The training loss keeps going down, while that of the internal validation reaches its minimum at iteration 45 and then stops improving; the algorithm stops at iteration 55 (45 plus the patience of 10), well before the maximum of 500. **We did not have to choose the number of trees by hand.** Be careful, though: the internal validation part is drawn **at random**, which makes the number of iterations depend on the seed (this is the phenomenon of section 1.4.3).

### 1.5.5 The tuning trap and nested validation

Here is the central trap of this section. Each time we try a combination and read its validation score, we **learn something about the validation set**. After hundreds of trials, the best score is that of a combination **selected because it did well on this validation**, partly by luck: it is the optimism bias of the proof in 1.1.2, applied to the selection of a setting.

Let us measure it in a case where we know the truth: **there is nothing to learn**. We take 150 customers, replace their labels with coin flips, and tune a decision tree (depth, leaf size, number of features considered) with 300 random trials evaluated by 5-fold cross-validation. We then evaluate the selected setting on 1,000 "fresh" customers, also with random labels.


The selected setting announces an AUC of **0.66** in cross-validation, although there is **no signal** at all; on fresh data, it falls to **0.53**, that is, chance. The difference of 0.13 measures how much the search has fooled itself: with 300 trials, one of them was bound to be lucky. The remedy is **nested cross-validation** (section 1.2.5): the hyperparameter search is redone **inside** each fold of an outer validation, and the score is measured on the outer fold, which the search has never seen.

The same calculation, **nested**, with 30 trials per inner search (`Xa` and `ya_` are the 150 customers with random labels):

```python
search = RandomizedSearchCV(DecisionTreeClassifier(random_state=0), tree_dist, n_iter=30, cv=3, scoring="roc_auc", random_state=0)
nested = cross_val_score(search, Xa, ya_, cv=StratifiedKFold(5, shuffle=True, random_state=0), scoring="roc_auc")
print("nested validation:", nested.mean().round(3))
```
<!--output-->
```text
nested validation: 0.483
```

Nested validation gives **0.48**: it gets it right (no signal, hence chance). It estimates the performance of the **complete procedure** "tune, then train", and this is the procedure that must be evaluated.

> ⚠️ **Rules for honest tuning.**
> - The **test set** (section 1.1) is **never** used for tuning.
> - Limit the **size of the search**: the more combinations you try on little data, the more the optimism grows. Here, 300 trials on 150 customers; with 9,000 customers and 30 trials, the effect is much weaker.
> - When an honest performance estimate matters (publication, investment decision), use **nested** validation.
> - After tuning, **retrain** the final model with the best hyperparameters on all the training data.

> ✅ **Key takeaways.**
> - **Hyperparameters** are set before training and steer the bias-variance tradeoff; we tune them with the **validation** score.
> - **Random search** costs a fixed budget, whatever the number of hyperparameters (a probability of $1-0.95^n$ of hitting an excellent 5% zone); the grid grows exponentially.
> - **Bayesian optimization** (TPE, Optuna) exploits the history of the trials: useful when each trial is expensive, **with no guarantee** of winning (here: 0.895 against 0.898 for random search).
> - **Early stopping** chooses the number of iterations of an iterative model by monitoring an internal validation.
> - The best score of a search is **optimistic**: on pure noise, 0.66 announced for a true 0.53. Only **nested** validation estimates the procedure honestly.

> 📒 **Practice.** Workbook, chapter 1: applications 1.8 and 1.9, exercises 1.11 and 1.12.


## Chapter 1 summary

You can now:

- **frame** a machine learning problem: the row of the table, the **prediction date**, the target and the moment when it is known; tell the **loss** that the algorithm minimizes from the **metric** that guides the decision;
- **prove** why the training error is optimistic, and **split the data** into three roles (training, validation, test) with a suitable scheme (random, stratified, grouped, temporal);
- **spot and avoid data leakage**: a feature known only after the prediction date (the mirage of an AUC going from 0.89 to 0.92), preprocessing or feature selection outside the pipeline (an AUC of 0.88 on pure noise);
- **estimate** a performance by **cross-validation**: choose $k$ (5 or 10), make it stratified, grouped or temporal, and know that the **standard deviation across folds is not an error bar**;
- **decompose** the error into noise, squared bias and variance, **diagnose** underfitting and overfitting on a complexity curve and a **learning curve**, and draw the right remedies from them;
- **compare yourself with a baseline** (naive, business rule, simple model), **compare two models with an interval** (corrected $t$-test, McNemar, bootstrap), take the variability of the seeds into account, and open the test set only **once**;
- (optionally) **tune hyperparameters** (grid, random search, TPE with Optuna, early stopping) **without fooling yourself**, thanks to nested cross-validation.

The common thread of the chapter fits in one sentence: **a model is worth what its evaluation is worth**. On the same dataset, we can announce an AUC of 0.92 or 0.89 (leakage or not), an error of 3.5 or 7 (random or temporal validation), 0.66 or 0.53 (optimistic or honest tuning): the difference is not in the model, but in the **discipline**.

Chapter 2 brings the models: from logistic regression, seen again as an optimization problem, to **trees**, **random forests** and **gradient boosting**, which has established itself as the reference on tabular data. Each of them will be evaluated with the rules of this chapter.

> 📒 **Practice.** Workbook, chapter 1: applications 1.1 to 1.9 (data leakage, the lottery of the split, choosing $k$, time series, bias-variance, learning curves, rigorous comparison, hyperparameter search, nested validation) and exercises 1.1 to 1.12.


---

# Chapter 2: Supervised Learning

> "All the models in this chapter do the same thing: they learn a rule from examples whose answer is known. They differ only in the **form** of the rule they know how to write."

Chapter 1 set up the workflow: frame the problem, set data aside to judge, validate, beware of overfitting. It is time to meet the **models** themselves. We will climb through them like a ladder: each rung fixes a flaw of the one before.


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


## 2.1 Linear and logistic models from the ML point of view

> 💡 **Intuition.** The linear model is the **mandatory starting point**: simple, fast, readable, often surprisingly good. But machine learning does not look at it the way statistics does: it sees a **family of functions**, a **loss** to minimize and an **algorithm** (gradient descent) that brings this loss down step by step. These three words will come back throughout the chapter.

Volume II already presented logistic regression (Volume II, section 2.2) and regularization (Volume II, section 1.5) through the eyes of the statistician: a probabilistic model, coefficients, tests. We will not do it again. We ask another question: **what happens when the goal is to predict, and not to explain?**

### 2.1.1 One loss for each philosophy

A linear model computes a **score** $f(x)=w^\top x+b$: a weighted sum of the customer's characteristics. For a two-class problem, we write $y\in\{-1,+1\}$ and look at the **margin**

$$m=y\,f(x).$$

A positive margin means "correctly classified" (the score and reality have the same sign); the larger it is, the more the model is rightly sure of itself; a negative margin is an error, all the more serious when its absolute value is large.

A **loss function** assigns a cost to each margin. The cost we really care about is the **0-1** loss: 1 if we are wrong, 0 otherwise. Unfortunately, it is flat almost everywhere (its slope is zero) and it jumps at $m=0$: we cannot minimize it with gradient descent. So we replace it with a **convex surrogate** that bounds it from above (for the logistic loss, after dividing by $\ln2$, which does not change the minimum):

| Loss | Formula as a function of the margin $m$ | Typical use |
|---|---|---|
| 0-1 | $\mathbf 1[m\le 0]$ | what we would like to minimize |
| Hinge | $\max(0,\,1-m)$ | SVM (section 2.5) |
| Logistic | $\ln\bigl(1+e^{-m}\bigr)$ | logistic regression, boosting |
| Squared | $(1-m)^2$ | least squares applied to classification |


![Four loss functions as a function of the margin. The 0-1 loss is a staircase; the other three are convex, and can therefore be minimized by gradient descent.](figures/ch02-losses.png)

```text
 margin  0-1  hinge  logistic  squared
   -2.0    1    3.0     2.127      9.0
   -1.0    1    2.0     1.313      4.0
    0.0    1    1.0     0.693      1.0
    1.0    0    0.0     0.313      0.0
    2.0    0    0.0     0.127      1.0
```

Read the rows of the table: for a margin of $-2$ (a clear error), the logistic loss is about 2.13 and the hinge loss 3; for a margin of $+2$ (correctly classified with confidence), the hinge loss drops to **0** (it no longer cares about this example) while the logistic loss stays slightly positive (0.127): it keeps *pushing* a little to increase confidence. The squared loss, for its part, also punishes **very positive** margins ($(1-3)^2=4$): it hates customers who are "too well classified", which makes no sense for classification.

> 💡 **Choosing the loss is choosing the model.** Hinge + $\ell_2$ penalty = SVM. Logistic = logistic regression = maximum likelihood of a Bernoulli model (Volume II, section 2.2). Exponential $e^{-m}$ = AdaBoost. Same family of functions (the linear score), different algorithms and behaviors.

### 2.1.2 Logistic regression: a loss and a gradient

For logistic regression, we rather code $y\in\{0,1\}$ and write $p_i=\sigma(f(x_i))=1/(1+e^{-f(x_i)})$ for the predicted probability. The average loss is the negative of the log-likelihood (divided by $n$):

$$L(w,b)=-\frac1n\sum_{i=1}^n\Bigl[y_i\ln p_i+(1-y_i)\ln(1-p_i)\Bigr].$$

> 📐 **The gradient, in two lines.** Let $\ell(f)=-y\ln\sigma(f)-(1-y)\ln\bigl(1-\sigma(f)\bigr)$. Since $\sigma'(f)=\sigma(f)\bigl(1-\sigma(f)\bigr)$, we get
> $$\frac{\partial\ell}{\partial f}=-\frac{y}{\sigma}\,\sigma(1-\sigma)+\frac{1-y}{1-\sigma}\,\sigma(1-\sigma)=-y(1-\sigma)+(1-y)\sigma=\sigma(f)-y=p-y.$$
> By the chain rule, $f=w^\top x+b$ gives
> $$\nabla_wL=\frac1n\sum_i(p_i-y_i)\,x_i,\qquad \frac{\partial L}{\partial b}=\frac1n\sum_i(p_i-y_i).$$
> The **prediction error** $p_i-y_i$ weights each customer: a customer predicted at 0.9 who did not leave ($y=0$) pulls the model down hard; a well-predicted customer ($p_i\approx y_i$) hardly pulls it at all. The Hessian, $\frac1nX^\top\operatorname{diag}\bigl(p_i(1-p_i)\bigr)X$, is positive semidefinite: the loss is **convex**, it has **no misleading local minimum**, and gradient descent heads for the global minimum. (These are the maximum likelihood equations of Volume II again; the difference is that we now try to *solve them with an algorithm*, without a closed-form formula.)

### 2.1.3 Gradient descent: one step by hand

Gradient descent repeats: $w\leftarrow w-\eta\,\nabla_wL$, where $\eta>0$ is the **learning rate**, or step size (Volume I, section 1.3.3). Let us see one step, on a tiny dataset: four customers, a single feature $x$ (a "risk score") and the answer $y$ (1 = left).

| Customer | $x$ | $y$ |
|---|---|---|
| 1 | −2 | 0 |
| 2 | −1 | 0 |
| 3 | 1 | 1 |
| 4 | 3 | 1 |

We start from $w=0$, $b=0$. Then $f=0$ everywhere and $p_i=\sigma(0)=0.5$ for all four customers. The prediction errors are $p_i-y_i=(0.5,\ 0.5,\ -0.5,\ -0.5)$. So

$$\nabla_wL=\frac14\bigl[0.5(-2)+0.5(-1)-0.5(1)-0.5(3)\bigr]=\frac{-3.5}{4}=-0.875,\qquad \frac{\partial L}{\partial b}=\frac14(0.5+0.5-0.5-0.5)=0.$$

With a learning rate $\eta=0.5$, the new coefficient is $w=0-0.5\times(-0.875)=0.4375$ (and $b$ does not move). The initial loss is $\ln2\approx0.693$; after the step, it goes down.


The loss goes from 0.693 to 0.396: a single step has already clearly improved the model. Repeated hundreds of times, these steps bring the loss ever closer to its minimum. (Here, a threshold on $x$ separates the two classes perfectly: the loss tends to 0 and $w$ grows without limit, unless the penalty of section 2.1.5 holds it back.) In **stochastic gradient descent** (SGD), we do not compute the gradient on all the customers but on a small batch drawn at random (a *mini-batch*): each step is noisy, but it is $n/\text{batch size}$ times cheaper, which makes learning possible on millions of rows. This is how almost all large-scale models are trained, from linear models to neural networks.

### 2.1.4 Why features must be scaled

In our data, **recency** is expressed in days (from 0 to 365), the **number of orders** is usually a few units, the email open rate is between 0 and 1. Gradient descent on raw features like these is a nightmare: the gradient is dominated by the feature with large values, and the step $\eta$ that avoids an explosion for that one is ridiculously small for the others.

Formally, the speed of convergence depends on the **condition number** $\kappa$, the ratio between the largest and the smallest eigenvalue of the Hessian of the loss near the minimum: for a quadratic loss, the error is multiplied by $\frac{\kappa-1}{\kappa+1}$ at each step at best. The larger $\kappa$, the more the descent zigzags.


On a model with only two features (recency and the number of orders), the condition number of the Hessian is about 377,486 with raw features, and 13.6 once the features are **standardized** (mean 0, standard deviation 1). The chart shows the consequence: with the largest step of the grid for which the loss decreases without oscillating (0.0003), the loss is still 0.50 after 400 iterations (the minimum is 0.342), while the descent on standardized features reaches 0.342, the minimum to within about a millionth.

![Gap to the minimal loss over the iterations, for the same gradient descent. Orange: raw features (the step must stay tiny). Blue: standardized features.](figures/ch02-gradient-scaling.png)

> ⚠️ **Standardizing is not optional… for some models.** Models trained by gradient descent (linear, logistic, neural networks), with a penalty (Ridge, Lasso) or based on **distances** (k-nearest neighbors, SVM) require features on comparable scales. **Trees** and their descendants (forests, boosting) do not need it: they only compare a feature with thresholds, and an increasing transformation (changing the unit, taking the logarithm) changes neither the order nor, therefore, the splits. Chapter 4 will return to these rules in detail (section 4.1).

### 2.1.5 The penalty: a constraint in disguise

When features are numerous or correlated, the coefficients of logistic regression can become large and unstable, and the model overfits. We add a **penalty** to the loss:

$$\min_{w,b}\ L(w,b)+\lambda\,\Omega(w),\qquad \Omega(w)=\|w\|_2^2\ \text{(Ridge)}\quad\text{or}\quad\|w\|_1=\sum_j|w_j|\ \text{(Lasso)}.$$

> 📐 **Penalty and constraint, two faces of the same problem.** By the theory of Lagrange multipliers (Volume I, section 1.3.5), minimizing $L+\lambda\Omega$ amounts to minimizing $L$ **under the constraint** $\Omega(w)\le t$, with $t$ decreasing as $\lambda$ increases. Choosing a larger $\lambda$ means restricting ourselves to a **smaller region** of possible coefficients: the model is less rich, so less prone to overfitting. The region $\|w\|_2\le t$ is a **disk**; the region $\|w\|_1\le t$ is a **diamond** whose corners lie on the axes. The solution is the point where the contour lines of the loss touch the region. On a disk, this point is "anywhere"; on a diamond, it is very often **at a corner**, that is, with **a coefficient exactly equal to zero**. Hence the property of the Lasso: it **selects** features.


![Contour lines of a loss (blue) and allowed region (orange) for an l2 penalty (disk) and an l1 penalty (diamond). The Lasso solution falls on a corner of the diamond, where one coefficient is zero.](figures/ch02-ridge-lasso-geometry.png)

A simple case shows the mechanism without an algorithm: if the features are orthonormal and the loss is quadratic, the Lasso **thresholds** the estimated coefficients $z_j$: $\hat w_j=\operatorname{sign}(z_j)\,(|z_j|-\lambda)_+$, while Ridge **shrinks** them: $\hat w_j=z_j/(1+\lambda)$. With $z=(3,\,0.8,\,-0.3)$ and $\lambda=0.5$, the Lasso gives $(2.5,\ 0.3,\ 0)$ (the small feature disappears) and Ridge gives $(2,\ 0.533,\ -0.2)$ (they all survive, shrunk).

On churn, let us see what the Lasso does as we vary the strength of the penalty. In `scikit-learn`, the setting is called `C` and is the **inverse** of the strength: a small `C` gives a strong penalty.


```text
           AUC l1  AUC l2  n coef. l1  n coef. l2
C                                                
0.001000   0.5000  0.8465         1.0        49.0
0.003162   0.8244  0.8512         5.0        49.0
0.010000   0.8487  0.8557         9.0        49.0
0.031623   0.8561  0.8587        12.0        49.0
0.100000   0.8587  0.8602        25.0        49.0
0.316228   0.8604  0.8605        40.0        49.0
1.000000   0.8604  0.8603        42.0        49.0
3.162278   0.8602  0.8602        43.0        49.0
10.000000  0.8602  0.8602        44.0        49.0
```

Read the table: with a very strong $\ell_1$ penalty ($C=0.001$), **only one** coefficient out of 49 stays nonzero and the cross-validated AUC drops to chance level (0.5); as the penalty is relaxed, the number of nonzero coefficients climbs back up (44 out of 49 for the largest $C$ tested), and the cross-validated AUC rises to a plateau. The best setting here is an **l2** penalty with $C=0.316$ (cross-validated AUC 0.861). The gap with the almost unpenalized model is tiny: with 9,000 customers and a reasonable number of features, regularization does not change much in terms of **performance**; it serves mostly to **stabilize** the coefficients and, for $\ell_1$, to **reduce** the model.

Here is the baseline model that we will keep for the whole chapter: a logistic regression with median imputation (and missing-value indicators), standardization and encoding of the categories, evaluated on the test set.

```python
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score

logistic = make_pipeline(pre_lin, LogisticRegression(C=1.0, max_iter=1000))
logistic.fit(Xtr, ytr)
print(round(roc_auc_score(yte, logistic.predict_proba(Xte)[:, 1]), 4))
```
<!--output-->
```text
0.8656
```

(Here, `pre_lin` is the preprocessing described above: imputation, standardization, encoding.)


With an **AUC** of 0.866 on the test set (the area under the ROC curve: the probability that a customer who left has a higher score than a customer who stayed; 0.5 = chance, 1 = perfect; chapter 5, section 5.1), this baseline is already solid. Let us now see what it **cannot** do.

### 2.1.6 What a linear score cannot write

A linear score is a **sum**: each feature pushes the result in one direction, independently of the others, and in proportion to its value. So it can express neither an **interaction** ("the risk explodes when recency is large *and* satisfaction is low *at the same time*") nor a **threshold** ("nothing happens before 150 days, then everything changes").

The textbook example is the "exclusive or" (XOR): the class depends on the **sign of the product** of two features.


![Two classes laid out as a checkerboard: the class depends on the sign of the product of the two features. No line separates them.](figures/ch02-xor.png)

A logistic regression on these two features gets an AUC of 0.503: **pure chance**. No line separates a checkerboard. Yet if we **add by hand** the "product" feature $x_1x_2$, the AUC rises to 0.936. The information was there; it is the **form** of the rule that was missing. There are two answers: make the right features by hand (interactions, thresholds: this is the *feature engineering* of chapter 4), or use a model that can write nonlinear rules **on its own**. Trees are the first of these models.

> ✅ **Key takeaways.**
> - A supervised model = **family of functions + loss + algorithm**. The linear model computes a score $w^\top x+b$; the logistic (or hinge) loss replaces the 0-1 cost, which cannot be minimized directly.
> - The gradient of the logistic loss is $\frac1n\sum(p_i-y_i)x_i$; **gradient descent** (and its stochastic version, SGD) follows it step by step. It requires **scaled** features: the condition number of the problem depends on it.
> - **Penalty = constraint**: Ridge (disk) shrinks, the Lasso (diamond) sets coefficients to zero. `C` is the inverse of the strength of the penalty.
> - A linear score **can express neither an interaction nor a threshold**; on churn, it still provides a respectable baseline (AUC 0.866).

> 📒 **Practice.** Workbook, chapter 2: application 2.1 (gradient descent written by hand) and application 2.2 (regularization paths), exercises 2.1 to 2.3.


## 2.2 Decision trees

> 💡 **Intuition.** A decision tree is the **questionnaire** an experienced adviser would go through: "Did the customer last order more than 140 days ago? If so, are they satisfied? If not, nothing to fear." Each question cuts the set of customers into two more homogeneous groups, and we start again in each group. The tree **learns by itself** which questions to ask, in what order, and with which thresholds.

Trees have three qualities that explain their success: they are **readable** (you can draw the tree and tell its story), they need **neither scaling nor imputation** to work, and above all they write **nonlinear rules**: thresholds, interactions, effects that change direction from one zone to another. Their flaw, as we will see, is **instability**. This is the flaw that forests (section 2.3) and boosting (section 2.4) will fix.

### 2.2.1 A tiny tree, entirely by hand

Here are ten customers, described by their recency (days since the last order), their satisfaction (from 1 to 5) and whether they left within 90 days.

| Customer | Recency | Satisfaction | Left |
|---|---|---|---|
| 1 | 15 | 4.5 | 0 |
| 2 | 30 | 3.0 | 0 |
| 3 | 45 | 4.0 | 0 |
| 4 | 70 | 4.1 | 0 |
| 5 | 95 | 3.1 | 0 |
| 6 | 120 | 4.4 | 0 |
| 7 | 160 | 3.0 | 1 |
| 8 | 200 | 4.3 | 0 |
| 9 | 260 | 2.9 | 1 |
| 10 | 320 | 3.8 | 1 |

Three customers out of ten left. We are looking for **the best first question**, of the form "is feature $j$ less than or equal to threshold $s$?". To compare it with others, we need a measure of how **homogeneous** a group is.

### 2.2.2 Measuring impurity

In a group where a proportion $p$ of the customers left, we want a measure that is 0 when the group is **pure** ($p=0$ or $p=1$) and largest when it is most mixed ($p=\frac12$). The three usual measures, for two classes, are:

| Measure | Formula | Maximum value (at $p=\frac12$) |
|---|---|---|
| **Gini** impurity | $G=1-p^2-(1-p)^2=2p(1-p)$ | 0.5 |
| **Entropy** (in bits) | $H=-p\log_2p-(1-p)\log_2(1-p)$ | 1 |
| Error rate | $E=\min(p,1-p)$ | 0.5 |

Gini impurity is the one `scikit-learn` uses by default. It can be read as follows: it is the probability of being wrong if we give a customer a label drawn at random from the group. Entropy measures the information (in bits) that is missing to know the outcome. In practice, Gini and entropy almost always give very similar trees; the error rate is too "flat" to guide the construction.


![Impurity of a group as a function of the proportion of customers who left. Gini and entropy (divided by two to fit the scale) have the same bell-like shape; the error rate is a pointed tent.](figures/ch02-impurities.png)

For our group of ten customers ($p=0.3$), the Gini impurity is $1-0.3^2-0.7^2=1-0.09-0.49=0.42$ and the entropy $-0.3\log_20.3-0.7\log_20.7\approx0.881$ bits.

### 2.2.3 The best split: one by one

A question "recency $\le s$?" cuts the customers into a left group (of size $n_L$) and a right group ($n_R$). Its quality is the **decrease in impurity**:

$$\text{gain}(s)=G(\text{parent})-\frac{n_L}{n}\,G(\text{left})-\frac{n_R}{n}\,G(\text{right}).$$

It is enough to try, as candidate thresholds, the **midpoints** between two consecutive values of the sorted feature (the groups are the same whatever the exact threshold chosen in the interval). Let us do it by hand for the threshold $s=140$ (between 120 and 160):

- left group: customers 1 to 6, all of whom stayed ($p=0$): $G=0$;
- right group: customers 7 to 10, three of whom left ($p=\frac34$): $G=1-\frac9{16}-\frac1{16}=0.375$;
- impurity after the split: $\frac6{10}\times0+\frac4{10}\times0.375=0.15$; gain $=0.42-0.15=0.27$.


```text
 threshold left (n, churned) right (n, churned)  impurity after   gain
      22.5              1, 0               9, 3          0.4000 0.0200
      37.5              2, 0               8, 3          0.3750 0.0450
      57.5              3, 0               7, 3          0.3429 0.0771
      82.5              4, 0               6, 3          0.3000 0.1200
     107.5              5, 0               5, 3          0.2400 0.1800
     140.0              6, 0               4, 3          0.1500 0.2700
     180.0              7, 1               3, 2          0.3048 0.1152
     230.0              8, 1               2, 2          0.1750 0.2450
     290.0              9, 2               1, 1          0.3111 0.1089
```

The table repeats this calculation for every recency threshold ("churned" counts the customers who left). The best is indeed $s=140$, with a gain of 0.27. The best satisfaction threshold gives only 0.180: so the first question is "**recency ≤ 140 days?**". On the left, the group is pure: we stop, and the prediction is "stays". On the right, four customers remain (7, 8, 9, 10), one of whom stayed (number 8, very satisfied: 4.3); we start again with satisfaction: the threshold $s=4.05$ separates customers 7, 9 and 10 (satisfaction $\le4.05$, all gone) from customer 8 (stayed). Both leaves are pure: the tree is finished.


![Left: the ten customers in the (recency, satisfaction) plane and the tree's two splits. Right: the tree learned by scikit-learn, which finds exactly the thresholds of the calculation by hand.](figures/ch02-tree-by-hand.png)

`scikit-learn` finds exactly the same result: first split at 140 days, second at 4.05, 3 pure leaves. The tree can be read as two rules: "**if recency exceeds 140 days *and* satisfaction is below 4.05, then the customer leaves**; otherwise they stay". Notice that this rule is an **interaction**: neither recency alone nor satisfaction alone is enough to predict. A linear score could not have written it.

> 📐 **The algorithm, spelled out (CART).** To build a tree from a set of examples: (1) for **each feature** and **each candidate threshold**, compute the impurity gain; (2) keep the split with the **largest gain**; (3) start again **separately** in each of the two groups; (4) stop when a stopping criterion is met (pure group, maximum depth, too few customers). This is a **greedy** algorithm: it chooses the best split *now*, without asking whether a less good split today would allow better splits tomorrow. So it does not necessarily find **the** best tree, but it finds a good one very quickly: by sorting each feature once, evaluating all the thresholds of a feature costs on the order of $n\log n$.
>
> The **prediction** of a leaf is the majority class (or the proportion of customers who left, used as a probability) of the training examples that fall into it. Categorical features are handled with questions such as "is the level in this set?" or, in `scikit-learn`, after encoding as dummies; missing values are handled natively by recent versions.

### 2.2.4 Regression trees

To predict a **quantity** (spend over the next six months, for example), the prediction of a leaf is the **mean** of the values of its examples, and the split criterion is the **reduction in the sum of squared deviations** (deviations from the group mean). A tiny example: six customers, $x$ = number of orders and $y$ = spend (in \$).

| $x$ | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| $y$ | 10 | 14 | 12 | 40 | 44 | 42 |

The overall mean is 27, and the sum of squared deviations is $(10-27)^2+(14-27)^2+\dots=1{,}366$. The split "$x\le3$" gives two leaves: on the left the mean is 12 (deviations −2, +2, 0: sum of squares 8), on the right the mean is 42 (deviations −2, +2, 0: sum of squares 8). After the split, the sum of squares falls from 1,366 to 16: the model predicts 12 for the small buyers and 42 for the big ones. It is a **step function**.


### 2.2.5 How far should the tree grow?

A tree left to grow without limit ends up isolating **each customer** in its own leaf: the training error drops to zero, but the tree has learned the noise. This is the purest example of **overfitting** (Volume III, section 1.3). We control complexity with **hyperparameters**: the maximum depth, the minimum number of customers per leaf, or the maximum number of leaves.

Let us see it on churn: for increasing depths, we measure the AUC on the training set and, by five-fold cross-validation **inside** the training set, on customers the tree has not seen.


![AUC of a decision tree by maximum depth: on the training set it keeps rising, in cross-validation it reaches a peak and then goes back down.](figures/ch02-tree-depth.png)

The training curve (orange) keeps rising, up to 0.981 at a depth of 14. The validation curve (blue) rises up to a depth of **5** (AUC 0.863), then **goes back down**: beyond that, the tree memorizes. This is the classic signature of the bias-variance tradeoff. A tree that is too short (depth 2) is too simple (AUC 0.793 in validation); a tree that is too deep (14) has too much freedom (0.749). On the test set, the tree of depth 5 gets an AUC of **0.885**, against 0.866 for logistic regression.

```python
from sklearn.tree import DecisionTreeClassifier

tree = DecisionTreeClassifier(max_depth=d_opt, min_samples_leaf=5, random_state=0)
tree.fit(Xtr_o, ytr)
print(round(roc_auc_score(yte, tree.predict_proba(Xte_o)[:, 1]), 4))
```
<!--output-->
```text
0.8847
```

(Here, `Xtr_o` is the training table with its categories turned into dummies, and `d_opt` the depth chosen by cross-validation.)

**Another way to limit it: pruning.** Rather than forbidding the tree to grow, we let it grow and then **cut the branches** that contribute too little. **Cost-complexity** pruning minimizes
$$R_\alpha(T)=R(T)+\alpha\,|T|,$$
where $R(T)$ is the error of the tree $T$ on the training set, $|T|$ its number of leaves and $\alpha\ge0$ the price of one more leaf. For $\alpha=0$, we keep everything; as $\alpha$ increases, we first remove the branch whose removal costs the least per leaf removed, and so on up to the root. We get a **sequence of nested trees**, and cross-validation chooses $\alpha$.


![Cost-complexity pruning: the cross-validated AUC (blue curve, left axis) against the price α of a leaf, and the number of leaves of the tree (gray dashes, right axis). The maximum (orange dotted line) corresponds to a small tree of about twenty leaves; a full tree of 458 leaves generalizes less well.](figures/ch02-tree-pruning.png)

Here, pruning selects $\alpha\approx0.0006$: a tree of 20 leaves (instead of 458 for the full tree), with a validation AUC of 0.861 and a test AUC of 0.873. The two methods (limiting the depth, pruning) lead to comparable trees: let us remember that **the complexity of a tree is a setting to be chosen by validation**, never to be left at its maximum.

### 2.2.6 What trees can write: nonlinear effects and interactions

On the churn data, logistic regression reaches 0.866 and the tree of depth 5 reaches 0.885: a **single** tree already does a little better than the linear model. Where does the gap come from? Not from one great discovery, but from **several small shapes** that the linear score cannot write. Let us look at the two most telling ones.

**An effect that saturates: the number of orders.** A linear score gives a feature an effect that always goes **in the same direction and at the same pace**: each additional order subtracts the same amount of log-odds, whether we go from 0 to 1 order or from 11 to 12. But the risk of churn does not behave that way: it is very high for customers who **ordered nothing** in twelve months, it drops from the first orders on, then **levels off**: beyond half a dozen orders, one more changes nothing.


![Left: the observed churn rate by number of orders (gray dots), the prediction of a logistic regression (a smooth curve that has no plateau) and that of a tree (a staircase that follows the jump at 0 orders and the plateau). Center and right: predicted probability of churn as a function of age and number of orders, by a logistic regression (slanted bands) and by a tree (rectangles).](figures/ch02-regions-linear-tree.png)

The observed churn rate is 42% for customers with no order, 15% for those with one or two, 2% from six on. With this single feature, logistic regression reaches a test AUC of 0.766 and the tree of depth 3 reaches 0.762: the difference is small, but the tree draws what the data show (a jump, then a plateau), while the logistic curve keeps going down. With **two** features (the number of orders and age), the maps on the right show the difference in **form**: logistic regression can only draw slanted bands, while the tree cuts out rectangles, and in particular isolates the horizontal band of customers with no order. The AUC rises to 0.814 for the former and to 0.831 for the latter.

**An interaction: two conditions at once.** Recency and satisfaction illustrate the other limit. Let us look at the observed churn rate according to whether recency exceeds 150 days and whether satisfaction is below 3.2 (leaving aside the customers whose satisfaction is missing), then compare it with what an **additive** (logistic) model on these two features predicts.


```text
   recency satisfaction  customers  observed  additive
> 150 days        < 3.2        562     0.717     0.507
> 150 days        ≥ 3.2       1350     0.217     0.291
≤ 150 days        < 3.2       1063     0.121     0.159
≤ 150 days        ≥ 3.2       4888     0.064     0.060
```

In the corner "recency > 150 days *and* satisfaction < 3.2" (562 training customers), the observed churn rate is **72%**. For customers who meet neither condition, it is 6%; each condition **alone** raises it to 12% (low satisfaction) or 22% (high recency); the two **together** multiply it by 11. But an additive model can only **add** the two effects (on the log-odds scale): it predicts 51% for the corner, twenty points below reality, and overestimates the two neighboring cells (29% and 16% predicted, against 22% and 12% observed). A tree writes this with two questions.

> 💡 **The programmed truth.** These data are simulated: we can therefore reveal what produces them. The risk of churn does contain a sharp rise when recency exceeds **150 days** *and* satisfaction is below **3.2** (an interaction term), an effect of the number of orders that **saturates** at six, extra risk for long-standing customers with no order at all, and other interactions (three support tickets and many returns; many purchases on promotion without the loyalty program). The linear model captures the regular part; trees also capture these irregular shapes, and the sum of these small gains explains the overall gap between 0.866 and 0.885.

### 2.2.7 The weak point: instability

If trees are so convenient, why not stop here? Because a tree is **unstable**: a small change in the data can completely change the first question, and therefore everything that follows. Since the algorithm is greedy, a split almost as good as the best one, but on another feature, changes the whole rest of the tree.

Let us measure it on a modest dataset: we draw 30 subsamples of **2,000 customers** from the training set, fit a tree of depth 4 on each one and look at **which feature opens the tree**. (With the full 9,000 customers, the first feature would almost always be the same; it is the **threshold** and the **rest** that move, as we will see below.)


Over 30 subsamples of 2,000 customers, 4 different features open the tree: `recency_days` in 19 cases, `age` in 5 cases, and the other features in the remaining cases. And even when the feature is the same, the threshold changes: with the 9,000 customers, a single feature opens all 30 bootstrap trees, but the threshold of the first split goes from 155.5 to 312.5 days. The predictions of two trees fitted on 2,000 customers have an average correlation of only 0.78 on the test set: **each tree tells a different story**. In the terms of chapter 1, a deep tree has low **bias** and high **variance**. And there is a universal remedy for variance: **averaging**. That is the subject of the next section.

> ✅ **Key takeaways.**
> - A tree asks a series of questions "feature ≤ threshold?"; it is built **greedily**, by maximizing at each step the **decrease in impurity** (Gini or entropy in classification, sum of squares in regression).
> - It captures **thresholds and interactions** and requires neither standardization nor a model of the distribution of the data; its rules are readable.
> - Its complexity (depth, minimum leaf size, cost-complexity pruning $R(T)+\alpha|T|$) is a **hyperparameter to tune by cross-validation**.
> - It is **unstable**: high variance, hence forests (2.3) and boosting (2.4).

> 📒 **Practice.** Workbook, chapter 2: application 2.3 (building a tree by hand and then with `scikit-learn`, pruning), exercises 2.4 to 2.6.


## 2.3 Random forests

> 💡 **Intuition.** Ask a single expert to estimate the weight of an ox: they will be wrong, in one direction or the other. Ask a hundred **independent** experts and take the average: errors of opposite signs cancel out, and you land very close to the truth. A random forest is this crowd: hundreds of trees, each trained on a slightly different version of the data, whose predictions are averaged. Each tree is unstable (section 2.2.7); **the average hardly is any more**.

### 2.3.1 Bagging: averaging trees trained on bootstrap samples

The idea is called **bagging** (*bootstrap aggregating*, Breiman, 1996). To build $B$ trees, we repeat $B$ times: (1) draw a **bootstrap sample**: $n$ customers drawn **with replacement** from the training set (some customers appear several times, others never); (2) fit a deep tree on this sample. To predict, we average the $B$ predicted probabilities (or take the majority vote).

How many distinct customers does a bootstrap sample contain? A given customer is **not** drawn at a given draw with probability $1-\frac1n$, so they are **never** drawn over the $n$ draws with probability $\bigl(1-\frac1n\bigr)^n\to e^{-1}\approx0.368$. A bootstrap sample therefore contains, on average, **63.2%** of the distinct customers, and about **36.8%** of the customers are left aside. These "out-of-bag" customers will be useful in 2.3.4.


A check on our training set: a bootstrap sample contains 63.4% of distinct customers, for a theoretical value of 63.2%.

### 2.3.2 Why averaging reduces variance: the formula

Let $T_1,\dots,T_B$ be $B$ predictions (those of $B$ trees, at a fixed point $x$), with the same variance $\sigma^2$ and pairwise **correlation** $\rho$. Their average has variance

$$\operatorname{Var}\Bigl(\frac1B\sum_{b=1}^BT_b\Bigr)=\frac1{B^2}\Bigl[\underbrace{B\sigma^2}_{\text{variances}}+\underbrace{B(B-1)\rho\sigma^2}_{\text{covariances}}\Bigr]=\rho\,\sigma^2+\frac{1-\rho}{B}\,\sigma^2.$$

> 📐 **Reading the formula.** The second term, $\frac{1-\rho}B\sigma^2$, **vanishes as $B$ increases**: it is the part of the variance that averaging eliminates. The first, $\rho\sigma^2$, **stays**: if the trees are correlated, averaging forever does not remove their common error. Two extreme cases: if the trees were **independent** ($\rho=0$), the variance would be divided by $B$; if they were **identical** ($\rho=1$), averaging would be useless and the variance would stay at $\sigma^2$. Another point is worth noting: averaging does not change the **bias** (it is the average of the biases), which is why we average **deep** trees, with low bias and high variance.

A numerical example with $\sigma^2=1$ and $\rho=0.3$: for $B=1$ the variance is 1; for $B=10$, $0.3+0.07=0.37$; for $B=100$, $0.3+0.007=0.307$; as $B\to\infty$, $0.3$. We have eliminated almost all the "avoidable" variance with about a hundred trees, but never the 30% due to correlation.

Let us see what this gives with real trees. We draw 12 subsamples of 4,500 customers from the training set (12 different "datasets"); on each one we fit 30 bootstrap trees. For 800 customers of the test set, we measure the variance of the prediction of a single tree, then of the average of 5, 15, 30 trees, **from one dataset to another**.


```text
 trees averaged  measured variance  formula ρσ² + (1−ρ)σ²/B
              1            0.03060                  0.03271
              5            0.00709                  0.00774
             15            0.00340                  0.00358
             30            0.00253                  0.00254
```

The variance of a single tree is 0.0327; the estimated correlation between two trees from the same dataset is 0.05, which sets a floor $\rho\sigma^2\approx0.0015$. The correlation is modest in absolute terms because a large share of the variance of a deep tree comes from the randomness of the bootstrap itself, which averaging eliminates; but it is the remaining share that matters when $B$ is large. By averaging 30 trees, the measured variance falls to 0.0025, a division by about 12.9; the right-hand column shows that the formula, fed with these two estimates, recovers the measured variances (up to sampling error: only 12 datasets).


### 2.3.3 The random forest: decorrelating the trees

Bagging has a flaw: if one feature is very predictive (recency, here), **all** the trees use it in their first split, so they look alike: $\rho$ stays high. **Random forests** (Breiman, 2001) add a simple idea: at **each split**, the tree considers only a **randomly drawn subset** of $m$ features out of $p$ (by default $m=\sqrt p$ in classification). A dominant feature is no longer available at every split; the trees are forced to explore other paths, and so to become **decorrelated**. Each individual tree is a little less good (it has fewer choices), but the average is better, because $\rho$ has gone down.


In the same experiment, but with $m=\sqrt p$ features drawn at each split, the correlation between two trees goes from 0.046 to 0.039 (floor: from 0.0015 to 0.0011), and the variance of the average of 30 trees falls from 0.0025 to 0.0011, a division by more than two, although each tree taken alone has a comparable variance (0.0273 against 0.0327). Decorrelating gains more than what is lost by impoverishing each tree.

### 2.3.4 The out-of-bag error: free validation

Each tree has seen only 63.2% of the customers. For each customer $i$, we can therefore let **only the trees that never saw them** vote, about 37% of the forest: we get an **honest** prediction for this customer, as in cross-validation, but without training a single extra model. This is the **out-of-bag** (OOB) estimate. We use it to tune the hyperparameters of a forest at no cost.


```python
from sklearn.ensemble import RandomForestClassifier

forest = RandomForestClassifier(n_estimators=300, min_samples_leaf=5, max_features="sqrt",
                                oob_score=True, n_jobs=1, random_state=0)
forest.fit(Xtr_o, ytr)
print(round(roc_auc_score(yte, forest.predict_proba(Xte_o)[:, 1]), 4))
```
<!--output-->
```text
0.8964
```

A forest of 300 trees gets an AUC of **0.896** on the test set, against 0.885 for the single tree of depth 5 and 0.866 for logistic regression. The out-of-bag estimate, computed **without using the test set**, gives 0.888: it is close to the test value, with a slight pessimism (each customer is evaluated by only about 37% of the trees, that is, by a smaller sub-forest).

### 2.3.5 How many trees? Which settings?

A peculiarity of forests: **adding trees does not cause overfitting**. Performance rises and then levels off, because the error of the average converges to a limit as $B\to\infty$ (this is the law of large numbers applied to trees; the term $\rho\sigma^2$ of the formula is a floor, not a risk). So it is enough to take "enough" trees: more is only slower.


![AUC of a forest on the test set by number of trees: it rises quickly, then forms a plateau.](figures/ch02-forest-n-trees.png)

With a single tree of the forest, the AUC is 0.752; with 25 trees, 0.891; with 300, 0.896. Beyond a few dozen trees, the gain becomes marginal.

The settings that really matter lie elsewhere: the **depth** or the **minimum leaf size** (the bias-variance tradeoff of each tree), and above all `max_features`, the fraction of features examined at each split. Here is its effect, measured with the out-of-bag error (so without touching the test set):

```text
 max_features (fraction)  OOB AUC  test AUC
                    0.05   0.8701    0.8814
                    0.10   0.8821    0.8925
                    0.20   0.8848    0.8967
                    0.40   0.8852    0.8948
                    0.70   0.8854    0.8945
                    1.00   0.8826    0.8942
```

The out-of-bag AUC is highest for a fraction of 0.70 of the features (0.885), against 0.883 when we examine them all (this is pure bagging) and 0.870 when we examine almost none. Too few features: each tree is too poor; too many: the trees look alike. The peak lies in between, and it is not very marked: of all models, forests are **the most tolerant of poor settings**.

### 2.3.6 Which features matter? Importance and its traps

A forest cannot be read like a tree, but we can ask it **which features it uses the most**. Two measures compete.

- **Impurity importance** (*mean decrease in impurity*, MDI) adds up, for each feature, the decreases in impurity over all the splits where it is used. It is free (computed during training), but it is **biased**: it favors features with **many distinct values** (a continuous feature offers many more possible thresholds, so many more opportunities to find a split that improves the training impurity *by chance*) and it is computed **on the training set**, so it also rewards what the forest has memorized.
- **Permutation importance** randomly shuffles the values of **one** feature on **unseen** data (the test set) and measures the **drop in performance**: if the model collapses, the feature matters; if nothing changes, it does not.

To see the bias, we add two **pure noise** features to the dataset: one continuous (drawn from a normal distribution), the other an "identifier" with 2,000 integer values. They contain no information about churn.


![The eight most important features according to impurity and the two pure noise features (in orange) added to the table, with two measures of importance. Impurity importance (left) gives importance to the noise; permutation importance on the test set (right) brings it back to zero.](figures/ch02-forest-importances.png)

Among the 47 columns, impurity importance ranks the continuous noise feature **11th** and the random identifier **12th**, that is, among the first columns, ahead of features that carry real information: the identifier, with no information at all, receives an importance of 0.0358. Permutation importance gives −0.0005 and 0.0001 to the two noise features: **zero, or nearly so**, which is the right answer.

> ⚠️ **Two precautions.** (1) Never rely on impurity importance to compare features of different types (continuous against categories with few levels): prefer permutation importance, computed on test data. (2) When two features are **strongly correlated**, the forest splits the importance between them (and permutation underestimates each one, because the other "compensates"): importance says *what the model uses*, not *what causes the phenomenon*. Section 5.3 will take up interpretation more completely (Shapley values, PDP).

> ✅ **Key takeaways.**
> - **Bagging** averages deep trees trained on bootstrap samples; the variance of the average is $\rho\sigma^2+\frac{1-\rho}B\sigma^2$: it falls with $B$ but cannot go below $\rho\sigma^2$.
> - The **random forest** lowers $\rho$ by leaving only a subset of the features available at each split: the trees look less alike, the average is better.
> - The **out-of-bag error** (63.2% / 36.8% of the customers) is free validation. **Adding trees does not cause overfitting.**
> - The settings that matter: depth or leaf size, `max_features`. A forest is robust and needs little tuning.
> - **Impurity** importance is biased (features with many values); prefer **permutation** importance, measured on unseen data.

> 📒 **Practice.** Workbook, chapter 2: applications 2.4 (bagging written by hand) and 2.5 (importances and noise features), exercises 2.7 to 2.8.


## 2.4 Gradient boosting: XGBoost and LightGBM

> 💡 **Intuition.** A forest gathers **independent** trees and averages them. **Boosting** does the opposite: it builds the trees **one at a time**, each one in charge of **correcting the errors** of the ensemble built so far. We start with a crude prediction (the mean), look at where we go wrong, train a small tree to predict *these errors*, add it (with a cautious weight), and start again. Forests reduce **variance**; boosting mainly reduces **bias**. On tabular data, it is today the most effective family of models.

### 2.4.1 An example by hand: two rounds of boosting

Six customers, a feature $x$ (the number of orders) and a spend $y$ (in \$).

| $x$ | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| $y$ | 3 | 5 | 4 | 12 | 20 | 13 |

**Round 0.** The simplest model predicts the **mean**: $F_0(x)=\frac{3+5+4+12+20+13}6=9.5$. The **residuals** (reality minus prediction) are $r^{(1)}=y-F_0=(-6.5,\ -4.5,\ -5.5,\ 2.5,\ 10.5,\ 3.5)$.

**Round 1.** We fit a very small tree (a single split, a "stump") to **predict the residuals**. The best split is "$x\le3$": the mean of the residuals is $-5.5$ on the left and $+5.5$ on the right. Instead of adding the whole correction, we add only half of it (the **learning rate** is $\nu=0.5$): $F_1=F_0+0.5\times\text{stump}_1$. On the left, $F_1=9.5-2.75=6.75$; on the right, $F_1=9.5+2.75=12.25$.

**Round 2.** We recompute the residuals $r^{(2)}=y-F_1$ and fit a new stump. This time, the best split is "$x\le4$": it isolates the large spends of customers 5 and 6. After these two rounds, the prediction is 5.6875 for customers 1 to 3, 11.1875 for customer 4 and 14.375 for customers 5 and 6. And so on.


```text
 x    y  F0  residual 1    F1  residual 2     F2
 1  3.0 9.5        -6.5  6.75       -3.75  5.688
 2  5.0 9.5        -4.5  6.75       -1.75  5.688
 3  4.0 9.5        -5.5  6.75       -2.75  5.688
 4 12.0 9.5         2.5 12.25       -0.25 11.188
 5 20.0 9.5        10.5 12.25        7.75 14.375
 6 13.0 9.5         3.5 12.25        0.75 14.375
```

![The six customers (orange dots) and the prediction of the boosting model (blue curve) after 0, 1, 2 and 100 rounds. At each round, the step function moves closer to the data.](figures/ch02-boosting-by-hand.png)

The table and the figure show the mechanism: the sum of squared errors goes from 221.5 (round 0) to 85.4 (round 1), then to 44.7 (round 2). Each round reduces the error that remains, and the learning rate $\nu$ prevents correcting everything at once, which avoids fitting the noise. After 100 rounds, the model reproduces the data almost exactly: boosting has a bias that tends to zero, and that is precisely why it must be **stopped in time**.

### 2.4.2 Gradient boosting: gradient descent in the space of functions

The example looks like a handyman's trick: "fit the residuals". Friedman (2001) showed that it is in fact a **gradient descent**, not on parameters, but **on the function itself**. This lets us handle any loss, not only the squared one.

> 📐 **The derivation.** We look for a function $F$ that minimizes the total loss $L(F)=\sum_{i=1}^n\ell\bigl(y_i,F(x_i)\bigr)$. Let us treat the values $F(x_1),\dots,F(x_n)$ as $n$ parameters. Gradient descent would move them in the direction opposite to the gradient:
> $$F(x_i)\leftarrow F(x_i)-\nu\,\frac{\partial\ell\bigl(y_i,F(x_i)\bigr)}{\partial F(x_i)}.$$
> The problem: we do not want to modify only the $n$ observed values, but to obtain a function that **generalizes**. So we fit a small tree $h$ to **approximate** the $n$ values $r_i=-\partial\ell/\partial F(x_i)$ (the "pseudo-residuals"), then add $\nu\,h$ to $F$. The algorithm is therefore:
> 1. $F_0=\arg\min_c\sum_i\ell(y_i,c)$ (a constant);
> 2. for $m=1,\dots,M$: compute the pseudo-residuals $r_i^{(m)}=-\Bigl[\dfrac{\partial\ell(y_i,F)}{\partial F}\Bigr]_{F=F_{m-1}(x_i)}$; fit a tree $h_m$ to the $r_i^{(m)}$; set $F_m=F_{m-1}+\nu\,h_m$.
>
> **Squared loss** $\ell=\frac12(y-F)^2$: $r_i=y_i-F(x_i)$: the pseudo-residual is the **ordinary residual**. This is the case of the example. **Logistic loss** (classification), with $F$ the **log-odds** and $p=\sigma(F)$: we showed (section 2.1.2) that $\partial\ell/\partial F=p-y$, so $r_i=y_i-p_i$: each tree learns the gap between reality and the probability currently predicted. Changing the loss (absolute value, quantile loss, Poisson loss…) changes **nothing** in the algorithm.

A few settings follow from this view. The learning rate $\nu$ plays the role of the step size in gradient descent: when small, it is cautious but requires many trees. The **depth** of the trees $h_m$ sets the **order of the interactions** that the model can represent: with stumps (depth 1), the final model is a sum of functions of **a single feature**; with depth 3, it can combine up to three features in the same term. Finally, as with forests, we can use only a **random fraction** of the customers (*subsample*) and of the features (*colsample*) at each round: **stochastic boosting** reduces the variance and speeds up the calculation.

### 2.4.3 XGBoost: a regularized objective and a closed-form formula

**XGBoost** (Chen and Guestrin, 2016) takes up this scheme and brings three fundamental improvements. First, a **regularized** objective: the loss plus a penalty on the complexity of the tree, $\Omega(h)=\gamma\,T+\frac12\lambda\sum_jw_j^2$ ($T$ leaves, $w_j$ the value of leaf $j$). Next, a **second-order** expansion of the loss: with $g_i=\partial\ell/\partial F$ and $h_i=\partial^2\ell/\partial F^2$ computed at the previous round, the cost of a tree can be rewritten

$$\widetilde{\mathcal L}=\sum_{j=1}^T\Bigl[G_jw_j+\tfrac12\,(H_j+\lambda)\,w_j^2\Bigr]+\gamma\,T,\qquad G_j=\sum_{i\in\text{leaf }j}g_i,\quad H_j=\sum_{i\in\text{leaf }j}h_i.$$

> 📐 **The formulas to remember.** This is a quadratic in $w_j$, smallest at
> $$w_j^*=-\frac{G_j}{H_j+\lambda},\qquad\text{with value}\qquad-\frac12\,\frac{G_j^2}{H_j+\lambda}.$$
> The **quality of a split** (which separates a node into left and right) is therefore the decrease in cost it brings:
> $$\text{gain}=\frac12\Bigl[\frac{G_L^2}{H_L+\lambda}+\frac{G_R^2}{H_R+\lambda}-\frac{(G_L+G_R)^2}{H_L+H_R+\lambda}\Bigr]-\gamma.$$
> A split is made only if its gain is **positive**: $\gamma$ is a built-in pruning threshold. For the logistic loss, $g_i=p_i-y_i$ and $h_i=p_i(1-p_i)$.

A numerical example. At round 1 of a logistic model, we start from $F_0=0$, so $p_i=0.5$ for everyone. Four customers fall into a node, with $y=(1,0,1,1)$: $g_i=(-0.5,\ +0.5,\ -0.5,\ -0.5)$ and $h_i=0.25$ everywhere. If the node stays a leaf: $G=-1$, $H=1$ and, with $\lambda=1$, $w^*=\frac{1}{1+1}=0.5$ (we raise the log-odds by 0.5; without regularization, it would be $1$). If a split separates customers $\{1,2\}$ from $\{3,4\}$: $G_L=0$, $H_L=0.5$; $G_R=-1$, $H_R=0.5$, so

$$\text{gain}=\tfrac12\Bigl[\tfrac{0}{1.5}+\tfrac{1}{1.5}-\tfrac{1}{2}\Bigr]=\tfrac12\bigl(0.667-0.5\bigr)\approx0.083\ \ (\gamma=0).$$


The code confirms the calculation: the leaf value is 0.50 (1.00 without regularization) and the gain of the split is 0.083. The regularizer $\lambda$ **shrinks** the leaf values, especially for leaves that rest on few customers (small $H_j$): it is a protection against overfitting, built into the algorithm.

Third contribution: XGBoost is **fast**. It groups the values of the features into **histograms** (at most 256 bins): instead of trying every threshold, it tries only 255, so the cost of the search for the best threshold no longer depends on $n$ (filling the histograms still takes one quick pass over the data).

### 2.4.4 LightGBM and the choice of a growth strategy

**LightGBM** (Ke et al., 2017) goes further in speed. It uses histograms too, and adds two ideas: **leaf-wise growth** and saving computation on the data. XGBoost (by default) grows the tree **level by level**: all the leaves of the current level are split, then those of the next level. LightGBM splits at each step **the leaf with the largest gain**, wherever it is: the tree becomes asymmetric, sometimes with one long deep branch, and reduces the error faster for the same number of leaves. The main setting is therefore no longer the depth but the **number of leaves** (`num_leaves`), with a safeguard on the minimum leaf size (`min_child_samples`). The `scikit-learn` version, `HistGradientBoostingClassifier`, follows the same philosophy and requires no extra installation.

Three common precautions: (1) boosting **overfits if left running**, hence **early stopping** (next section); (2) it is **sensitive to label noise** (it insists on the badly predicted customers, even when it is just chance); (3) it **does not extrapolate**: like any tree-based model, it predicts a constant value outside the range of the training data.

### 2.4.5 Tuning boosting: learning rate, number of trees and early stopping

The learning rate $\nu$ and the number of trees $M$ are linked: halving $\nu$ means roughly doubling $M$ to reach a comparable level of performance. Rather than choosing $M$ by hand, we take a small $\nu$ and **stop when the validation loss stops falling**: this is **early stopping**. For this we set aside part of the training set (here 20%) as a **validation set**, distinct from the test set.


![Logistic loss on the validation set by number of trees, for three learning rates. Each curve goes through a minimum and then rises again: the model starts to overfit. The smaller the learning rate, the later the minimum is reached.](figures/ch02-boosting-rate-trees.png)

The three curves have the same shape: the validation loss falls, goes through a **minimum**, then **rises again** (the model starts to fit the noise of the training set). With a learning rate of 0.3, the minimum is reached after 16 trees (loss 0.2612); with 0.1, after 57 (0.2490); with 0.03, after 246 (0.2500). The learning rates 0.1 and 0.03 reach equivalent minima, clearly better than that of 0.3, which is too large and overshoots the bottom: a small learning rate reaches a minimum that is roughly as good or better, at the price of more trees. The rule of thumb is to take a learning rate from 0.02 to 0.1 and let early stopping decide the number of trees.

Here is how to use XGBoost and LightGBM, with early stopping (the categories are passed as the `pandas` type `category`):

```python
import xgboost as xgb

xg = xgb.XGBClassifier(n_estimators=1000, learning_rate=0.05, max_depth=4, subsample=0.8, colsample_bytree=0.8,
                       enable_categorical=True, early_stopping_rounds=30, eval_metric="logloss", n_jobs=1, random_state=0)
xg.fit(Xa, ya, eval_set=[(Xv, yv)], verbose=False)
print(xg.best_iteration, round(roc_auc_score(yte, xg.predict_proba(Xte_c)[:, 1]), 4))
```
<!--output-->
```text
227 0.8982
```

```python
import lightgbm as lgb

lg = lgb.LGBMClassifier(n_estimators=1000, learning_rate=0.05, num_leaves=15, subsample=0.8, subsample_freq=1,
                        colsample_bytree=0.8, n_jobs=1, random_state=0, verbose=-1)
lg.fit(Xa, ya, eval_set=[(Xv, yv)], callbacks=[lgb.early_stopping(30, verbose=False)])
print(lg.best_iteration_, round(roc_auc_score(yte, lg.predict_proba(Xte_c)[:, 1]), 4))
```
<!--output-->
```text
198 0.9026
```

(Here, `Xa`/`ya` are 80% of the training set and `Xv`/`yv` the 20% set aside for validation; `Xte_c` is the test set, with categories as type `category`.)


The two libraries keep 228 trees (XGBoost, which numbers its rounds from 0: round 227 is the 228th) and 198 trees (LightGBM), and get test AUCs of 0.898 and 0.903 respectively: similar values (the difference of 0.004 comes from implementation details: level-wise or leaf-wise growth, histograms, treatment of categories), because the underlying algorithm is the same. The other usual settings, with their orders of magnitude: depth 3 to 8 (XGBoost) or 15 to 63 leaves (LightGBM); minimum leaf size; `subsample` and `colsample_bytree` from 0.5 to 1; regularization $\lambda$ from 0 to 10. Chapter 1 (section 1.5, ➕) presents the methods for searching them systematically.

### 2.4.6 Missing values and categories: no tricks needed

Modern tree-based models handle **natively** two difficulties that keep a linear model busy: missing values and categories with many levels.

- **Missing values.** At each split, XGBoost, LightGBM and `HistGradientBoostingClassifier` **learn** which side to send the customers whose value is missing, by choosing the direction that reduces the loss the most. No imputation: and the **fact of being missing**, often informative (here satisfaction is missing more often when it is low), is used directly.
- **Categories.** A feature like `city` (20 levels) would give 20 columns with dummy encoding. LightGBM and `HistGradientBoostingClassifier` search directly, for a categorical feature, for **the best division of the levels into two sets**.


```text
                                    treatment  test AUC
         native (NaN kept, native categories)    0.9025
              NaN kept, categories as dummies    0.9018
        NaN kept, categories as integer codes    0.9013
median in place of NaN, categories as dummies    0.9019
```

On churn, the native treatment (missing values kept, native categories) gives an AUC of 0.903; the same categories passed as dummies, 0.902; as arbitrary integer codes (a "3" for City D, which makes no sense), 0.901; and, if we first **impute** the missing values with the median (and therefore lose the "missing" information), 0.902. The gaps are tiny (at most 0.001 of AUC), of the order of the sampling noise: in these data, the important features are numeric and almost all filled in, and the only category with many levels (the city) has a modest effect. So do not conclude from these figures that one treatment "beats" another; remember that the native treatment **costs nothing** and simplifies the code. On data richer in categories or in informative missing values, the gap widens.

### 2.4.7 The match: logistic regression, tree, forest, boosting

Let us now compare the four families on **the same split** and with **the same measure**. We measure the AUC in two ways: by **five-fold cross-validation** inside the training set (which also gives a spread), and on the **test set**, which we open only once.


```text
              model  cross-validated AUC (mean)  std across folds  test AUC  test logistic loss
logistic regression                      0.8605            0.0098    0.8659              0.2816
 tree (tuned depth)                      0.8630            0.0066    0.8847              0.2584
      random forest                      0.8856            0.0085    0.8963              0.2608
  gradient boosting                      0.8900            0.0077    0.9025              0.2437
```

![AUC of four families of models on churn: mean and standard deviation over five cross-validation folds (blue circles) and value on the test set (orange diamonds).](figures/ch02-model-comparison.png)

Let us read this in three steps.

1. **The ranking.** On the test set, logistic regression gets 0.866, the tree 0.885, the forest 0.896 and boosting 0.903. In cross-validation, the order is the same for the forest and boosting (0.886 and 0.890, against 0.860 for logistic regression, with standard deviations across folds of about 0.008): their lead clearly exceeds this spread. The tree, on the other hand, is **indistinguishable** from logistic regression in cross-validation (0.863, standard deviation 0.007) although it beats it on the test set: do not draw a conclusion from a single number. Notice also that, for all the models, the test AUC is a little higher than the cross-validated one: in cross-validation, each model learns from only 80% of the training set (7,200 customers); the final model sees all 9,000, and flexible models benefit more from additional data (learning curves, section 1.3).
2. **The paired comparison.** To know whether the advantage of boosting over logistic regression is **real**, we do not compare two separate confidence intervals: we compare the two models **on the same customers**. Fold by fold, boosting wins by 0.030 of AUC on average (from 0.020 to 0.035 depending on the fold). On the test set, a **paired bootstrap** (we resample the same 3,000 customers 400 times and recompute the difference) gives an AUC gap of 0.037 with a 95% interval of [0.025, 0.049]. Between boosting and the forest, the mean gap is 0.006 with an interval of [−0.001, 0.014]. Between the forest and logistic regression, 0.030 [0.021, 0.042]. An interval that contains zero signals a difference that we cannot tell apart from sampling chance.
3. **The logistic loss** (last column) judges the **probabilities** and no longer just the ranking. Here again boosting comes first (0.244) and logistic regression last (0.282; lower is better), but the tree (0.258) passes just ahead of the forest (0.261), although its AUC is lower. So a model can very well **rank** the customers and **estimate** their probabilities poorly; the loss alone does not say whether the stated probabilities can be trusted. Checking this, and correcting it, is the subject of section 5.2.

> 💡 **Why trees win here.** The gap in AUC is not a law of nature: it depends on the data. In the simulation, the risk of churn depends on **thresholds** and **interactions** (recency above 150 days *and* satisfaction below 3.2; three support tickets *and* many returns; many purchases on promotion *without* the loyalty program…) that logistic regression cannot write. On data where the effects are regular and without marked interactions, a well-tuned logistic regression would have **matched** boosting. That is why we always keep it as a **baseline** (chapter 1, section 1.4): if boosting does not clearly beat it, it is not worth its complexity.

> ⚠️ **The test set is opened once.** We looked at the test set for each family in order to compare them here: this is a demonstration. In a real situation, we would choose the model **by cross-validation on the training set**, and open the test set only **once**, for the chosen model.

> ✅ **Key takeaways.**
> - **Gradient boosting** builds trees **sequentially**: each tree fits the **pseudo-residual** $-\partial\ell/\partial F$ of the current model (the residual for the squared loss, $y-p$ for the logistic loss), weighted by a small learning rate $\nu$. It is a gradient descent **in the space of functions**.
> - **XGBoost** adds a regularized objective and a second-order expansion: leaf value $-G/(H+\lambda)$, explicit split gain. **LightGBM** and `HistGradientBoostingClassifier` add leaf-wise growth, on histograms.
> - The main settings: a small **learning rate** $\nu$, the **number of trees through early stopping**, depth/leaves, subsampling, regularization.
> - Tree-based models handle **missing values** and **categories** without tricks; they do not need standardization; they do not extrapolate.
> - Compare **on the same data and the same folds**, with a **paired** gap and its uncertainty; keep a simple **baseline**.

> 📒 **Practice.** Workbook, chapter 2: applications 2.6 (boosting written by hand), 2.7 (XGBoost and LightGBM: settings, missing values, categories) and 2.8 (the match of the models, with a paired comparison), exercises 2.9 and 2.10.


## 2.5 ➕ Going further: SVM and kernels, k-nearest neighbors, naive Bayes

> 🧭 **Optional section.** Three classic families, which you will still meet often and which each illustrate a useful idea: the **margin** and the **kernel** trick (SVM), **resemblance** (k-nearest neighbors), the **independence assumption** (naive Bayes). On medium-sized tabular data, boosting generally beats them; they keep their teaching value and, for some problems (little data, text, images, highly structured data), their practical value.

### 2.5.1 Support vector machines (SVM)

**The idea of the margin.** Among all the lines that separate two classes, which one should we choose? The one that leaves **the most room** on either side: the line that maximizes the **margin**, the distance between it and the closest customers. A line pressed against some customers is fragile; a line in the middle of an empty zone is less so. The customers who touch the margin are the **support vectors**: they are the **only** ones that determine the solution (moving a customer far from the margin changes nothing).

When the classes overlap (as they do in almost all real data), we allow violations of the margin, at a penalty. The problem, for a score $f(x)=w^\top x+b$, fits exactly into the framework of section 2.1:

$$\min_{w,b}\ \frac12\|w\|^2+C\sum_{i=1}^n\max\bigl(0,\,1-y_if(x_i)\bigr),$$

that is, the **hinge loss** (section 2.1.1) plus an $\ell_2$ penalty. The parameter $C$ sets the tradeoff: with a large $C$, violations are punished hard (narrow margin, risk of overfitting); with a small $C$, they are tolerated (wide margin, simpler model).

**The kernel trick.** A linear score does not always separate the classes. The trick is to **transform the features** to make the classes separable, then look for a linear boundary there. A tiny example, in dimension 1: seven customers located by a feature $x$, where class 1 is that of the customers close to zero.

| $x$ | −3 | −2 | −1 | 0 | 1 | 2 | 3 |
|---|---|---|---|---|---|---|---|
| class | 0 | 0 | 1 | 1 | 1 | 0 | 0 |

On the real line, no threshold separates the 1s from the 0s (the 1s are in the middle). But if we map each $x$ to the point $\varphi(x)=(x,\,x^2)$, the customers of class 1 have $x^2\le1$ and those of class 0 have $x^2\ge4$: the horizontal line $x^2=2.5$ separates them. A **linear boundary in the transformed space** corresponds to a **nonlinear** boundary in the original space.

The miracle is that we never need to compute $\varphi$: the algorithm uses the customers only through their **dot products** $\varphi(x)^\top\varphi(x')$, and a **kernel** $k(x,x')$ computes them directly. For example, the polynomial kernel of degree 2, $k(x,x')=(xx'+1)^2$, corresponds to $\varphi(x)=(x^2,\sqrt2\,x,\,1)$: for $x=2$ and $x'=3$, $k=(6+1)^2=49$ and $\varphi(x)^\top\varphi(x')=36+12+1=49$. The most widely used kernel, the **Gaussian** (RBF) kernel, $k(x,x')=\exp\bigl(-\gamma\|x-x'\|^2\bigr)$, corresponds to a space of *infinite* dimension; it measures the **resemblance** of two customers, close to 1 if they are neighbors and to 0 if they are far apart. The parameter $\gamma$ sets the reach: when it is large, each customer influences only their immediate neighborhood (a very tortuous boundary); when it is small, the boundary is smooth.


![Two SVMs on data shaped like two crescents. Left, a line and its margins (dashed): it separates badly. Right, with a Gaussian kernel, the boundary follows the shape of the data. The circled points are the support vectors.](figures/ch02-svm-kernels.png)

On these data in two intertwined crescents, the linear SVM classifies 76% of the test points correctly, the Gaussian kernel SVM 90%. The first rests on 61 support vectors, the second on 54 (out of 180 training points).

On churn, the SVM requires something that boosting ignores: **scaled** features (the Gaussian kernel rests on distances). It does not provide probabilities directly (only a score, which grows with the signed distance to the boundary and can be calibrated, section 5.2), and its training cost grows roughly like the **square** of the number of customers: beyond a few tens of thousands of rows, it becomes slow.

```python
from sklearn.svm import SVC

svm = make_pipeline(pre_lin, SVC(kernel="rbf", C=1.0, gamma="scale"))
svm.fit(Xtr, ytr)
print(round(roc_auc_score(yte, svm.decision_function(Xte)), 4))
```
<!--output-->
```text
0.8492
```


On our customers, the Gaussian kernel SVM reaches a test AUC of 0.849 and the linear SVM 0.862 (to be compared with 0.866 for logistic regression: same family of functions, different loss, similar results). Without scaling the features, the same Gaussian kernel SVM drops to 0.757: the features with large values, such as recency in days, crush all the rest in the calculation of distances.

### 2.5.2 k-nearest neighbors (k-NN)

The most intuitive model there is: to predict a new customer, we look in the training data for the **$k$ customers who resemble them the most** and take the vote of their classes. There is no "training": the model **is** the data. Everything rests on two choices: the **distance** (generally Euclidean, on standardized features) and $k$, which sets the bias-variance tradeoff of chapter 1: $k=1$ sticks to the data (maximum variance, a confetti-like boundary), a very large $k$ smooths everything out (high bias).

**The curse of dimensionality.** k-NN assumes that **being close** means something. But as the number of features $d$ grows, distances **concentrate**: all the points become roughly as far from one another. For points drawn uniformly in a cube, the ratio between the distance to the nearest neighbor and the distance to the farthest neighbor tends to 1 as $d$ grows: the notion of "nearest neighbor" loses its meaning.


![Ratio between the distance to the nearest neighbor and the distance to the farthest one for points drawn at random, as a function of the number of features: it tends to 1.](figures/ch02-curse-of-dimensionality.png)

The mean ratio is 0.02 in dimension 2, 0.28 in dimension 10 and 0.86 in dimension 500: in that last case, the "nearest" neighbor is almost as far away as the farthest one. For k-NN, adding **useless** features drowns the useful ones.

On churn (49 columns after encoding), cross-validation selects $k=150$ (AUC 0.849; with $k=1$, only 0.643: variance). On the test set, the AUC is 0.858, and 0.839 without scaling. k-NN does less well than the trees, forests and boosting here: too many uninformative features, and slow prediction (the customer must be compared with *all* the others).

### 2.5.3 Naive Bayes

The **naive Bayes** classifier applies Bayes' rule (Volume I, section 2.1) with a brutal assumption: **the features are independent of one another, once the class is known**. For a class $k$ (left, stayed) and features $x_1,\dots,x_p$:

$$P(k\mid x)\ \propto\ P(k)\prod_{j=1}^pP(x_j\mid k).$$

So we only need to estimate distributions of **one variable**, which is easy, even with little data. A numerical example: twelve customers, 4 of whom left. Among the 4 who left, 1 had opened the last email and 3 had opened a support ticket; among the 8 who stayed, 6 had opened the email and 2 a ticket. A new customer **did not open** the email and **did open** a ticket:

- "left" score: $\frac4{12}\times\frac34\times\frac34=0.1875$;
- "stayed" score: $\frac8{12}\times\frac28\times\frac28=0.0417$;
- probability of churn: $\dfrac{0.1875}{0.1875+0.0417}\approx\mathbf{0.818}$.


The independence assumption is almost always **false** (recency and the number of orders are linked) but, for **classifying**, it is often tolerable: the ranking stays reasonable even when the probabilities are wrong. On our data, a Gaussian naive Bayes (on the numeric features only) gets an AUC of 0.840. Its **probabilities**, however, are poor: by counting the same information several times, it becomes **wrongly sure of itself**. When it announces a churn risk above 90% (570 customers of the test set), it predicts 97% on average, while only 43% of these customers leave. By comparison, logistic regression announces more than 90% for 3 customers, with 91% predicted and 100% observed. The logistic loss of naive Bayes is 0.74 (against 0.28 for logistic regression). This is a perfect example of a model that **ranks well but is poorly calibrated** (section 5.2).

### 2.5.4 How do you choose among them?

```text
               model  test AUC
 logistic regression    0.8659
          linear SVM    0.8617
        Gaussian SVM    0.8492
                k-NN    0.8579
Gaussian naive Bayes    0.8395
   gradient boosting    0.9025
```

| Model | Implicit assumption | Strengths | Weaknesses |
|---|---|---|---|
| Kernel SVM | the resemblance (the kernel) is well chosen | little data, high dimension, good boundary | requires scaled features; slow beyond a few tens of thousands of rows; no direct probabilities |
| k-NN | neighbors resemble each other | no training, very simple, naturally nonlinear | curse of dimensionality; slow prediction; sensitive to scale |
| Naive Bayes | features independent of one another given the class | fast, little data, text | poorly calibrated probabilities; ignores interactions |

The table above it sums up the test AUCs: on these data, boosting stays ahead. But these three models have a virtue: they make us think in terms of **distance**, **margin** and **independence**, three ideas that come back everywhere in machine learning.

> ✅ **Key takeaways.**
> - The **SVM** looks for the **maximum margin** line; it minimizes the hinge loss plus an $\ell_2$ penalty. With a **kernel** (Gaussian, polynomial), it draws nonlinear boundaries without computing the transformed features. Scaling is mandatory.
> - **k-NN** predicts by the vote of the $k$ nearest neighbors: $k$ sets the bias-variance tradeoff; the **curse of dimensionality** makes it fragile when there are many features.
> - **Naive Bayes** assumes that the features are independent given the class: fast and robust for classifying, **poorly calibrated** for estimating probabilities.

> 📒 **Practice.** Workbook, chapter 2: application 2.9 (k-NN against boosting, and the curse of dimensionality), exercise 2.11 (naive Bayes by hand).


## 2.6 ➕ Going further: CatBoost, stacking and blending

> 🧭 **Optional section.** Two ideas for going beyond a single model: a boosting method designed for **categorical features** (CatBoost), and the **combination** of several different models (blending, stacking). In both cases, the main danger is the same, and it is discreet: **leakage** of the target into the features.

### 2.6.1 CatBoost and the trap of target encoding

How can we feed a feature with many levels (the city, the code of a product) to a model? Dummy encoding creates as many columns as there are levels. A tempting idea: replace the level with the **mean of the target** in that level (**target encoding**). City D becomes "0.11", because 11% of the customers of City D left.

The idea is excellent, **but it leaks** if it is computed naively. The mean of City D contains the customer's own answer: for a customer whose city has only a few customers, the encoded value *is* their own label, barely diluted. The model learns "a high value means left" on the training set, where it is true by construction, then fails on new data.

To see it, let us make a feature **with no information at all**: a zone identifier with 1,500 levels, drawn at random, independent of churn. Let us encode it naively with the mean of the target, and fit a logistic model on this single column.


With about 6 customers per zone, the model fitted on the naive encoding reaches an AUC of **0.801** on the training set, on a feature that contains *nothing*. On the test set, the AUC falls back to 0.505: chance. This is pure leakage: the customer's label has passed into the feature.

**CatBoost's solution: ordered encoding.** We put the customers in a **random order** and encode each customer with the mean of the target over **only the customers who come before them** in this order, with a small prior for smoothing:

$$\text{enc}_i=\frac{\sum_{j<i,\ x_j=x_i}y_j+a\,p}{\#\{j<i:\ x_j=x_i\}+a},$$

where $p$ is the overall mean of the target and $a$ the weight of the prior. So a customer's label **never** enters their own value. An example by hand: six customers from two cities, $a=1$ and $p=0.5$.

```text
city  y  ordered_encoding  naive_encoding
   A  1             0.500           0.667
   A  0             0.750           0.667
   A  1             0.500           0.667
   B  0             0.500           0.333
   B  0             0.250           0.333
   B  1             0.167           0.333
```

For city A, the first customer has no history: $\frac{0+0.5}{0+1}=0.5$; the second sees a single predecessor, who left ($y=1$): $\frac{1+0.5}{1+1}=0.75$; the third sees two predecessors, one who left and one who stayed: $\frac{1+0.5}{2+1}=0.5$. Naive encoding would have given $0.667$ to all the customers of city A, including those who contributed to this 0.667. On our noise feature, ordered encoding brings the training AUC down to 0.528: the model has almost nothing left to memorize, which is the right answer.

**CatBoost** (Prokhorenkova et al., 2018) turns this idea into a principle: ordered encoding of the categories, but also **ordered boosting** (a customer's pseudo-residuals are computed with a model that has not seen them), and **symmetric** trees (*oblivious trees*, the same question at every node of a level), faster and less prone to overfitting. In practice, we pass it the categorical columns as they are:

```python
from catboost import CatBoostClassifier

Xtr_cb, Xte_cb = Xtr.copy(), Xte.copy()
Xtr_cb[cat], Xte_cb[cat] = Xtr_cb[cat].fillna("missing"), Xte_cb[cat].fillna("missing")
catb = CatBoostClassifier(iterations=300, learning_rate=0.08, depth=6, cat_features=cat, random_seed=0, verbose=False, thread_count=1)
catb.fit(Xtr_cb, ytr)
print(round(roc_auc_score(yte, catb.predict_proba(Xte_cb)[:, 1]), 4))
```
<!--output-->
```text
0.9046
```


CatBoost gets a test AUC of 0.905, to be compared with 0.903 for the boosting of section 2.4: on these data, with few categories, the two are equivalent. CatBoost shines above all when categorical features are numerous or have a very large number of levels, and its default configuration has a reputation for robustness.

### 2.6.2 Combining models: blending

The models of section 2.4 do not all make mistakes on the same customers. **Combining** their predictions can therefore do better than the best of them. The simplest method is **blending**: an **average** of the predicted probabilities, possibly weighted.

Why does it work? By the same formula as in 2.3.2: the variance of the average of predictions, $\rho\sigma^2+\frac{1-\rho}B\sigma^2$, drops markedly only if the predictions are **weakly correlated**. Averaging three almost identical models is useless; averaging three models from **different families** (a linear model, a forest, a boosting model) brings something.

One essential rule: the predictions used to **choose** the weights must not be predictions **made on the training data** of the model, which are too good to be true. We use **out-of-fold** (OOF) predictions: for each customer, the prediction of a model trained without them, by cross-validation.


The correlations between the out-of-fold predictions are 0.88 (logistic regression and forest), 0.83 (logistic regression and boosting) and 0.92 (forest and boosting). The simple average of the three models gets a test AUC of **0.900**, against 0.903 for boosting alone: **the blend is a little less good than its best member**, because the linear model, clearly weaker, dilutes the others. The average of forest + boosting only gets 0.904, slightly above. Average models of **comparable quality**, or weight them (this is what stacking does). These correlations, all high, also explain why the gain is so modest: these models are largely wrong on the same customers.

### 2.6.3 Stacking: letting a model learn how to combine

**Stacking** takes the idea further: instead of fixing the weights of the blend, we **learn** them with a **meta-model** (often a logistic regression), whose input features are the predictions of the base models. We go from "equal average" to "give boosting three times as much weight as the forest, and a small weight to the linear model". The condition for validity is that of blending, and the trap is a sly one: **the meta-model must be trained on out-of-fold predictions.**

```python
# oof: one column per base model, OUT-OF-FOLD predictions (computed above with cross_val_predict)
meta = LogisticRegression().fit(logit_(np.clip(oof, 1e-4, 1 - 1e-4)), ytr)
print(meta.coef_.round(2))
```
<!--output-->
```text
[[0.09 0.47 0.57]]
```

(`oof` was computed above: for each customer, the prediction of each base model trained **without them**, by five-fold cross-validation. The test predictions are obtained by retraining each model on the whole training set.)


The coefficients learned on out-of-fold predictions are 0.09 (logistic regression), 0.47 (forest) and 0.57 (boosting); the test AUC of the stack is **0.904**. What happens if we make the mistake and train the meta-model on the predictions that each model makes **on its own training data**? The forest, which has seen these customers, is almost perfect there (AUC 0.986 on the training set); the meta-model concludes that the forest is an oracle and gives it an enormous weight (coefficients −1.67, 5.64, −0.12). Result on the test set: 0.883 instead of 0.904. The cost of a faulty meta-model is not always spectacular, but it generally goes in the wrong direction, and it **distorts the evaluation** if the meta-model too is evaluated on data already seen.

### 2.6.4 When is it worth it?

The gain of the stack over the best single model is 0.002 of AUC here, with a 95% interval of [−0.001, 0.005] (paired bootstrap on the test set). None of these combinations brings more than a marginal gain, and this is typical: on tabular data of this size, **well-tuned boosting captures most of what there is**. In prediction competitions, where people fight for the third decimal place, stacking is systematic. In a company, each additional model is a **cost**: more code, more dependencies, more breakdowns, more difficulty explaining. The honest question is not "can we gain 0.002?" but "does this gain justify the complexity, given the decision we make with the prediction?"

> ✅ **Key takeaways.**
> - Naive **target encoding** **leaks**: the customer's label enters their own feature (on pure noise, it "learns" the label). **CatBoost** avoids this with **ordered encoding** (only the customers who come before are used).
> - **Blending** averages models; it works only if their errors are **weakly correlated**.
> - **Stacking** learns the combination with a meta-model, which must be trained on **out-of-fold** predictions, never on predictions made on the training data.
> - The gains are often slim; compare them with their **complexity cost**.

> 📒 **Practice.** Workbook, chapter 2: application 2.10 (ordered encoding and stacking without leakage), exercise 2.12 (blending and correlated errors).


## Chapter 2 summary

You can now:

- **describe** a supervised model by its three ingredients (family of functions, loss, algorithm), understand why we replace the 0-1 cost with a convex surrogate (logistic, hinge), and **compute by hand** one step of gradient descent;
- explain why gradient descent and penalties require **scaled** features, and see the $\ell_2$ or $\ell_1$ penalty as a **constraint** (disk or diamond);
- **build a tree** by hand (Gini impurity or entropy, best threshold, gain), tune it (depth, leaf size, cost-complexity pruning) and say **what it can write** (thresholds, interactions) and **what makes it fragile** (instability);
- prove that the **variance of an average** of correlated predictions is $\rho\sigma^2+\frac{1-\rho}B\sigma^2$, deduce **bagging** and **random forests** from it, use the **out-of-bag** error, and **be wary of impurity importance**;
- see **gradient boosting** as a gradient descent in the space of functions (pseudo-residual $-\partial\ell/\partial F$), compute an **XGBoost** leaf value and split gain by hand, tune the learning rate and the number of trees with **early stopping**, and take advantage of the native missing values and categories of **LightGBM**;
- **compare** several families on the same data with a **paired difference** and its uncertainty, while keeping a simple baseline;
- (optionally) understand the **margin** and the **kernel** trick of SVMs, the **curse of dimensionality** of k-NN, the independence of **naive Bayes**, CatBoost's **ordered encoding** and **stacking without leakage**.

On churn, the ranking we obtained is the following, in AUC on the test set:

| Model | AUC |
|---|---|
| Logistic regression (baseline) | 0.866 |
| Tuned decision tree | 0.885 |
| Random forest | 0.896 |
| Gradient boosting | 0.903 |

Three lessons go beyond this chapter. **A richer model is not always better**: the advantage of trees here comes from the thresholds and interactions of the problem, and would not have appeared on smooth data. **Evaluation matters more than the algorithm**: untouched test set, cross-validation inside the training set, paired comparisons, a baseline. Finally, **every time we reuse labels** (target encoding, stacking), data leakage lies in wait.

> 📒 **Practice.** Workbook, chapter 2: applications 2.1 to 2.10 and exercises 2.1 to 2.12.

Chapter 3 leaves the world of labels: what can we learn from customers when we do not know what we are looking for? Chapter 4 will return to the preparation of features (encoding, scaling, imbalance), and chapter 5 to the detailed evaluation of models (calibration, interpretability), which we have only touched on here.


---

# Chapter 3: Unsupervised Learning and Dimensionality Reduction

> "A clustering algorithm always returns clusters. The real question is not *how many*, it is *do they exist*?"

So far in this volume, every observation carried a **label**: the customer left or stayed, the order is fraudulent or not. We could therefore **check** a model by comparing its answers with the right answer. This chapter gives up that comfort. All we have are **features** describing the customers, and we ask the machine to **discover structure**: groups that look alike, directions that summarize the data, shorter representations.

The difficulty changes in nature. When there is no right answer to check against, how do we know that a result is **good**? This question runs through the whole chapter, and the answer comes down to one idea: we do not check an unsupervised result against the truth, we **put it through several tests** (internal consistency, comparison with structureless randomness, stability when the data are perturbed, usefulness for a decision) and see whether they agree.

> 🧭 **What Volume II already covered.** Principal component analysis (Volume II, section 3.1), factor analysis (section 3.2), k-means and hierarchical clustering (section 3.3) are presented there with their foundations: distance, Lloyd's algorithm, choosing the number of clusters with the elbow and the silhouette, and the warning "a method always returns clusters". We **will not redo them**: we go further, towards the rigorous **validation** of clusters, towards reduction methods that are not linear, and towards clustering methods that do not look for balls.

## The path through this chapter

- **3.1 Clustering and validation**: internal criteria (inertia, silhouette, Calinski–Harabasz, Davies–Bouldin, gap statistic), stability by resampling, external validation against a hidden truth, the role of scaling and of the choice of features, reading the clusters to make a decision.
- **3.2 Dimensionality reduction**: why reduce (the curse of dimensionality), a reminder of PCA and reconstruction, kernel PCA, truncated SVD, non-negative factorization, random projections and the Johnson–Lindenstrauss lemma, how many dimensions to keep.
- ➕ **3.3 DBSCAN, hierarchical clustering, Gaussian mixtures**: clusters that are not balls, "soft" clusters, the EM algorithm.
- ➕ **3.4 t-SNE and UMAP**: drawing high-dimensional data, and what these drawings have no right to say.

> 📒 **Practice.** The workbook chapter offers eight guided applications (end-to-end segmentation, the gap statistic, reducing handwritten digits, EM written by hand, t-SNE and UMAP…) and twelve exercises with solutions.

## The data of this chapter

Two datasets, of opposite kinds, run through the chapter.

- **The shop's customers** (`data/customers_ml.csv`, 12,000 customers, **simulated**). We keep seven behavioral features: `age`, `orders_12m`, `spend_12m` (as a logarithm, because it is very skewed), `recency_days`, `promo_share`, `email_open_rate` and `promos_received_12m`. The file also contains a variable `true_segment`: the **latent class** used to generate the behaviors (four types: occasional customers, loyal customers, bargain hunters, big spenders). We keep it **aside**, the way an examiner keeps the answer key: it will be used to judge the methods in 3.1.5, but no method sees it. In real life, this truth does not exist; here, it lets us measure what our criteria are worth.
- **The handwritten digits** (`load_digits` from scikit-learn, **real**, built into the library: 1,797 images of 8 × 8 pixels, hence 64 features, showing the digits 0 to 9 written by hand). It is a classic dataset for reduction methods, because we can **see** the observations and know which digit they represent.


## 3.1 Clustering and validation

> 💡 **Intuition.** A cartographer draws borders between regions, with no signpost to show where they run. The borders may be **useful** or **arbitrary**, and nothing in the drawing itself says which of the two they are. Clustering is this cartographer's work applied to customers: we want groups, and we have to learn to tell a cluster that **exists** from a cluster that the algorithm **manufactured**.

This section answers four questions, in this order: *how do we measure the quality of a partition when there is no right answer* (3.1.2), *does this partition do better than chance* (3.1.3), *does it hold if we change the sample* (3.1.4), and *what is it worth against a known truth, when we have one* (3.1.5). The last two subsections deal with what decides the result before the algorithm even starts (scaling and the choice of features, 3.1.6) and with how to use the clusters in a decision (3.1.7).

### 3.1.1 The problem: customers, no labels

The owner of the shop would like to **segment** her customers so as to adapt her mailings: not to offer the same thing to someone who orders every month and to someone who has not come back for a year. She has no "type of customer" label; all she has, for each customer, are the seven behavioral features presented in the introduction, standardized.

Volume II (section 3.3) presented the standard tool, **k-means**: we fix a number of clusters $k$ and look for the partition that minimizes the variance inside the clusters (the **inertia**). This tool immediately raises the question of this chapter: *which $k$*? And, more fundamentally: *are the clusters we found real?* Inertia cannot answer, since it **always decreases** when $k$ increases (in the extreme case, each customer forms their own cluster, and the inertia is zero). We need criteria that penalize complexity.

> 📐 **Three families of evidence.** To judge an unsupervised partition, we have three families of tests, which complement one another:
> 1. **internal** criteria: is the partition both *compact* (the points of a cluster are close together) and *separated* (the clusters are far apart)? They use nothing but the data;
> 2. **stability**: if we perturb the data a little (remove 20% of them, resample them), do we find the same clusters? A partition that changes with every draw describes the randomness of the sample, not the customers;
> 3. **external** criteria: does the partition recover a structure known from elsewhere? They require a truth, so they are only useful in the laboratory or, in real life, with a partial label or a **measured usefulness** (do the clusters predict which customers leave?).

### 3.1.2 Internal criteria: compactness and separation

Let $C_1,\dots,C_k$ be the clusters, $\boldsymbol\mu_j$ their centers, $\bar{\mathbf x}$ the overall center, $n$ the number of points. Two quantities describe any partition:

$$W=\sum_{j=1}^k\sum_{i\in C_j}\|\mathbf x_i-\boldsymbol\mu_j\|^2\ \text{(within clusters)},\qquad B=\sum_{j=1}^k n_j\,\|\boldsymbol\mu_j-\bar{\mathbf x}\|^2\ \text{(between clusters)}.$$

$W$ measures **compactness**; $B$ measures the **separation** of the centers. We always have $W+B=T$, the total dispersion, which does not depend on the partition. Three criteria follow from this.

**The silhouette score** (Rousseeuw, 1987) is computed point by point. For a point $i$ of cluster $C$:

- $a(i)$ is the **average distance** from $i$ to the other points of its cluster;
- $b(i)$ is the average distance from $i$ to the points of the **nearest cluster** (other than its own);
- $s(i)=\dfrac{b(i)-a(i)}{\max\{a(i),b(i)\}}$.

A silhouette close to $1$ means "well placed" ($a\ll b$); close to $0$, "on the border"; negative, "probably in the wrong cluster". We summarize the partition by the **average silhouette**.

**An example entirely by hand.** Let us take again the six average order values (in tens of dollars) of Volume II: $1,2,4,9,11,12$, split into $\{1,2,4\}$ and $\{9,11,12\}$.

- Point $4$: distances to the other points of its cluster, $3$ and $2$, so $a=2.5$. Distances to the points of the other cluster, $5$, $7$ and $8$, so $b=20/3\approx6.67$. Silhouette: $1-2.5/6.67=0.625$.
- Point $1$: $a=(1+3)/2=2$, $b=(8+10+11)/3\approx9.67$, $s\approx0.793$. Point $2$: $a=1.5$, $b=26/3\approx8.67$, $s\approx0.827$.
- By symmetry, points $12$, $11$ and $9$ have the same silhouettes as $1$, $2$ and $4$. The average silhouette is $(0.793+0.827+0.625)/3\approx0.748$.

**The Calinski–Harabasz index** compares separation with compactness, taking the number of parameters into account:

$$\mathrm{CH}(k)=\frac{B/(k-1)}{W/(n-k)}.$$

The **larger** it is, the better the partition. On the example: the means are $7/3$ and $32/3$, the overall mean is $6.5$, so $W=4.67+4.67=9.33$ and $B=3\,(7/3-6.5)^2+3\,(32/3-6.5)^2\approx104.2$, hence $\mathrm{CH}=\dfrac{104.2/1}{9.33/4}\approx44.6$.

**The Davies–Bouldin index** measures, for each cluster, its worst "neighbor": with $s_j$ the average distance from the points of cluster $j$ to its center,

$$\mathrm{DB}=\frac1k\sum_{j=1}^k\max_{l\ne j}\frac{s_j+s_l}{d(\boldsymbol\mu_j,\boldsymbol\mu_l)}.$$

The **smaller**, the better. On the example, $s_1=s_2\approx1.11$ and the distance between the centers is $8.33$: $\mathrm{DB}=2.22/8.33\approx0.267$.


These formulas are those of `scikit-learn` (the three results obtained by hand match the library). Let us see what they say about the 12,000 customers, for $k$ from 2 to 8. Note that we use the library's version, which estimates the silhouette on a sample of 4,000 customers (the exact calculation costs $n^2$ distances).


```text
 k  inertia  silhouette   CH    DB
 2    62835       0.304 4041 1.193
 3    45645       0.331 5040 1.118
 4    36775       0.284 5135 1.271
 5    32812       0.261 4678 1.311
 6    30347       0.244 4241 1.321
 7    28830       0.231 3825 1.428
 8    27500       0.226 3520 1.334
```

![Four internal criteria as a function of the number of clusters $k$ for the 12,000 customers. Inertia always decreases; the other three criteria do not point to the same $k$.](figures/ch03-criteria.png)

**The criteria do not agree, and that is normal.** Inertia, as we said, decreases everywhere, with no clear elbow. The silhouette and the Davies–Bouldin index prefer $k=3$ (silhouette $0.331$, DB $1.118$), while the Calinski–Harabasz index is highest at $k=4$ ($5{,}135$, against $5{,}040$ at $k=3$). Each criterion encodes a different idea of what "good" separation means; none of them holds the truth. The sensible practice is to keep **a range** of plausible values ($k=3$ to $5$ here) and to decide between them with the tests that follow.

> ⚠️ **Pitfall: taking the maximum of a criterion for an answer.** A criterion that peaks at $k=3$ only says that, *under this definition of separation*, three clusters do better than two or four. It does not say that three clusters exist. The data may form a continuum that any partition slices arbitrarily: the silhouette will still have a maximum. That is the subject of the next subsection.

### 3.1.3 Are there any clusters at all? The structureless reference

Is a silhouette of $0.33$ "good"? It depends on what we would get **without any cluster structure**. The idea is to manufacture data of the same kind but **without clusters**, to run them through the same algorithm, and to compare. Two recipes are classic:

- **the permutation reference**: we shuffle each column independently. Each feature keeps its distribution (skewness, extreme values), but the links between features disappear;
- **the uniform reference**: we draw points uniformly in the box that encloses the data.


```text
 k  real data  permuted columns  uniform box
 2      0.304             0.180        0.225
 3      0.331             0.190        0.182
 4      0.284             0.193        0.158
 5      0.261             0.191        0.147
```

On data **with no cluster structure at all**, k-means still returns clusters, with a silhouette that is not zero: around $0.18$ to $0.19$ for the permuted columns. The real customers do better (from $0.26$ to $0.33$ depending on $k$), which is a first sign of structure. But the margin is not overwhelming: an "honest" silhouette is read **relative to its reference**, never in absolute terms.

**The gap statistic** (Tibshirani, Walther and Hastie, 2001) makes this idea systematic. For each $k$, we compare the logarithm of the observed within-cluster dispersion with its expected value under the reference:

$$\mathrm{Gap}(k)=\mathbb E^{*}\!\left[\log W_k\right]-\log W_k,$$

where the expected value $\mathbb E^*$ is estimated from a small number $B$ of reference datasets. We keep the smallest $k$ such that $\mathrm{Gap}(k)\ge\mathrm{Gap}(k+1)-s_{k+1}$, where $s_{k+1}$ is the standard deviation of the $\log W_{k+1}^*$ corrected by $\sqrt{1+1/B}$. The idea: we stop when one more cluster no longer brings, beyond the noise, more than chance would.


```text
 k  gap (permutation)  gap (uniform)
 1              0.000          0.775
 2              0.176          0.818
 3              0.359          0.991
 4              0.488          1.119
 5              0.500          1.171
 6              0.494          1.197
 7              0.459          1.198
 8              0.454          1.212
choice (Tibshirani's rule): permutation = 5 | uniform = 6
```

![Left: average silhouette of the real data compared with that of two structureless references. Right: gap statistic for each choice of reference; with the uniform box, it shows no maximum.](figures/ch03-reference-gap.png)

With the permutation reference, the gap peaks at $k=5$ ($0.500$, just ahead of $0.494$ for $k=6$ and $0.488$ for $k=4$) and Tibshirani's rule selects $k=5$: the gain is clear up to $k=4$ or $5$, then flattens out. With the **uniform** reference, the gap is already $0.775$ for a single cluster and **keeps growing** up to $k=8$ ($1.212$): there is no maximum, and the rule stops at $k=6$ only because the curve flattens in places, which has nothing to do with any structure. Almost any partition "beats" a uniform cloud, because our features are **skewed and correlated**, which the uniform cloud does not reproduce. The choice of reference is therefore an **assumption**: a reference that is too naive makes any partition look impressive.

### 3.1.4 Stability: the same clusters if we change the sample?

A solid partition must survive a reasonable perturbation of the data. The protocol is simple and applies to any method:

1. we fit the reference model on **all** the customers;
2. we draw $B$ subsamples of 80% of the customers (without replacement);
3. on each one, we fit the algorithm again and compare, on the customers of the subsample, the resulting partition with that of the reference model, using the **adjusted Rand index** (ARI, defined in 3.1.5);
4. we take the average: a mean ARI close to $1$ means that the partition is **reproducible**.


```text
 k  mean ARI  std deviation
 2     0.729          0.318
 3     0.996          0.004
 4     0.986          0.007
 5     0.981          0.016
 6     0.964          0.029
 7     0.782          0.120
```

![Stability of k-means: mean ARI between the reference partition and those of 80% subsamples, with its standard deviation, for $k$ from 2 to 7.](figures/ch03-stability.png)

The result is instructive. **From $k=3$ to $k=6$, the partitions are remarkably stable** (mean ARI of $0.996$, $0.986$, $0.981$, then $0.964$); stability collapses at $k=7$ ($0.782$, with a standard deviation of $0.120$), a sign that k-means is "choosing" between several equivalent partitions. The case $k=2$ is the most curious: a mean ARI of $0.729$ with a very large standard deviation ($0.318$). Depending on the subsample, the algorithm lands on **two different partitions into two clusters**, and neither prevails. Stability therefore agrees with the internal criteria on one point: it rules out $k=2$ (and $k\ge7$), but it **is not enough to choose** between $3$, $4$, $5$ and $6$.

> 💡 **Stable does not mean true.** A partition can be perfectly reproducible and still arbitrary (cutting a uniform cloud into two halves, always in the same place). Stability is a **necessary** condition for validity, not a sufficient one: it is combined with the comparison to a reference (3.1.3) and with usefulness (3.1.7).

### 3.1.5 External validation: comparing the clusters with a known truth

Here, simulation offers us a luxury: we know the latent class that generated each customer (`true_segment`). We can therefore measure how well each partition recovers it. Three measures, all computed from the **cross table** of the clusters found and the true groups ($n_{ij}$ is the number of customers in found cluster $i$ and true group $j$, $a_i$ and $b_j$ are the row and column totals):

- **purity**: the share of customers who belong to the majority class of their cluster; easy to read, but it **increases mechanically with $k$** (at $k=n$, it equals $1$);
- **normalized mutual information** (NMI): $I(U;V)$ divided by the mean of the entropies of the two partitions; it is $0$ for two independent partitions and $1$ for two identical ones;
- the **adjusted Rand index** (ARI): it counts the **pairs of customers** treated in the same way by the two partitions (together or apart), corrected for the value expected **by chance**:

$$\mathrm{ARI}=\frac{\sum_{ij}\binom{n_{ij}}2-\Big[\sum_i\binom{a_i}2\sum_j\binom{b_j}2\Big]\Big/\binom n2}{\tfrac12\Big[\sum_i\binom{a_i}2+\sum_j\binom{b_j}2\Big]-\Big[\sum_i\binom{a_i}2\sum_j\binom{b_j}2\Big]\Big/\binom n2}.$$

The ARI is $1$ for perfect agreement, **about $0$ for a random partition** (whatever $k$), and it can be negative.

**An example by hand.** Ten customers, two true groups of five; the algorithm puts four of the first group and one of the second in its cluster 1, and the reverse in its cluster 2: $n_{11}=4$, $n_{12}=1$, $n_{21}=1$, $n_{22}=4$. Then $\sum_{ij}\binom{n_{ij}}2=6+0+0+6=12$, $\sum_i\binom{a_i}2=\sum_j\binom{b_j}2=10+10=20$, $\binom{10}2=45$. The value expected by chance is $20\times20/45\approx8.89$, the maximum is $20$, hence $\mathrm{ARI}=\dfrac{12-8.89}{20-8.89}\approx0.28$: an agreement that looks good (8 customers out of 10 correctly placed) but that the correction brings down to a modest value, because with two balanced groups chance alone would already place half of the customers correctly.


Let us apply these measures to the partitions of 3.1.2.

```text
 k   ARI   NMI
 2 0.022 0.121
 3 0.288 0.462
 4 0.487 0.535
 5 0.417 0.496
 6 0.397 0.473
 7 0.355 0.458
 8 0.352 0.470
purity at k = 4: 0.799
```

The ARI is highest at $k=4$, the number of true segments ($0.487$); it falls to $0.288$ for $k=3$ and to $0.022$ for $k=2$, a partition that recovers almost nothing of the true one. Notice how much more this external measure favors $k=4$ than the silhouette did, which preferred $3$: **the silhouette rewards geometric separation, not faithfulness to a structure that matters for decisions**. But even at the best $k$, the agreement is only moderate (ARI $0.487$, purity $0.799$). Let us see why.


```text
           true 0  true 1  true 2  true 3
cluster 0       5      22    2197       2
cluster 1      84    2879      23     567
cluster 2    1405      66     107     161
cluster 3    3112     590      20     760
```

The cross table shows three things. The "bargain hunters" (true segment 2) are recovered almost intact: $2{,}197$ out of $2{,}347$ in cluster 0. The "loyal customers" (true 1) are well grouped ($2{,}879$ out of $3{,}557$ in cluster 1), but $590$ of them end up in cluster 3. Above all, the "occasional customers" (true 0) and the "big spenders" (true 3) are not separated: cluster 3 alone mixes $3{,}112$ occasional customers, $760$ big spenders and $590$ loyal customers, because, as measured by these seven features, these customers look the same: a "big spender" who seldom orders resembles an occasional customer. No algorithm and no $k$ will solve this; the problem lies in the **features**, not in the method.

> ⚠️ **Pitfall: believing that an ARI of $0.5$ is a failure of the algorithm.** A moderate ARI measures the gap between *two* partitions: the true one, and the one that can be deduced from the available features. When the classes overlap in feature space, even a perfect algorithm cannot separate them. In a real situation, this is precisely the gap to expect: the clusters you find describe what the **data allow you to distinguish**, not what the world contains.

### 3.1.6 Features and scaling decide the clusters

Before we even choose $k$, two decisions weigh more than the algorithm.

**Scaling.** k-means relies on Euclidean distance: a feature in thousands of dollars crushes a feature between 0 and 1. Let us compare three ways of preparing the same customers.


```text
                         preparation  ARI with the truth
standardized features (log of spend)               0.487
      log of spend, not standardized               0.081
         raw spend, not standardized               0.110
standardized + 5 pure noise features               0.485
```

Without standardization, the ARI collapses (from $0.487$ to $0.081$ with the logarithm of spend, $0.110$ with raw spend): the feature `recency_days`, whose scale runs from 0 to 365, imposes its geometry on all the others (with raw spend, it shares this role with `spend_12m`, which goes above \$3,000). Standardizing is not a technical detail, it is a **modeling decision**: we are stating that all the features count equally.

**The choice of features.** Adding five features of pure noise does almost no damage here (ARI of $0.485$): with seven informative features, the signal remains dominant. This is not a general rule. When the number of useless features grows, the distances become **blurred** (we will see why in 3.2.1) and the clusters dissolve. The practical advice is to choose the features **for a business reason** (what distinguishes the behaviors we want to treat differently), rather than to pour in "everything we have".

### 3.1.7 Reading the clusters: from the partition to the decision

A partition is only worth what we can **do with it**. The final step is therefore to **profile** the clusters (feature means, size) and, above all, to compare them on a measure of **usefulness** that the algorithm has not seen. Here, churn at 90 days (`churn_90d`) plays this role: it was used neither to build nor to choose the clusters.


```text
         share    age  orders   spend  recency  promo_share  open_rate  churn  spend_6m
cluster                                                                                
0         0.19  29.59    4.28  124.03    62.15         0.75       0.57   0.20     52.37
1         0.30  43.58    7.30  372.64    39.02         0.19       0.56   0.01    168.24
2         0.14  35.34    0.11    3.49   363.85         0.19       0.29   0.41     22.16
3         0.37  36.29    2.28  121.05    91.66         0.16       0.28   0.11     57.80
overall churn: 0.14
```

![Profile of the four k-means clusters: gap between each mean and the overall mean, in standard deviations.](figures/ch03-profiles.png)

The clusters are easy to read. **Cluster 1** (about 30% of the customers) gathers the **loyal customers**: 7.3 orders a year, an annual spend of \$373, a recency of 39 days, and a 90-day churn of only 1%. **Cluster 2** (about 14%) gathers the **dormant customers**: barely 0.11 orders a year, 364 days since the last one, and a churn of 41%, three times the average of 14%. **Cluster 0** (about 19%) is that of the **bargain hunters**: 75% of purchases on promotion, nine promotions received, and a churn of 20%. **Cluster 3** (about 37%) brings together the **regular occasional customers**, with average behavior and 11% churn.

This is what "a useful partition" means: churn, which the algorithm never saw, **varies from 1% to 41% depending on the cluster**. It is a third kind of validation, **by usefulness**, which counts more than any silhouette: if the owner sends a win-back offer to cluster 2 only, she targets the customers whose risk of leaving is 41%. (To *predict* churn customer by customer, we would rather use a supervised model, chapter 2; clustering serves here to **understand and to target**, not to predict.)

> ✅ **Key takeaways (validating a clustering)**
> - An algorithm always returns clusters: we do not judge a partition in absolute terms, but **relative to a structureless reference** (silhouettes compared, gap statistic with a carefully chosen reference).
> - The **internal criteria** (silhouette, Calinski–Harabasz, Davies–Bouldin) do not always point to the same $k$: we keep a range, not a single number.
> - **Stability** by subsampling rules out the partitions that describe the randomness of the sample; it is necessary, not sufficient.
> - With a known truth (laboratory), the **ARI** corrects for agreement due to chance; without a truth, **usefulness** decides (do the clusters explain a behavior that was not used to build them?).
> - **Scaling** and the **choice of features** weigh more than the algorithm.

> 📒 **Practice.** Workbook, chapter 3: applications 3.1 to 3.3, exercises 3.1 to 3.5.


## 3.2 Dimensionality reduction

> 💡 **Intuition.** A photograph of $64$ pixels does not need $64$ independent numbers to be recognized: neighboring pixels look alike, strokes repeat. Dimensionality reduction looks for **the short description** hidden behind long data: fewer features, almost the same information. It helps to **understand** (can we draw the data?), to **compress**, to **remove noise** and to **speed up** the models that follow.

Volume II presented the most famous of these methods, PCA (section 3.1). This section starts by explaining *why* reducing is often essential (the "curse of dimensionality"), recalls PCA in one page to measure what it keeps, then presents the methods that take over from PCA when its assumptions fail: data that are not linear, positive data to be interpreted in "parts", data so numerous that we can no longer center them, or so wide that we prefer a random projection.

### 3.2.1 Why reduce: the curse of dimensionality

When we add features, we expect to describe the customers *better*. Geometry says the opposite as soon as we reason with **distances**, the basis of many methods (k-nearest neighbors, k-means, kernels). Let us draw points uniformly in a cube of dimension $d$, and look at the distances between pairs of points.

For two points $\mathbf x$ and $\mathbf y$ whose coordinates are independent and identically distributed, the squared distance $\|\mathbf x-\mathbf y\|^2=\sum_{j=1}^d(x_j-y_j)^2$ is a sum of $d$ independent terms: its expected value grows like $d$ and its standard deviation like $\sqrt d$. The **relative spread** of the distances therefore decreases like $1/\sqrt d$: when $d$ grows, **all the distances become almost equal**, and the notion of "nearest neighbor" loses its meaning.


```text
 dimension  max/min ratio  std deviation / mean
         2        1429.48                 0.475
         5          32.82                 0.283
        10           7.32                 0.193
        50           2.11                 0.086
       200           1.42                 0.042
      1000           1.18                 0.018
```

![Distances between 500 points drawn uniformly in a cube of dimension $d$: the ratio of the largest to the smallest distance and the relative spread of the distances both decrease with $d$.](figures/ch03-curse.png)

In dimension 2, the largest distance is about $1{,}400$ times the smallest; in dimension 50, this ratio falls to $2.1$; in dimension 1,000, to $1.18$: every point is roughly at the same distance from every other. A k-means or a nearest-neighbor method that relies on these distances can no longer tell near from far.

> ⚠️ **An important nuance.** The curse is at its worst when the features are **independent** and **all relevant**. Real data almost always have a much poorer structure than their number of columns: the handwritten digits have 64 pixels but occupy a tiny portion of the space of possible images. This is what makes dimensionality reduction **possible**: we do not compress the whole space, only the small region where the data live.

### 3.2.2 PCA in one page, and what it keeps

Let us recall the essentials (Volume II, sections 3.1.3 and 3.1.4). For centered data $\mathbf X$ with $n$ rows and $p$ columns, PCA looks for the orthogonal directions of maximum variance; they are the eigenvectors of the covariance matrix, and the variance carried by the $j$-th direction is the eigenvalue $\lambda_j$. Keeping the first $m$ components amounts to projecting each observation onto the subspace of dimension $m$ that is closest to the data.

What we **lose** has an exact expression. By the **Eckart–Young** theorem, the best rank-$m$ approximation of $\mathbf X$ (in the sense of the sum of squared errors) is given by the truncated SVD, and the squared reconstruction error equals the sum of the **discarded** eigenvalues:

$$\sum_{i}\|\mathbf x_i-\hat{\mathbf x}_i\|^2=(n-1)\sum_{j>m}\lambda_j,\qquad\text{or, as a proportion: }\ 1-\frac{\lambda_1+\dots+\lambda_m}{\lambda_1+\dots+\lambda_p}.$$

The *relative* reconstruction error is therefore exactly **one minus the share of variance explained**: this is what makes the dashboard of PCA (the cumulative plot of the eigenvalues) so useful. Let us apply it to the 1,797 handwritten digits ($p=64$).


```text
 components  variance kept  relative error  5-NN accuracy
          2          0.285           0.715          0.603
          5          0.545           0.455          0.888
         10          0.738           0.262          0.937
         20          0.894           0.106          0.959
         30          0.959           0.041          0.962
         40          0.988           0.012          0.961
5-NN accuracy on the 64 raw pixels: 0.963
```

![Left: cumulative variance of the principal components of the handwritten digits and number of components needed for 80, 90, 95 and 99%. Right: accuracy of a 5-nearest-neighbors classifier for each number of components kept, compared with the 64 raw pixels.](figures/ch03-digits-pca.png)

![Four rows: six original digits, then their reconstruction with 2, 10 and 30 principal components.](figures/ch03-digits-reconstruction.png)

Three readings. **(i)** It takes $13$ components to keep $80\%$ of the variance, $21$ for $90\%$, $29$ for $95\%$ and $41$ for $99\%$: a threefold compression with no visible loss. **(ii)** The relative reconstruction error does match "one minus the variance kept" (with $10$ components: $0.738$ of variance kept and $0.262$ of error, as Eckart–Young says). **(iii)** Above all, **the information needed to recognize a digit survives the compression**: with $20$ components, the accuracy of a 5-nearest-neighbors classifier is $0.959$ against $0.963$ on the $64$ raw pixels, whereas with $2$ components it falls to $0.603$. The reconstruction figure shows it: with $2$ components we can barely guess the shape, with $10$ we can read the digit, with $30$ we no longer see the difference.

### 3.2.3 When the structure is not linear: kernel PCA

PCA only finds **linear** directions. On two concentric circles, no straight line separates the inner circle from the outer one: the first principal component, which is a direction, mixes them.

**Kernel PCA** (Schölkopf et al., 1998) gets around this limit with a remarkable idea: instead of projecting the data themselves, we first send them into a space of very high dimension where they become separable, then run a PCA there, **without ever computing** this space **explicitly**. All we need are the **dot products** between points in this space, and these are supplied by a function called a **kernel**, for example the Gaussian kernel:

$$k(\mathbf x,\mathbf y)=\exp\!\big(-\gamma\,\|\mathbf x-\mathbf y\|^2\big).$$

The method has four steps: (1) compute the Gram matrix $K_{ij}=k(\mathbf x_i,\mathbf x_j)$; (2) **center** it in the transformed space, $\tilde K=K-\mathbf 1K-K\mathbf 1+\mathbf 1K\mathbf 1$ where $\mathbf 1$ is the $n\times n$ matrix whose entries all equal $1/n$; (3) compute its eigenvalues $\lambda_j$ and eigenvectors $\mathbf v_j$; (4) the coordinates of point $i$ on the $j$-th component are $\sqrt{\lambda_j}\,v_{j,i}$.


```text
accuracy of a threshold on the 1st component: {'PCA': 0.498, 'kernel PCA': 1.0}
```

![Two concentric circles: the data, their projection by linear PCA, then by Gaussian kernel PCA, which separates the two circles along the first component.](figures/ch03-kpca.png)

A simple threshold on the first component separates the circles with an accuracy of $0.498$ with PCA (pure chance) and $1.0$ with kernel PCA. Two words of caution: the kernel parameter $\gamma$ **decides** what the method sees (too large, each point is isolated; too small, the kernel becomes almost linear) and it is tuned by validation, like any hyperparameter (section 1.5); and, unlike with PCA, **reconstruction** is not direct (going back from a position in the transformed space to a point of the original space is an approximate "pre-image" problem).

### 3.2.4 Truncated SVD: when we cannot center

PCA requires **centering** the data, which destroys **sparsity**: a matrix of $100{,}000$ documents and $50{,}000$ words, almost entirely made of zeros, becomes dense once centered, and therefore impossible to store. **Truncated SVD** (`TruncatedSVD`) applies the same singular value decomposition **without centering**; it preserves sparsity and stays computable. When the columns are already centered, it coincides with PCA. Applied to tables of word counts, it is called **latent semantic analysis** (LSA).


```text
variance explained by 10 components: truncated SVD 0.732 | PCA 0.738
```

On the digits, whose pixels are not centered, the two methods give almost the same share of variance explained by $10$ components ($0.732$ against $0.738$): the tiny difference comes from the lack of centering.

### 3.2.5 Non-negative factorization: describing by parts

Principal components have positive and negative coefficients: an image is described as a mixture in which some directions *subtract* information, which makes the components hard to read ("half of one digit, minus another"). When the data are **positive** (pixels, counts, amounts), we can demand a **purely additive** description.

**Non-negative matrix factorization** (NMF, Lee and Seung, 1999) approximates the data matrix $V\ (n\times p)$ by a product of two matrices whose entries are positive or zero:

$$V\approx WH,\qquad W\ge0\ (n\times m),\quad H\ge0\ (m\times p),$$

by minimizing $\|V-WH\|_F^2$. Each row of $H$ is a "part" (a basic pattern); each observation is a **sum** of parts weighted by its row of $W$. Lee and Seung's multiplicative updates, $H\leftarrow H\circ\dfrac{W^\top V}{W^\top WH}$ and $W\leftarrow W\circ\dfrac{VH^\top}{WHH^\top}$ (products and quotients taken *entry by entry*), preserve positivity and never increase the error.


```text
NMF, 10 components: 5-NN accuracy 0.84 | PCA, 10 components: 0.937
```

![The ten "parts" learned by non-negative factorization on the handwritten digits: each one is a pattern of strokes to be added up.](figures/ch03-nmf.png)

The ten parts are **patterns of strokes** that can be added together to compose a digit: this is the readability we are after. It comes at a price: with $10$ components, a 5-nearest-neighbors classifier reaches $0.840$ on the NMF against $0.937$ on the PCA. NMF is therefore **not** a better compression; it is a **more readable representation**. It is useful when we want to interpret (topics of a corpus, purchase profiles, spectra).

### 3.2.6 Random projections and the Johnson–Lindenstrauss lemma

One last idea, a surprising one: to reduce the dimension, **we can project at random**. Let us choose a matrix $R$ with $k$ rows and $p$ columns whose entries are independent draws from a $\mathcal N(0,1/k)$ distribution, and replace each observation $\mathbf x$ with $R\mathbf x$. It sounds absurd (no information about the data went into building $R$), and yet:

> 📐 **Johnson–Lindenstrauss lemma (1984).** For every $0<\varepsilon<1$ and every set of $n$ points of $\mathbb R^p$, there exists a linear map to $\mathbb R^k$ with
> $$k\ \ge\ \frac{4\ln n}{\varepsilon^2/2-\varepsilon^3/3}$$
> that preserves all the squared distances up to a factor: $(1-\varepsilon)\|\mathbf x-\mathbf y\|^2\le\|f(\mathbf x)-f(\mathbf y)\|^2\le(1+\varepsilon)\|\mathbf x-\mathbf y\|^2$ for all pairs. Moreover, a random Gaussian projection works with high probability.

*Idea of the proof.* For a fixed vector $\mathbf u$ and a Gaussian $R$, $\|R\mathbf u\|^2/\|\mathbf u\|^2$ follows the $\chi^2_k/k$ distribution, with expected value $1$ and variance $2/k$: it **concentrates** around $1$ as $k$ grows, with an exponential tail. We then apply a **union bound** to the $n(n-1)/2$ differences $\mathbf x_i-\mathbf x_j$: if the probability of error of each one is of the order of $n^{-2}$, the probability that even one of them fails stays low, which requires $k$ of the order of $\ln n/\varepsilon^2$.

Two disconcerting remarks. The result is **independent of $p$**: only the number of points $n$ counts (logarithmically). And the bound is **pessimistic**: it guarantees *all* the pairs. Let us measure what really happens on our 1,797 digits ($p=64$).


```text
  k  mean ratio  std deviation    5% - 95% pairs within ±20%
  5       0.944          0.286 0.49 - 1.43             48.9%
 10       0.978          0.202 0.65 - 1.32             66.7%
 20       0.978          0.148 0.74 - 1.23             81.7%
 40       0.963          0.096 0.81 - 1.12             95.0%
 64       0.968          0.075 0.85 - 1.09             98.7%
100       0.970          0.062 0.87 - 1.07             99.7%
200       0.965          0.046 0.89 - 1.04            100.0%
library bounds (n = 1797): epsilon 0.5 -> 359 | epsilon 0.2 -> 1729
```

![Ratio of the distance after random projection to the distance before, for 1,797 digits and projections of dimension $k$ from 5 to 200: the boxes tighten around 1 as $k$ increases.](figures/ch03-jl.png)

The theoretical bound requires $k\ge359$ for $\varepsilon=0.5$ and $k\ge1{,}729$ for $\varepsilon=0.2$, that is, **more than the 64 original pixels**: it is only useful in very high dimension. In practice, distances are preserved much better than that: with $k=40$, $95.0\%$ of the distances are preserved to within $\pm20\%$, with $k=64$, $98.7\%$, and with $k=200$, practically all of them. The mean of the ratios is slightly below $1$ (between $0.94$ and $0.98$ depending on $k$), for two reasons. We measure the distance, not its square, and Jensen's inequality gives $\mathbb E\sqrt X\le\sqrt{\mathbb EX}$; this effect, of about $1/(4k)$, only counts for small $k$. The rest is chance: all the pairs share the same matrix $R$, so their ratios deviate together, and another draw of $R$ can give a mean above $1$.

> 💡 **When are random projections useful?** When $p$ is huge (tens of thousands of columns), because they are **instantaneous**, depend on no data (a new point can be projected without refitting), and preserve the distances that neighborhood methods need. To understand data of moderate dimension, PCA remains preferable: it chooses the directions **that matter**.

### 3.2.7 How many dimensions should we keep? And the idea of a manifold

There is no universal rule; we combine three clues.

1. **The variance kept**: a threshold (80%, 90%, 95%) or an elbow on the cumulative plot. Quick, but the threshold is arbitrary.
2. **Reconstruction**: the relative reconstruction error equals one minus the variance kept (Eckart–Young); we compare it with what we can tolerate.
3. **Downstream usefulness**: we measure the performance of the final task (the accuracy of a classifier, the quality of a clustering) as a function of the number of dimensions, **by cross-validation** (section 1.2), and we stop when it levels off. On the digits, accuracy levels off at around $20$ components: this is the criterion that counts, because it measures what we want to do with the data.

Volume II (section 3.1.6) also mentions parallel analysis, which compares the eigenvalues with those of structureless data: it is the same "structureless reference" logic as in 3.1.3.

**The manifold hypothesis.** Why is compression possible at all? Because real data often live near a **manifold** of low dimension: a surface (curved, folded) embedded in a space of high dimension. The famous "Swiss roll" illustrates this: points on a rolled-up sheet, in a 3-dimensional space, although the sheet itself has dimension 2. PCA, which can only project onto a plane, **crushes the layers of the roll onto one another**; a method that respects the **distances along the surface** (Isomap, which unrolls the manifold from the nearest-neighbor graph) unfolds it. The t-SNE and UMAP methods (section 3.4) rest on this same hypothesis.


![The Swiss roll in 3 dimensions, its projection by PCA (the layers overlap) and its unrolling by Isomap (the color, which marks the position along the roll, varies smoothly).](figures/ch03-swiss-roll.png)

### 3.2.8 Reducing before clustering: on the shop's customers

Back to the 12,000 customers. A common practice is to **reduce** the seven features by PCA before running k-means. Is it neutral?


```text
 components kept  variance kept  ARI with the truth (k=4)
               2          0.641                     0.480
               3          0.762                     0.489
               4          0.857                     0.502
               5          0.932                     0.479
               7          1.000                     0.487
                  PC1   PC2   PC3
age              0.04 -0.43  0.80
orders           0.47 -0.20 -0.10
spend (log)      0.52 -0.27 -0.22
recency         -0.50  0.15  0.22
promo share      0.25  0.58  0.13
email opening    0.39  0.16  0.46
promos received  0.21  0.57  0.14
```

![Directions of the seven behavioral features in the plane of the first two principal components: the first sets recency against activity, the second groups the features related to promotions.](figures/ch03-shop-pca.png)

The first component ($37\%$ of the variance) sets **recency** against **activity** (number of orders, spend, email opening): it is an "active customer versus dormant customer" axis. The second ($27\%$) groups `promo_share` and `promos_received_12m`: a "sensitivity to promotions" axis. Keeping $4$ components ($85.7\%$ of the variance) gives an ARI of $0.502$ with the hidden truth, against $0.487$ with the $7$ features: the reduction **does not destroy** the structure, and even removes a little noise. With only $2$ components, we fall back to $0.480$. The lesson: reduction is not neutral, and its effect must be **measured**, with the same tests as clustering (3.1), rather than assumed.

> ✅ **Key takeaways (dimensionality reduction)**
> - In high dimension, distances get closer to one another (relative spread in $1/\sqrt d$): neighborhood methods suffer, hence the value of reducing.
> - PCA keeps the variance, and the relative reconstruction error equals **one minus the variance kept** (Eckart–Young); the right number of components is chosen by **downstream usefulness**, checked by cross-validation.
> - **Kernel PCA** captures nonlinear structures; **truncated SVD** avoids centering (sparse data); **NMF** gives **additive, readable** components; **random projections** preserve distances (Johnson–Lindenstrauss) at low cost when $p$ is huge.
> - Real data often live near a **manifold** of low dimension: this is what makes reduction possible, and what t-SNE and UMAP try to unfold.

> 📒 **Practice.** Workbook, chapter 3: applications 3.4 and 3.8, exercises 3.6 to 3.8.


## 3.3 ➕ Going further: DBSCAN, hierarchical clustering, Gaussian mixtures

> 🧭 **Optional section.** It extends 3.1 with three methods, each of which lifts an assumption of k-means: that clusters are **balls** (DBSCAN and the hierarchical linkages), that they are **clear-cut** (Gaussian mixtures give "soft" memberships). You can skip it without losing the thread of the chapter.

k-means assumes, without saying so, that each cluster is a **convex** and roughly **spherical** region around its center: it cuts space into Voronoi cells. When clusters are elongated, curved or intertwined, this assumption betrays the data. The textbook case is that of the **two moons**: two interlocking crescents. A human sees two groups at once; k-means, which has to cut space with a straight line, mixes them.

### 3.3.1 DBSCAN: clusters as dense regions

**DBSCAN** (Ester et al., 1996) defines a cluster as a **dense region** separated from other dense regions by empty areas. It does not need to know the number of clusters, it accepts any shape, and above all it has a natural answer for the points that belong to no cluster: they are **noise**.

It has only two parameters: a radius $\varepsilon$ and a minimum count $m$ (`min_samples`). For a point $\mathbf x$, its **neighborhood** is the set of points at a distance of at most $\varepsilon$ from it (itself included). The points then fall into three types:

- a **core** point has at least $m$ points in its neighborhood;
- a **border** point is not a core point, but lies in the neighborhood of one;
- a **noise** point is neither.

A cluster is the set of points obtained by starting from a core point and **moving step by step from one neighboring core point to the next** (two core points are connected if they are at a distance $\le\varepsilon$), to which we add their border points.

**An example by hand, in dimension 1.** Nine values: $1;\ 1.2;\ 1.4;\ 1.85;\ 2.5;\ 5;\ 5.1;\ 5.3;\ 9$, with $\varepsilon=0.5$ and $m=3$.

- The neighborhood of $1$ is $\{1;\ 1.2;\ 1.4\}$: three points, so it is a **core** point. The same goes for $1.2$ (neighborhood $\{1;\ 1.2;\ 1.4\}$) and for $1.4$ (neighborhood $\{1;\ 1.2;\ 1.4;\ 1.85\}$).
- The point $1.85$ has only two points in its neighborhood ($1.4$ and itself): it is not a core point; but it is at $0.45$ from the core point $1.4$, so it is a **border** point: it joins the first cluster.
- The point $2.5$ is at $0.65$ from the nearest point: neither a core point nor the neighbor of one, it is **noise**.
- $5$, $5.1$ and $5.3$ form a second cluster, each of them being a core point. Finally, $9$ is noise.


```text
 value   type  cluster
  1.00   core        0
  1.20   core        0
  1.40   core        0
  1.85 border        0
  2.50  noise       -1
  5.00   core        1
  5.10   core        1
  5.30   core        1
  9.00  noise       -1
```

The library's table confirms the reasoning: two clusters (labels $0$ and $1$), six core points, one border point and two noise points (label $-1$).

**Choosing $\varepsilon$ and $m$.** The minimum count $m$ is usually set to $2p$ ($p$ being the dimension), or more when the data are noisy. The radius $\varepsilon$ is read on the **$k$-distance plot**: for each point, we compute the distance to its $m$-th nearest neighbor (the point itself counting as the first, as in the neighborhood), we sort these distances, and we look for the "elbow" of the curve, beyond which the distances climb sharply (the isolated points). On the two moons, with $m=5$, the distance to the 5th neighbor is at most $0.057$ for half of the points and at most $0.128$ for $99\%$ of them.


```text
 epsilon  clusters  noise points   ARI
    0.05        35           266 0.021
    0.10         2             4 0.987
    0.15         2             0 1.000
    0.20         2             0 1.000
    0.30         1             0 0.000
```

![Two interlocking moons: k-means, DBSCAN with $\varepsilon=0.15$, hierarchical clustering with single linkage and with Ward linkage. Gray points would be noise.](figures/ch03-moons.png)

![$k$-distance plot of the two moons (distance to the 5th neighbor, sorted) with two of the values of $\varepsilon$ tested.](figures/ch03-kdistances.png)

The sensitivity to $\varepsilon$ is clear. Too small ($0.05$), it **fragments** the moons into 35 tiny clusters and declares 266 points "noise" (ARI $0.021$). In the interval from $0.1$ to $0.2$, it recovers the two moons (ARI $0.987$ to $1.0$). Too large ($0.3$), the two moons **merge** into a single cluster (zero ARI). This is the main limitation of DBSCAN: one radius for the whole population, hence a **single density**. When the clusters have very different densities, no $\varepsilon$ is right.

> ⚠️ **DBSCAN does not work everywhere.** On the shop's customers, it fails: the distributions are skewed and the cloud forms a **continuum** of varying densities. With $m=14$ ($=2p$), $\varepsilon=0.8$ gives 3 clusters but **16.5%** noise and an ARI of $0.214$ with the truth (against $0.487$ for k-means); $\varepsilon=0.5$ declares 86% of the points noise; $\varepsilon=1.2$ merges almost everything. The method excels on well-separated geometric shapes, not on behavioral profiles with blurry borders.


```text
 epsilon  clusters  share of noise    ARI
     0.5         7           0.860 -0.016
     0.8         3           0.165  0.214
     1.2         2           0.008 -0.002
```

### 3.3.2 Hierarchical clustering, revisited through its linkages

Volume II (section 3.3.4) presented agglomerative hierarchical clustering: we start from $n$ clusters of one point and merge, at each step, the two closest clusters, which produces a **dendrogram** that we cut at the desired height. What remains is to define the distance between **two clusters**: this is the **linkage**.

- **Single linkage**: the smallest distance between a point of one cluster and a point of the other. It follows the "chains" of nearby points, so it recovers elongated shapes, but it is prone to **chaining** (a bridge of a few points merges two distinct clusters).
- **Complete linkage**: the largest distance. It produces compact clusters of limited diameter.
- **Average linkage**: the average distance over all pairs.
- **Ward linkage**: we merge the two clusters whose merger **increases the within-cluster variance** $W$ **the least**; it is the hierarchical counterpart of k-means, and it gives ball-shaped clusters.

On the two moons, the effect of the linkage is spectacular (see the table: single linkage recovers the crescents perfectly, the ARI of Ward linkage is modest).

```text
                        method   ARI
                 k-means (k=2) 0.252
         DBSCAN (epsilon=0.15) 1.000
  hierarchical, single linkage 1.000
hierarchical, complete linkage 0.426
 hierarchical, average linkage 0.557
    hierarchical, Ward linkage 0.557
```

Single linkage reaches an ARI of $1.0$; average linkage and Ward linkage, $0.557$; complete linkage, $0.426$; k-means, $0.252$. **No linkage is "the right one"**: each encodes an idea of the shape of a cluster. They share one practical limitation: hierarchical clustering generally has to store the distances between all pairs, a memory cost of the order of $n^2$: painless for a few thousand points, already heavy for our 12,000 customers (72 million distances), impossible for a few hundred thousand.

### 3.3.3 Gaussian mixtures: "soft" memberships

k-means assigns each customer to **one** cluster, with no middle ground. Yet a customer halfway between loyal and occasional does not really belong to either. **Gaussian mixture models** (GMM) capture this by assuming that the data are drawn from a **mixture of normal distributions**:

$$p(\mathbf x)=\sum_{k=1}^K\pi_k\,\mathcal N(\mathbf x\mid\boldsymbol\mu_k,\Sigma_k),\qquad \pi_k\ge0,\ \sum_k\pi_k=1.$$

Each cluster $k$ has its center $\boldsymbol\mu_k$, its **shape** (the covariance matrix $\Sigma_k$: a ball, an ellipse, a tilted ellipse) and its **weight** $\pi_k$. The big difference: for a customer $\mathbf x_i$, the model does not say "cluster 2", it gives the **membership probabilities** (or *responsibilities*)

$$\gamma_{ik}=\frac{\pi_k\,\mathcal N(\mathbf x_i\mid\boldsymbol\mu_k,\Sigma_k)}{\sum_{l=1}^K\pi_l\,\mathcal N(\mathbf x_i\mid\boldsymbol\mu_l,\Sigma_l)}.$$

The parameters are chosen by maximizing the likelihood, but the sum inside the logarithm makes a direct calculation impossible. We get around this with the **EM** algorithm (*Expectation–Maximization*, Dempster, Laird and Rubin, 1977), which alternates two simple steps:

- **E step** (expectation): with the current parameters, compute the responsibilities $\gamma_{ik}$;
- **M step** (maximization): update the parameters, treating the $\gamma_{ik}$ as weights:
$$N_k=\sum_i\gamma_{ik},\qquad \boldsymbol\mu_k=\frac1{N_k}\sum_i\gamma_{ik}\,\mathbf x_i,\qquad \Sigma_k=\frac1{N_k}\sum_i\gamma_{ik}(\mathbf x_i-\boldsymbol\mu_k)(\mathbf x_i-\boldsymbol\mu_k)^\top,\qquad \pi_k=\frac{N_k}n.$$

> 📐 **Where do these formulas come from?** Let us derive the update of $\boldsymbol\mu_k$. The log-likelihood is $\ell=\sum_i\ln\sum_k\pi_k\mathcal N(\mathbf x_i\mid\boldsymbol\mu_k,\Sigma_k)$. Since $\partial_{\boldsymbol\mu_k}\mathcal N(\mathbf x\mid\boldsymbol\mu_k,\Sigma_k)=\mathcal N\,\Sigma_k^{-1}(\mathbf x-\boldsymbol\mu_k)$, we get
> $$\frac{\partial\ell}{\partial\boldsymbol\mu_k}=\sum_i\underbrace{\frac{\pi_k\mathcal N(\mathbf x_i\mid\boldsymbol\mu_k,\Sigma_k)}{\sum_l\pi_l\mathcal N(\mathbf x_i\mid\boldsymbol\mu_l,\Sigma_l)}}_{\gamma_{ik}}\Sigma_k^{-1}(\mathbf x_i-\boldsymbol\mu_k).$$
> Setting this gradient to zero gives $\sum_i\gamma_{ik}(\mathbf x_i-\boldsymbol\mu_k)=0$, that is, $\boldsymbol\mu_k=\sum_i\gamma_{ik}\mathbf x_i/N_k$: **a mean weighted by the responsibilities**. The other formulas are proved in the same way (with a Lagrange multiplier for the constraint $\sum_k\pi_k=1$). One then shows (by Jensen's inequality, which provides a lower bound on $\ell$ that the E step makes exact at the current point) that **an EM iteration can never lower the likelihood**; the algorithm therefore converges to a **local** maximum, which means that, as with k-means, it has to be restarted several times.

> 💡 **k-means is a limiting case of EM.** If all the clusters are balls with the same variance $\sigma^2$ and the same weight, and we let $\sigma\to0$, the responsibilities become $0$s or $1$s (the nearest cluster wins): the E step becomes Lloyd's assignment, the M step becomes the update of the centers. A Gaussian mixture is a k-means "with nuances".

**One EM iteration by hand.** Four values, $0;\ 1;\ 4;\ 6$, two clusters. To keep the calculation manageable by hand, we simplify: both clusters have the same variance $\sigma^2=1$ and the same weight $1/2$, and **only the means** are to be estimated; we start from $\mu_1=0$ and $\mu_2=3$. The responsibility of cluster 1 for a value $x$ is $\gamma_1(x)=1/\big(1+e^{-[(x-\mu_2)^2-(x-\mu_1)^2]/2}\big)$.

- $x=0$: $(9-0)/2=4.5$, so $\gamma_1=1/(1+e^{-4.5})\approx0.989$.
- $x=1$: $(4-1)/2=1.5$, so $\gamma_1\approx0.818$.
- $x=4$: $(1-16)/2=-7.5$, so $\gamma_1\approx0.0006$; $x=6$: $\gamma_1\approx0$.

M step: $\mu_1=\dfrac{0\times0.989+1\times0.818+4\times0.0006}{0.989+0.818+0.0006}\approx0.454$ and, with $\gamma_2=1-\gamma_1$, $\mu_2=\dfrac{1\times0.182+4\times0.9994+6\times1}{0.011+0.182+0.9994+1}\approx4.642$. The two centers have moved close to their final values; two or three iterations are enough.


```text
responsibilities of cluster 1 at iteration 1: [9.890e-01 8.176e-01 6.000e-04 0.000e+00]
iteration 0 : mu = [0. 3.]
iteration 1 : mu = [0.454 4.642]
iteration 2 : mu = [0.504 4.998]
iteration 3 : mu = [0.506 5.001]
```

![Three stages of the EM algorithm on six values: the mixture (blue) and its two components (dashed) at the start, after one iteration, then at convergence; the log-likelihood $\ell$ increases.](figures/ch03-em.png)

The program confirms the numbers found by hand: after one iteration, $\mu=(0.454;\ 4.642)$. The figure shows a **full** EM (means, standard deviations and weights) on six values: the likelihood increases at each iteration, as the theory guarantees.

**Choosing the number of components: the BIC criterion.** Unlike k-means, a GMM has a **likelihood**, and therefore a model selection criterion: the **BIC** (*Bayesian Information Criterion*), $\mathrm{BIC}=-2\ln\hat L+q\ln n$, where $q$ is the number of free parameters. It rewards the fit and penalizes complexity (lower is better). On the customers, with $p=7$ features and a full covariance, each component costs $7+28=35$ parameters (plus a weight).


```text
 k    BIC  ARI with the truth
 1 207243               0.000
 2 180819               0.336
 3 117562               0.276
 4 106300               0.503
 5 104420               0.469
 6 102459               0.407
 7 101505               0.358
 8 101462               0.358
covariance    BIC  ARI with the truth
      full 106300               0.503
      diag 114379               0.477
 spherical 197934               0.497
      tied 181073               0.506
share of customers with highest probability < 0.7: 0.07
```

![BIC of a Gaussian mixture with full covariance for each number of components (left) and ARI with the hidden truth (right).](figures/ch03-bic.png)

The BIC plunges until $k=4$ (from $117{,}562$ to $106{,}300$ between $k=3$ and $k=4$), then gains only small amounts ($104{,}420$ at $k=5$, $102{,}459$ at $k=6$, and barely $43$ from $k=7$ to $k=8$): the elbow is at $4$. Yet the BIC keeps decreasing slowly, because the features (counts, amounts) are **not exactly Gaussian**: small additional components serve to follow the skewness. At $k=4$, the full-covariance mixture reaches an ARI of $0.503$, slightly better than k-means ($0.487$).

The table of covariance types is a warning. The **spherical** covariance (balls, like k-means) has a very poor BIC ($197{,}934$) but an almost identical ARI ($0.497$); the **full** covariance has the best BIC ($106{,}300$). The BIC judges **the quality of the density fit**, the ARI judges **the quality of the partition**: these are two different goals, which do not always rank the models in the same way.

Finally, the special benefit of the mixture: **$7.0\%$** of the customers have a highest membership probability below $0.7$ (and $16.8\%$ below $0.9$), which means that they really are "between two clusters". This uncertainty, which a clear-cut k-means hides, is useful information: we can reserve the most targeted messages for the customers whose membership is certain.

> ✅ **Key takeaways (methods beyond k-means)**
> - **DBSCAN**: clusters = dense regions, any shape, explicit noise; but a single radius $\varepsilon$ (a single density), and unsuited to data that form a continuum.
> - **Hierarchical clustering**: the **linkage** (single, complete, average, Ward) defines the shape of the clusters; memory cost in $n^2$.
> - **Gaussian mixtures**: **probabilistic** memberships, elliptical shapes, estimation by **EM** (the likelihood never goes down, local optimum); the **BIC** guides the choice of $K$.
> - No method is superior in itself: we choose according to the likely shape of the clusters, then **validate** with the tests of 3.1.

> 📒 **Practice.** Workbook, chapter 3: applications 3.5 and 3.6, exercises 3.9 to 3.11.


## 3.4 ➕ Going further: t-SNE and UMAP

> 🧭 **Optional section.** It presents the two most widely used methods for **drawing** high-dimensional data. Above all, it explains what these drawings allow us to conclude, and what they do **not**: this is the most important part, and the one that quick tutorials forget.

PCA projects onto a plane and keeps the directions of large variance: it is excellent for understanding the overall structure, but it crushes fine groups when they differ by *local* details. The handwritten digits are an example: on a PCA plane, the ten digits overlap widely. The **nonlinear embedding** methods have another goal: that **two points that are neighbors in the original space remain neighbors on the drawing**. They rest on the manifold hypothesis seen in 3.2.7.

### 3.4.1 t-SNE: preserving neighborhoods

**t-SNE** (van der Maaten and Hinton, 2008) works in two stages.

**(1) Measuring the neighborhoods in the original space.** For each point $\mathbf x_i$, we define the probability that $\mathbf x_j$ is "chosen as a neighbor" of $\mathbf x_i$ by a Gaussian curve centered at $\mathbf x_i$:

$$p_{j\mid i}=\frac{\exp\!\big(-\|\mathbf x_i-\mathbf x_j\|^2/2\sigma_i^2\big)}{\sum_{l\ne i}\exp\!\big(-\|\mathbf x_i-\mathbf x_l\|^2/2\sigma_i^2\big)},\qquad p_{ij}=\frac{p_{j\mid i}+p_{i\mid j}}{2n}.$$

The width $\sigma_i$ is chosen **point by point** so that the distribution $p_{\cdot\mid i}$ has a given **perplexity**, $2^{H(p_{\cdot\mid i})}$, where $H$ is the Shannon entropy: the perplexity reads as the **effective number of neighbors** of each point (5 to 50 in practice). A point in a dense region gets a small $\sigma_i$, an isolated point a large $\sigma_i$: each always has "roughly the same number of neighbors".

**(2) Recovering these neighborhoods on a drawing.** We place each point at a position $\mathbf y_i$ of the plane, with similarities

$$q_{ij}=\frac{(1+\|\mathbf y_i-\mathbf y_j\|^2)^{-1}}{\sum_{k\ne l}(1+\|\mathbf y_k-\mathbf y_l\|^2)^{-1}},$$

which use a Student distribution with one degree of freedom (a Cauchy distribution) instead of a Gaussian: its **heavy tails** leave room for the groups, on a drawing where space is scarce (this is the "crowding problem", which the Gaussian handles badly). We look for the positions that bring $q$ close to $p$, by minimizing the **Kullback–Leibler divergence**

$$\mathrm{KL}(P\,\|\,Q)=\sum_{i\ne j}p_{ij}\ln\frac{p_{ij}}{q_{ij}}$$

by gradient descent, and the gradient has a simple form:

$$\frac{\partial\,\mathrm{KL}}{\partial\mathbf y_i}=4\sum_{j}(p_{ij}-q_{ij})\,(\mathbf y_i-\mathbf y_j)\,(1+\|\mathbf y_i-\mathbf y_j\|^2)^{-1}.$$

Each point is **attracted** by its true neighbors ($p_{ij}>q_{ij}$) and **repelled** by the false ones ($q_{ij}>p_{ij}$). The problem is not convex: the result depends on the initialization and on chance.

### 3.4.2 UMAP: a neighbor graph, then a drawing

**UMAP** (McInnes, Healy and Melville, 2018) follows the same logic with other tools, borrowed from topology. We first build a **weighted nearest-neighbor graph**: each point is connected to its $n_{\text{neighbors}}$ nearest neighbors with a weight that decreases with distance, **rescaled by the distance to the nearest neighbor** (so each point is strongly connected to at least one other, whatever the local density); the graph is made symmetric by a "fuzzy" union. We then look for positions in the plane whose similarity graph resembles this graph, by minimizing a **cross-entropy** by stochastic gradient descent, with a sampling of distant pairs for the repulsion. There are two main parameters: `n_neighbors` (size of the local neighborhood; small = fine details, large = overall view) and `min_dist` (how tightly the points of a group may be packed on the drawing).

Compared with t-SNE, UMAP is **faster** (especially beyond a few thousand points) and can **project a new point** onto an existing drawing (`transform` method), which t-SNE cannot do.

### 3.4.3 The handwritten digits, seen by three methods

To measure the quality of an embedding objectively, we use its **trustworthiness**: for each point, we look at its $k$ nearest neighbors **on the drawing** and penalize those that were not among its $k$ nearest neighbors in the original space, all the more so if their original rank is distant:

$$T(k)=1-\frac{2}{nk(2n-3k-1)}\sum_{i=1}^n\ \sum_{j\in U_i(k)}\big(r(i,j)-k\big),$$

where $U_i(k)$ is the set of "false neighbors" of point $i$ and $r(i,j)$ the rank of $j$ among the neighbors of $i$ in the original space. It equals $1$ for an embedding that creates no false neighbor. We work on a sample of 800 digits (the methods are slow) and take $k=10$.


```text
               method  trustworthiness (k=10)  faithfulness of distances between digits
                  PCA                   0.827                                     0.801
  t-SNE, perplexity 5                   0.987                                     0.710
 t-SNE, perplexity 30                   0.991                                     0.819
t-SNE, perplexity 100                   0.984                                     0.836
    UMAP, 5 neighbors                   0.985                                     0.475
   UMAP, 15 neighbors                   0.987                                     0.674
   UMAP, 50 neighbors                   0.984                                     0.701
areas of the convex hull of each digit (t-SNE, perplexity 30): from 85 to 915 | class sizes from 76 to 90
```

![The 800 handwritten digits in two dimensions by PCA and by t-SNE (perplexity 5, 30 and 100). Each color is a digit; the number marks the median position of the digit.](figures/ch03-tsne.png)

![The same digits by UMAP, with 5, 15 and 50 neighbors.](figures/ch03-umap.png)

The difference with PCA is striking: on the PCA plane, the digits overlap; with t-SNE and UMAP, clear **islands** appear, one per digit for most digits (only the 1s and the 8s remain partly entangled). Trustworthiness confirms it: $0.827$ for PCA, from $0.984$ to $0.991$ for t-SNE (the best setting is perplexity $30$, with $0.991$), from $0.984$ to $0.987$ for UMAP. These methods **preserve local neighborhoods remarkably well**. But look at the right-hand column of the table.

### 3.4.4 What we have no right to read on a drawing

The last column of the table measures the **faithfulness of the distances between digits**: we compute the center of each digit in the original space, then on the drawing, and we measure how far the two rankings of the distances between centers agree (Spearman's rank correlation). Surprise: PCA, although its local neighborhoods are poorer, gets $0.801$, **almost as much as** the best t-SNEs ($0.836$ for perplexity $100$, $0.819$ for $30$) and clearly more than UMAP with 15 neighbors ($0.674$) or 5 neighbors ($0.475$). t-SNE at perplexity $5$ ($0.710$) is less faithful than PCA. **These methods preserve the local neighborhood, not the global geometry.** Hence four prohibitions.

1. **Do not read the distances between groups.** Two islands that are close on the drawing are not necessarily close in the original space; two distant islands are not necessarily farther apart than others.
2. **Do not read the size of the groups.** The algorithms expand dense regions and contract sparse ones. The areas of the convex hull of each digit on the t-SNE drawing (perplexity $30$) range from $85$ to $915$ units (a ratio of more than $10$) for classes of comparable size ($76$ to $90$ digits).
3. **Do not believe the fine shapes.** An elongated group, or a "bridge" between two islands, depends on the hyperparameters: when the perplexity goes from $5$ to $100$ (figure), the overall layout and the islands rearrange themselves.
4. **Do not forget that the result depends on chance.** The optimization is not convex. With three different random initializations, the drawings differ, even if the substance remains stable.


```text
 seed  trustworthiness  ARI of the 10 clusters with the true digits
    0            0.991                                        0.811
    1            0.990                                        0.807
    2            0.990                                        0.793
ARI between the clusters of seeds 0 and 1: 0.987 | 0 and 2: 0.923
```

![Three runs of t-SNE with different random initializations (perplexity 30): the positions of the islands change, the local neighborhoods remain.](figures/ch03-tsne-seeds.png)

The three drawings are different (the islands are not in the same places), but the **neighborhoods** remain the same: almost identical trustworthiness ($0.990$ to $0.991$) and, if we split the points of each drawing into 10 clusters with k-means, the clusters are almost the same from one seed to another (ARI of $0.987$ between seeds 0 and 1, $0.923$ between 0 and 2). The *local* structure is stable; the *global* layout is not.

> ⚠️ **Rule of use.** t-SNE and UMAP are tools for **visual exploration**: they suggest hypotheses (do these customers form a group? is this class homogeneous?) that must then be **checked with quantitative methods** (3.1). Do not cluster on the coordinates of an embedding without precautions, and never publish a drawing without stating the method, its hyperparameters and the seed. For reproducibility: fix `random_state`, prefer initialization by PCA (`init="pca"`, more stable for the global layout) and note the number of points.

### 3.4.5 One last look: the shop's customers

What does UMAP give on our customers, whose hidden truth we know?


```text
 island  customers  majority segment  share of segment  orders (mean)  90-day churn
      0        135                 0              0.83           0.00         0.378
      1        673                 1              0.42           4.23         0.064
      2        192                 2              1.00           4.20         0.193
trustworthiness of UMAP on 1,000 customers: 0.967
ARI with the truth, k-means on the 7 features: 0.491 | k-means on the UMAP plane: 0.514
```

![UMAP of 1,000 customers of the shop, colored by the true hidden segment (left) then by 90-day churn (right).](figures/ch03-umap-customers.png)

Unlike with the digits, the drawing does not show ten clear islands: it shows **two very clear ones** and a large cloud. To isolate them objectively, we group the points of the plane with DBSCAN ($\varepsilon=0.6$), which gives the table above.

- **Island 2** (192 customers) is made up $100\%$ of "bargain hunters" (true segment 2): their behavior is so particular that no other customer resembles them.
- **Island 0** (135 customers, $83\%$ of them occasional) gathers customers who placed **no order** during the year (mean of $0.00$) and of whom $37.8\%$ leave: these are the **dormant customers** spotted in 3.1.7.
- The rest (673 customers) is a **continuous cloud** in which the loyal customers make up only $42\%$ of the total, mixed with the big spenders and the occasional customers: this is precisely the area that k-means could not separate, and the embedding does not separate it either.

The embedding is faithful to the neighborhoods (trustworthiness of $0.967$), but k-means on the UMAP plane recovers the truth only slightly better than k-means on the original features (ARI of $0.514$ against $0.491$). The drawing has therefore **confirmed** what the tests of 3.1 suggested (clear-cut segments for the extreme behaviors, a continuum for the others) without revealing anything new. An attractive drawing is not proof of clusters, but it helps us understand **where** the structure exists and where it does not.

> ✅ **Key takeaways (t-SNE and UMAP)**
> - Goal: preserve the **local neighborhoods** (t-SNE: Kullback–Leibler divergence between Gaussian and Student neighborhoods; UMAP: fuzzy neighbor graph and cross-entropy).
> - **Trustworthiness** measures local quality; these methods push it very high, well beyond PCA.
> - But **the global geometry is not preserved**: we read neither the distances between groups, nor their size, nor the fine shapes; the result depends on the perplexity, the number of neighbors and the seed.
> - They are tools for **exploration**, not for proof: any hypothesis read on a drawing is checked with the tests of 3.1.

> 📒 **Practice.** Workbook, chapter 3: application 3.7, exercise 3.12.


## Chapter 3 summary

You can now:

- **judge a partition without a right answer**: internal criteria (inertia, silhouette, Calinski–Harabasz, Davies–Bouldin), comparison with a **structureless reference** (silhouettes compared, gap statistic, and why the choice of reference matters), **stability** by subsampling, **adjusted Rand index** and normalized mutual information when a truth exists, and above all the **usefulness** of the clusters for a decision;
- spot what decides the result before the algorithm does: the **scaling** of the features (an ARI of $0.49$ falls to $0.08$ without standardization) and the **choice of features**;
- explain the **curse of dimensionality** (the relative spread of the distances shrinks like $1/\sqrt d$) and choose a reduction method: **PCA** (reconstruction error = one minus the variance kept, Eckart–Young theorem), **kernel PCA** for nonlinear structure, **truncated SVD** for sparse data, **NMF** for readable parts, **random projections** and the **Johnson–Lindenstrauss** lemma;
- set the number of dimensions by **downstream usefulness**, checked by cross-validation;
- (optionally) use **DBSCAN** (dense clusters, explicit noise, a single radius $\varepsilon$), the **linkages** of hierarchical clustering (single linkage recovers elongated shapes), and **Gaussian mixtures** estimated by **EM** (probabilistic memberships, BIC);
- (optionally) draw high-dimensional data with **t-SNE** and **UMAP**, measure their **trustworthiness**, and **avoid reading** distances between groups, sizes and fine shapes.

Three messages to keep in mind. **An unsupervised result is validated by several tests that agree**, never by a single number. **A method always returns a result**: the structureless reference is your best safeguard. And **reducing is not neutral**: its effect is measured, not assumed.

Chapter 4 returns to **supervised models** from the most concrete angle: the features. Before training a model, we have to encode them, scale them, create them, select them, and deal with imbalanced classes. Many of the gains in machine learning are made there.

> 📒 **Practice.** Workbook, chapter 3: applications 3.1 to 3.8, exercises 3.1 to 3.12.


---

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


The training/test split (75% / 25%, stratified on the target, fixed seed) is the same throughout the chapter; it is made **once and for all, before** any learning. On the raw numerical features, a logistic regression reaches an AUC of 0.858 on the test set and gradient boosting 0.892: these are our **starting points**. The sections that follow show what the different ways of preparing the features are worth, or are not worth.

> 📒 **Practice.** Workbook, chapter 4: the workbook chapter opens with a "Setup" section that loads these data and makes this split again.


## 4.1 Encoding, scaling, transformations

A model only handles **numbers**. But a customer table contains cities, channels, missing values, amounts that range from \$5 to \$3,000, ages, 0/1 indicators. Going from that table to the array of numbers the model will consume is called **preprocessing**. This section details its four main operations: encoding categories, putting the features on a comparable scale, correcting skewed distributions, and handling missing values. The last subsection shows how to put it all together **without leakage**.

### 4.1.1 Two families of models, two sets of needs

Before learning how to transform, let us ask **when it is necessary**. When it comes to preprocessing, models fall into two very different families.

- Models **based on distances or penalties** (k-nearest neighbors, SVMs, regularized logistic regression, neural networks) compare features with one another through sums of squares. If one feature is expressed in dollars (from 0 to 3,000) and another in number of tickets (from 0 to 8), the first one crushes the other: the **scale** decides, without anyone having wanted it to.
- **Tree-based** models (trees, forests, boosting) only ever **compare a feature with a threshold**. Multiplying a feature by 1,000, or applying an increasing transformation such as the logarithm, changes none of the "less than?" comparisons: the possible partitions are the same. They are therefore **insensitive to scale and to monotonic transformations**. On the other hand, they do not easily "see" that a ratio of two features matters, and most implementations cannot read a text category (some, such as `HistGradientBoosting`, LightGBM or CatBoost, accept features declared as categorical).

This observation guides everything else: we choose the preprocessing **according to the model**, not once and for all.

### 4.1.2 Encoding a categorical feature

A **categorical feature** (the city, the acquisition channel, the preferred product category) must be translated into numbers. Four methods cover almost every case, plus a fifth one for very large numbers of levels.

**One-hot encoding.** We create one 0/1 column per level: for the channel, `channel_Shop`, `channel_Website`, `channel_Social`. A customer of the shop is $(1,0,0)$. This is the default method for linear models: each level gets its own coefficient, with no imposed order. Its flaws appear when there are many levels: 20 cities give 20 columns, 2,000 zip codes would give 2,000, almost all of them empty, and trees lose efficiency by fragmenting the information.

**Ordinal encoding.** We replace each level with an integer (1, 2, 3…). It is only correct if the levels have a **natural order** ("never / sometimes / often"). Applied to cities, it invents an order that does not exist: a linear model would believe that city 3 lies "between" cities 2 and 4.

**Frequency encoding.** We replace each level with its **frequency** in the training set (the share of customers who live there). A single column, no leakage of the target, but the information "large or small city" gets mixed up with everything else.

**Target encoding.** We replace each level with the **mean of the target** observed in that level: for the city, the churn rate of the customers who live there. It is powerful (a single column, which directly contains the useful information), but it is also **the most classic source of data leakage** in preprocessing. Let us see why.

**The hashing trick.** When a feature has thousands or even millions of levels (product identifiers, words), we apply a **hash function** to the name of the level, take the result modulo $m$, and place the level in one of the $m$ columns of a one-hot encoding of fixed width (for example $m=256$). There is no dictionary to keep, and new levels are accepted without error. The price: **collisions**, that is, different levels that share a column, and columns that can no longer be interpreted. This is what `FeatureHasher` does in scikit-learn.

#### A tiny example

Eight customers, three cities, and the target "the customer left":

| customer | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| **city** | A | A | A | B | B | B | C | A |
| **left** | 1 | 0 | 0 | 1 | 1 | 0 | 1 | 0 |

The mean of the target by city is: for A (customers 1, 2, 3, 8), $\frac{1+0+0+0}{4}=0.25$; for B (customers 4, 5, 6), $\frac{1+1+0}{3}\approx0.67$; for C (customer 7 alone), $\frac11=1$. The overall mean is $\frac48=0.5$.

Look at customer 7. They are **alone** in their city, and their encoding is **1, that is, exactly their own label**. The model learns "customers from city C always leave", when it has simply read its own answer back. This is **target leakage**: the encoding of a row was computed **using the target of that very row**. The rarer a level, the more the encoding of its rows resembles their label, and the more misleading the effect.

#### Two remedies

**Smoothing.** We "pull" the mean of a level towards the overall mean $\mu$, all the more strongly as the level is small:

$$\text{encoding}(m)=\frac{n_m\,\bar y_m+k\,\mu}{n_m+k},$$

where $n_m$ is the number of rows in the level, $\bar y_m$ its mean and $k$ a smoothing parameter (a "number of virtual observations" at the mean $\mu$). With $k=2$, city C goes from $1$ to $\frac{1+2\times0.5}{1+2}\approx0.67$: we no longer trust an isolated customer. This formula is a **weighted average** of the local estimate and the global estimate, the same idea as the shrinkage of the mixed models of Volume II (section 1.7).

**Out-of-fold computation.** We cut the training set into $K$ folds. The encoding of the rows of fold $j$ is computed **only with the rows of the other folds**. No row is ever encoded with its own label. The values obtained are noisy, and so much the better: this noise is the one the model will really meet on new data. To encode the test set, we use the means computed on the **whole** training set.

> ⚠️ **The "leave-one-out" trap.** A popular variant removes only the current row from the computation of its level's mean. It looks reasonable, but it leaks **backwards**: within the same city, all the rows whose target is 1 receive a *lower* value than those whose target is 0. A tree then separates the two groups perfectly by reading the encoding. Prefer the computation by folds.

#### What it changes, for real

To measure the effect of the leakage, we need a **high-cardinality** feature: many levels, few rows per level. Our 20 cities have between 141 and 1,788 customers each, which is not "fine" enough for the leakage to show. So we add a fictitious feature, a **zip code with 400 levels drawn at random**, which has *by construction* no link with churn (about 22 customers per code on average in the training set).


```text
                                         encoding  training AUC         test AUC
mean per code, computed on the whole training set         0.678             0.51
              mean per code, computed out of fold         0.509 (not applicable)
```

The result is unambiguous. With the naive encoding, the feature seems to predict churn on the training set (AUC 0.678) although it is **pure noise**: on the test set, the AUC falls to 0.510, that is, to chance level. The out-of-fold computation honestly gives 0.509 from the training stage: it is not fooled. A model trained on the naive version would give importance to a feature that has none.

What about the shop's **real** cities? The next table compares four encodings on the test set. Each number is an AUC, for a logistic regression and for a boosting model.


```text
            encoding of the city  logistic AUC  boosting AUC
                without the city         0.858         0.892
                         one-hot         0.863         0.895
                       frequency         0.859         0.897
             target, out of fold         0.864         0.896
target (TargetEncoder, smoothed)         0.864         0.897
```

The five rows look alike: adding the city information improves the AUC by a few thousandths (from 0.858 to 0.864 for the logistic regression, from 0.892 to 0.895–0.897 for boosting), but **the differences between encodings are smaller than the uncertainty** of an AUC measured on 3,000 test customers (a standard error of about 0.011, Hanley and McNeil formula; section 1.4). Do not draw a ranking from them. The lesson is not "this encoding is the best"; it is: **with a few well-populated levels, they all do the job; with many rare levels, only the out-of-fold computation stays honest**.

> ✅ **Key takeaways (encoding).** One-hot for linear models and few levels; ordinal only if the order exists; frequency when you want a single column without the target; **target** for many levels, but **always out of fold and smoothed**. And never with the rows of the test set.

### 4.1.3 Putting the features on the same scale

**Scaling** replaces each feature $x$ with a version whose unit has disappeared. Four transformations dominate.

| Transformation | Formula | Property |
|---|---|---|
| **Standardization** | $\dfrac{x-\bar x}{s}$ | mean 0, standard deviation 1; sensitive to extreme values |
| **Min-max** | $\dfrac{x-x_{\min}}{x_{\max}-x_{\min}}$ | everything in $[0,1]$; one extreme value crushes the others |
| **Robust** | $\dfrac{x-\text{median}}{Q_3-Q_1}$ | uses the median and the interquartile range, **insensitive** to extremes |
| **Quantile** | rank of $x$ in the training set, brought back to $[0,1]$ | uniform distribution; undoes any skewness |

An example worked by hand shows how they differ. Five purchase amounts: \$20, \$25, \$30, \$35 and \$400 (the last one is a large business purchase). The mean is $102$ and the standard deviation $\approx149.1$; the median is $30$ and the interquartile range $35-25=10$.


```text
 amount  standardized  min-max  robust  quantile (rank)
   20.0        -0.550    0.000    -1.0             0.00
   25.0        -0.516    0.013    -0.5             0.25
   30.0        -0.483    0.026     0.0             0.50
   35.0        -0.449    0.039     0.5             0.75
  400.0         1.999    1.000    37.0             1.00
```

The extreme value has two opposite effects. With **standardization** and **min-max**, the four small amounts end up **squeezed** into a tiny range (from $-0.55$ to $-0.45$; from $0$ to $0.04$): the information that tells them apart is crushed. With the **robust** transformation, they keep their spacing ($-1$ to $0.5$) and it is the extreme value that goes very far away ($37$): exactly what we want. The **quantile** transformation spreads everything evenly and no longer cares about the real gaps: it is useful when only the **order** matters.

#### Which model needs what?

Let us measure it on the customers: 12 numerical features, four models, with and without standardization.


```text
                       model  no scaling  standardization  quantile
         logistic regression       0.856            0.856     0.850
k-nearest neighbors (k = 25)       0.828            0.853     0.838
  SVM with a Gaussian kernel       0.746            0.788     0.781
     decision tree (depth 5)       0.859            0.859     0.859
L1, C = 0.01 -> kept only WITHOUT scaling: ['area_income', 'promos_received_12m']
L1, C = 0.01 -> kept only WITH standardization: ['loyalty_program', 'promo_share']
```

The table confirms the theory. For **k-nearest neighbors**, standardization takes the AUC from 0.828 to 0.853: without it, the amount spent (in hundreds of dollars) crushes everything in the computation of distances. For the **SVM**, the gain is from 0.746 to 0.788. The **tree** does not move (0.859 in every case): the thresholds change value, not meaning. As for the **logistic regression**, its AUC does not change here (0.856), because the solution of a model without a penalty does not depend on the units of the features: if we multiply a feature by 1,000, its coefficient is divided by 1,000 and the predictions stay the same (scikit-learn applies a light penalty by default, negligible here with 9,000 customers). Things are different as soon as we **penalize** the coefficients (regularization, Volume II, section 1.5, and chapter 2, section 2.1.5): a penalty counts coefficients, and a coefficient depends on the unit of its feature. The last two lines of the output show the effect on a strong $\ell_1$ penalty (which sets the least useful features to zero): without scaling, it **discards** `loyalty_program` and `promo_share` (small-scale features, 0/1 and 0 to 1, which need large coefficients to carry any weight) and keeps `area_income` and `promos_received_12m`; with standardization, the selection is reversed. The AUC hardly moves, but **the model is no longer the same**: without scaling, the unit decides what is "important".

> 💡 **Rule of thumb.** Standardize for anything that computes distances or penalizes coefficients (kNN, SVM, regularized regression, neural networks, PCA). Do not worry about it for trees, forests and boosting. If there are marked extreme values, prefer the robust version.

### 4.1.4 Correcting skewness: logarithm, Box-Cox, Yeo-Johnson

Amounts, durations and counts are almost always **right-skewed**: many small values, a few very large ones (this is the situation of order values, seen in Volume I, section 3.1.3). A **concave** transformation (the logarithm, the square root) pulls in the right tail and makes the distribution more symmetric. The **Box-Cox** family generalizes this idea with a parameter $\lambda$ chosen from the data:

$$x\mapsto\begin{cases}\dfrac{x^{\lambda}-1}{\lambda}&\lambda\neq0\\[2mm]\ln x&\lambda=0\end{cases}\qquad(x>0).$$

For $\lambda=1$, nothing changes (up to a shift); for $\lambda=0$, it is the logarithm; for $\lambda=\frac12$, a square root. Box-Cox requires **strictly positive** values. The **Yeo-Johnson** version also accepts zero and negative values, by treating each sign separately:

$$x\mapsto\begin{cases}\dfrac{(x+1)^{\lambda}-1}{\lambda}&x\ge0,\ \lambda\neq0\\[1mm]\ln(x+1)&x\ge0,\ \lambda=0\\[1mm]-\dfrac{(1-x)^{2-\lambda}-1}{2-\lambda}&x<0,\ \lambda\neq2\end{cases}$$

(the case $x<0,\ \lambda=2$ is $-\ln(1-x)$). The parameter $\lambda$ is chosen by maximum likelihood, **on the training set**.


```text
                raw  after log(1 + x)  after Yeo-Johnson
spend_12m      2.88              0.06               0.00
orders_12m     1.71              0.35               0.06
recency_days   1.89             -0.48              -0.03
average_order  2.54              0.75              -0.00
```

![Distribution of the amount spent over 12 months (customers who placed an order): raw, after the logarithm, after the Yeo-Johnson transformation.](figures/ch04-skewness.png)

The skewness coefficient (Volume I, section 3.1) of the amount spent goes from 2.88 to 0.06 with the logarithm, and to 0.00 with Yeo-Johnson: the distribution becomes almost symmetric. But does a transformation that makes prettier histograms **improve the model**? Here, no: the logistic regression on the raw features gets an AUC of 0.858, and 0.852 after taking logarithms. Whether a customer leaves depends on features such as recency *in days*, with thresholds that make sense in that unit; squashing them does not help. **A transformation is an assumption about the shape of the relationship with the target**, not a neutral cleaning step.

> ⚠️ **Normalizing is not always useful.** We transform for a given model and for a specific reason (a linear regression sensitive to extremes, an SVM, a readable chart), not by reflex. Tree-based models gain nothing from it. And you must **always** measure on a validation set.

**Cutting into classes** (*binning*) is another way to break free from the shape: we replace a continuous feature with classes ("less than 30 days", "30 to 60 days"…), which are then one-hot encoded. This lets a linear model represent a relationship that is not monotonic or that has thresholds, but at the price of losing information inside the classes, and of having to choose boundaries. In 4.2 we will see a better way to find useful boundaries from the data.

### 4.1.5 Missing values

A missing value is not a technical detail: it **tells a story** about how the data were produced. We distinguish three mechanisms (Volume II, introduction: assumptions get checked).

- **MCAR** (*missing completely at random*): being missing depends on nothing. A sensor breaks down at random. Dropping the rows does not introduce bias; imputing with the mean does not bias the mean, but it reduces the spread.
- **MAR** (*missing at random*): being missing depends on other, **observed** variables. Customers with no recorded device are more often those who came to the shop. We can correct for it by relying on these variables.
- **MNAR** (*missing not at random*): being missing depends on the **missing value itself**. Unhappy customers answer the satisfaction survey less often. We cannot fully correct for it with the observed data alone.

Our customers have four incomplete features, of different kinds.


```text
              feature  share missing  churn if missing  churn if present
        average_order          0.136             0.420             0.096
 average_satisfaction          0.128             0.115             0.144
               device          0.152             0.154             0.138
average_delivery_days          0.120             0.135             0.141
```

The figures show that **the very fact of being missing is sometimes very informative**. A missing order value means "no order in 12 months", and these customers leave in **42%** of cases against 9.6% for the others. A missing satisfaction score, on the other hand, goes with a lower churn rate (11.5% against 14.4%). The other two features (device, delivery) have no clear link with churn, as expected when values go missing at random.

#### What should we do?

- **Drop the incomplete rows**: simple, but in this dataset only 66% of the rows are complete; we throw away a third of the customers, and we bias the sample as soon as being missing is informative.
- **Impute** a value: the mean, the median, a constant, the value of the nearest neighbors, or a prediction by another model (iterative imputation).
- **Add a missingness indicator**: a 0/1 column, "this value was missing", next to the imputed value. The model can then use the absence as information.
- **Let the model deal with it**: some boosting libraries (`HistGradientBoosting`, XGBoost, LightGBM) handle missing values natively by learning, at each threshold, which side to send them to.

Let us compare them on our data.


```text
                                 strategy  logistic AUC  boosting AUC
                                     mean         0.859         0.894
                                   median         0.859         0.896
          median + missingness indicators         0.858         0.896
      constant 0 + missingness indicators         0.858         0.894
                nearest neighbors (k = 5)         0.859         0.894
                     iterative imputation         0.859         0.894
boosting: native handling (no imputation)             -         0.892
```

The seven rows give **practically the same result**: from 0.858 to 0.859 for the logistic regression, from 0.892 to 0.896 for boosting. In these data, the choice of imputation hardly matters at all, first because the features that really count (recency, number of orders) are complete, and second because the information "no order" is already carried by an observed feature. That is reassuring, but **not universal**: the next small example shows a case where the missingness indicator changes everything.

#### When being missing is the information

Let us simulate 6,000 customers with a feature $x$ linked to the target ($y=1$ if the customer leaves), and make $x$ missing **more often when the customer leaves**: an MNAR mechanism, like a customer who asked to cancel and was no longer measured.


```text
                   treatment   AUC
       mean imputation alone 0.610
mean + missingness indicator 0.819
```

In this simulation, the value is missing for 53.5% of the churners against 9.4% of the others. When being missing is informative, imputation alone throws this information away: the AUC stays modest (0.610). With the indicator, the model learns that "missing" means "probably gone", and the AUC climbs to 0.819. Hence a simple rule: **always add a missingness indicator for the features whose absence you suspect to be informative**, and let the model decide.

> ⚠️ **Imputing before splitting is a leak.** The mean, the median or the neighbors used to fill the gaps must be computed on the training set and **then applied** to the test set. Imputing the whole table before the split lets information from the test set into the training. The leak is small for a mean over 12,000 rows; it becomes serious with small samples or model-based imputation.

> ✅ **Key takeaways (missing values).** First understand *why* it is missing (structural, random, informative). Dropping rows is the last resort. Impute with the median, **add an indicator** when being missing may mean something, or let a boosting model handle the gaps. And impute **inside** the cross-validation.

### 4.1.6 Putting it all together, without leakage: `Pipeline` and `ColumnTransformer`

We have met four operations that **learn something from the data**: target encoding (means), standardization (a mean and a standard deviation), imputation (a median), the power transformation (a $\lambda$). For each of them, the rule is the same: learn it on the training set (or, in a cross-validation, on the training folds only), then apply it to the rest.

Doing this by hand, fold after fold, is a recipe for forgetting something. Libraries provide objects that **enforce** it:

- a **`Pipeline`** chains steps (preprocessing, then model) and behaves like a single model: `fit` learns all the steps on the data it is given, `predict` applies them;
- a **`ColumnTransformer`** applies different treatments to groups of columns (numerical on one side, categorical on the other).

Passed to `cross_val_score`, a pipeline redoes **at each fold** the complete learning of the preprocessing on the training folds: no leak is possible any more, not even by clumsiness.

```python
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score

numerical = make_pipeline(SimpleImputer(strategy="median", add_indicator=True), StandardScaler())
categorical = make_pipeline(SimpleImputer(strategy="most_frequent"), OneHotEncoder(handle_unknown="ignore"))
prep = ColumnTransformer([("num", numerical, NUM),
                          ("cat", categorical, ["city", "acquisition_channel", "device", "preferred_category"])])
model = make_pipeline(prep, LogisticRegression(max_iter=3000))
scores = cross_val_score(model, customers.loc[tr], ytr, cv=5, scoring="roc_auc")
print(f"Cross-validated AUC: {scores.mean():.3f} (± {scores.std():.3f})")
```
<!--output-->
```text
Cross-validated AUC: 0.860 (± 0.013)
```

This assembly is the **complete model**: the fourteen numerical features are imputed (with indicators) then standardized, the four categorical features are imputed then one-hot encoded (`handle_unknown="ignore"` avoids an error if a level was not seen in training), and then the logistic regression is fitted. The cross-validation runs on the training set (the test set remains untouchable, chapter 1, section 1.4.4) and gives an AUC of 0.860, with a standard deviation of 0.013 from one fold to another. Once fitted on the whole training set, the pipeline gets 0.866 on the test set, consistent with the cross-validation and slightly better than the logistic regression on the numerical features alone (0.858), thanks to the four categorical features.

> 💡 **A single object to save.** Once fitted on the whole training set, the pipeline contains **everything**: preprocessing and model. To predict on new customers, you hand it the raw table. There is no way to forget a step, or to apply in production a preprocessing that differs from the one used in training.


> 📒 **Practice.** Workbook, chapter 4: applications 4.1 (a complete pipeline step by step), 4.2 (out-of-fold target encoding, written by hand) and 4.3 (comparing strategies for missing values); exercises 4.1 to 4.5.


## 4.2 Creating and selecting features

The previous section taught us how to **present** the features we already have. This one teaches us how to **build** new ones and decide which to keep. This is often where most of the performance is won: a model knows how to combine features, but it does not always guess the **notions** that you know from the business ("a customer who no longer comes back", "a promotion that attracts bargain hunters").

### 4.2.1 Thinking like the business: features that mean something

A new feature is a **calculation on the existing columns** that expresses an idea. The most useful families are the following.

**Ratios and rates.** A raw count can rarely be compared from one customer to another: 3 returns is a lot for 4 orders, very little for 40. The **return rate** (returns divided by orders) and the **support tickets per order**, on the other hand, can be compared. A **monthly frequency** (orders divided by tenure, capped at 12 months) corrects the "recent customer" effect.

**RFM profiles.** In retail, three quantities sum up a customer: **recency** (how long ago did they order?), **frequency** (how many times?) and **monetary value** (how much did they spend?). Our data already contain them; we combine them to bring out profiles ("big but dormant", "small but regular").

**Situation indicators.** A 0/1 that encodes a business fact: *never ordered*, *inactive for more than five months*, *contacted support at least three times*. They make explicit the **thresholds** that linear models cannot learn on their own.

**Interactions.** The product or the combination of two features: a customer who is dissatisfied **and** inactive is far more at risk than the sum of the two risks. A linear model only sees *additive* effects; the interaction has to be given to it.

**Time components.** A date breaks down into day of the week, month, hour, time elapsed since an event. An hour raises a particular problem, treated further on (4.2.4).

> 💡 **Where do ideas come from?** (1) Ask the people who know the business: *what makes a customer leave?* (2) Look at the mistakes of the baseline model: which customers does it get wrong, and what do they have in common? (3) Look at trees: their first questions suggest useful thresholds (4.2.2). A created feature is a **hypothesis**; it is tested on the validation data.

### 4.2.2 Discovering thresholds from the data

In which range of recency does the risk of churn take off? Rather than guess, let us look at the churn rate observed **on the training set** (never on the test set: choosing a threshold by looking at the test would be a leak), crossing recency with satisfaction.


![Churn rate (in %) by recency, split by satisfaction: the risk is moderate up to about 160 days, then explodes, especially among dissatisfied customers.](figures/ch04-recency-thresholds.png)

Two facts stand out. The risk of churn is **low and almost flat** up to 120 days of recency (from 5.9% to 9.3%), then it **rises**: 12.9% between 121 and 160 days, 28.4% between 161 and 200, 36.5% beyond that. And the rise is **much steeper when satisfaction is low**: between 161 and 200 days, the churn rate reaches **67%** among dissatisfied customers (below 3.15) against **15%** among the others. The same number of days without an order does not mean the same thing for a happy customer and for an unhappy one. This is an **interaction with a threshold**, exactly what a linear model cannot represent with the raw features.

To find the thresholds precisely, we can let a **shallow tree** suggest them. Its first questions are, by construction, those that best separate the churners from the others.


```text
thresholds suggested by the tree of depth 3 (training only):
  recency_days <= 160.5
  age <= 20.5
  promo_share <= 0.6
  average_satisfaction <= 3.15
  age <= 28.5
```

The tree puts **recency around 160 days** at the top, then, in the branch of inactive customers, **satisfaction around 3.15**; it also isolates a threshold of **promotion share close to 0.60** and two age thresholds that single out the youngest customers (20 or younger among active customers, 28 or younger among the inactive ones who are not dissatisfied). These values are **candidates**: we turn them into features and measure whether they help.

### 4.2.3 Build, then measure

A rule indicator is written in one line:

```python
inactive_and_unhappy = ((customers["recency_days"] > 160) & (customers["average_satisfaction"] < 3.15)).astype(int)
print("share of customers concerned:", round(inactive_and_unhappy.mean(), 3))
```
<!--output-->
```text
share of customers concerned: 0.062
```

Let us build an enriched set of features, in three stages: the raw features, then **generic** features (ratios, frequencies, logs), then **rule indicators** built with the thresholds discovered in the previous step.


```text
           mean         size      
returns   False  True  False True 
tickets3                          
False     0.139  0.098  7591  1099
True      0.303  0.615   284    26

            features  number of columns  logistic AUC  boosting AUC
     14 raw features                 14         0.858         0.892
+ 6 generic features                 20         0.871         0.893
 + 3 rule indicators                 23         0.900         0.900
```

The third rule comes from a cross table computed on the training set: among the 26 customers who combine at least three support tickets with more than 20% of returns, **61.5%** leave, against 13.9% of the customers who have neither (and 30.3% of those who only have the tickets). The group is small, but the gap is clear.

The table has a lot to teach.

- The **generic features** earn the logistic regression 0.013 of AUC (from 0.858 to 0.871) and change almost nothing for boosting (0.892 then 0.893).
- The **rule indicators**, on the other hand, take the logistic regression to **0.900**: a gain of 0.042 over the raw features, which puts it **level with boosting** (0.900), even though logistic regression remains a simple, fast and interpretable model. Boosting, which already discovered these thresholds and interactions on its own, gains little (0.008), less than the uncertainty of an AUC on 3,000 customers (about 0.011, section 4.1).

> 💡 **Feature engineering and model choice are two ways to get the same thing.** A flexible model (trees, boosting) learns thresholds and interactions by itself; a simple model needs to be **given** them. When both reach the same level, the simple model often wins on readability. Conversely, do not expect the same features to help a boosting model.

> ⚠️ **Thresholds discovered on the training set, evaluated on the test set.** The thresholds (160 days, 3.15, 0.60, as well as "at least 3 tickets and more than 20% of returns") were read on the training set. Had we chosen them by looking at the test set, the gain on display would have been inflated: this is the discreet form of data leakage. Business rules known in advance do not raise this problem; those found in the data do.

### 4.2.4 Cyclical features: the example of the hour

An order placed at 11 p.m. and another at 1 a.m. are **close** in the day, but their values (23 and 1) are **far apart** on the number line. For a linear model or a distance, the hour as an integer is misleading: the "end" of the day is glued to its "beginning". The solution is to place the hour on a **circle**, by replacing it with two coordinates:

$$\text{hour}\ \mapsto\ \Bigl(\sin\frac{2\pi\,h}{24},\ \cos\frac{2\pi\,h}{24}\Bigr).$$

Midnight and 11 p.m. become two neighboring points on the circle, while midnight and noon are opposite points. The same idea applies to the day of the week (period 7) and to the month (period 12).

Let us see its effect on the frauds of `transactions.csv`, which are concentrated at night.


```text
        encoding of the hour   AUC  average precision (PR-AUC)
hour as an integer (0 to 23) 0.920                       0.254
     hour as sine and cosine 0.928                       0.262
 "night" indicator (23 to 4) 0.935                       0.284
```

On the training set, 4.1% of the orders placed between 11 p.m. and 4 a.m. (hours 23 to 4) are fraudulent, against 0.6% the rest of the time: the concentration at night can be read directly in the hourly rates. The encoding of the hour matters, but **modestly**: the AUC goes from 0.920 (hour as an integer) to 0.928 (sine and cosine) then 0.935 ("night" indicator), and the average precision from 0.254 to 0.262 then 0.284. The differences agree with the theory, but with 146 test frauds they remain fragile (4.3.6). The indicator is the most economical and the most telling, **provided you know the useful zone** (here, read on the training set); the sine/cosine pair is the general choice when you do not know in advance where it lies.

### 4.2.5 Aggregating: from several rows to one row per customer

Many datasets contain **several rows per entity**: all the orders of a customer, all the runs of a machine. The model expects **one row per customer**. So we **aggregate**, with functions that summarize each entity: the number of orders, the total, mean and maximum amount, the standard deviation, the date of the last order, the share of orders on promotion… The features `orders_12m`, `spend_12m`, `average_order` and `recency_days` of our customer file are precisely aggregates of an order history.

An example worked by hand: a customer placed four orders of \$30, \$45, \$45 and \$120, the last one 12 days ago. Their aggregated features are: count $=4$, total $=240$, mean $=60$, maximum $=120$, median $=45$, recency $=12$ days. Each aggregate is a **hypothesis about what matters**: the mean hides an isolated large purchase, the maximum reveals it.

> ⚠️ **Aggregating over time means choosing a date.** The aggregates of a customer must only use orders placed **before the prediction date**. Including an order placed after the reference date is a data leak, the most common one in practice (see below).

### 4.2.6 Redundancy, zero variance and leakage

Before feeding the model, three common-sense checks.

**Nearly constant features** bring nothing (a column in which 99.9% of the values are equal). We drop them without regret.

**Redundant features** carry the same information: `spend_12m` is roughly the number of orders multiplied by the average order value, and the share of purchases on promotion is linked to the number of promotions received. They do not harm a tree, but they make the coefficients of a linear model unstable (Volume II, section 1.3, multicollinearity).


```text
orders_12m           spend_12m        0.74
promos_received_12m  promo_share      0.67
spend_12m            average_order    0.50
orders_12m           returns_12m      0.49
```

**Data leakage** is the most important check. Our file deliberately contains a trap feature, `orders_after_target`, which counts the orders of the **following three months**. It belongs to the future: we do not know it at prediction time. How can we spot it?


```text
            feature  AUC alone
          spend_12m      0.780
orders_after_target      0.760
         orders_12m      0.752
       recency_days      0.740
                age      0.717
```

The first idea is to look at the **quality of each feature taken alone** (univariate AUC). It fails here: the leaking feature reaches 0.760, **less** than the spend of the last 12 months (0.780), a perfectly legitimate feature. This leak is **insidious** because it is noisy: a number of future orders is random, and only the customers who will never come back systematically have zero. On the other hand, it **adds** information that the other features do not have: with it, boosting goes from 0.892 to 0.928, a gain of 0.036 that no business idea can explain.

So no automatic test replaces the **common-sense question** to ask of every feature: *on what date is this value known, compared with the date on which I want to predict?* For `orders_after_target`, the answer is "three months **later**", and the feature is excluded. The other warning signs are a gain that is "too good" after adding a single feature, an outsized importance for a feature whose name suggests an **outcome** ("after", "cancellation", "final balance"), and a performance that **collapses** in production (chapter 1, section 1.1). A feature that makes the model much better than the business would lead you to hope is suspicious before it is precious.

> ✅ **Key takeaways (creating and selecting).** Build features that express business ideas (ratios, rates, situation indicators, interactions); find thresholds on the training set; give a simple model what a flexible model discovers on its own. Encode cyclical features on a circle. Drop constant and redundant features, and **hunt down leakage**: a feature that is too good to be true is suspicious.

> 📒 **Practice.** Workbook, chapter 4: application 4.4 (creating RFM features and measuring what they bring), exercises 4.6 to 4.8.


## 4.3 Imbalanced classes: weighting and resampling

One fraudulent order in 120, one customer in seven who leaves, one machine failure in a thousand: the events that interest us most are almost always **rare**. Models, however, are built to minimize an **average** error over the data: when 99% of the rows belong to one class, they mostly learn to handle that one well. This section explains why the usual metric (accuracy) becomes misleading, what the remedies really do (weights, resampling), and why the **decision threshold** is often the most powerful and the most neglected lever.

### 4.3.1 Why accuracy misleads

Our file `transactions.csv` contains 60,000 online orders, 0.8% of which are frauds. After the usual split (70% for training, 30% for the test, stratified), the test set has 18,000 orders, 146 of them fraudulent.

Consider the **laziest possible model**: it answers "not a fraud" for every order. It is wrong on the 146 frauds and right on all the others, which gives an **accuracy** (share of correct answers) of $\frac{17{,}854}{18{,}000}\approx99.19\%$. A score that looks excellent, for a model that detects **no** fraud at all.


The confusion matrix makes the illusion visible. It crosses reality (in rows) with the decision of the model (in columns):

| | decision "not a fraud" | decision "fraud" |
|---|---|---|
| **really not a fraud** | true negatives (TN): 17,854 | false positives (FP): 0 |
| **really a fraud** | **false negatives (FN): 146** | true positives (TP): 0 |

Two measures describe better what matters when the rare class is the one we care about (they are detailed in 5.1). **Precision** answers "among the alerts, what share is right?", and **recall** answers "among the frauds, what share is detected?":

$$\text{precision}=\frac{\text{TP}}{\text{TP}+\text{FP}},\qquad \text{recall}=\frac{\text{TP}}{\text{TP}+\text{FN}}.$$

The lazy model has a recall of **0%**; its 99.19% accuracy says nothing about it. Hence an absolute rule: **with imbalanced classes, never judge on accuracy.**

#### Even the AUC can be falsely reassuring

Let us train a logistic regression on these data and measure two ranking scores. The **ROC-AUC** (Volume II, section 2.2) compares the rates of true and false positives at all thresholds. The **average precision** (PR-AUC, area under the precision-recall curve) measures instead the quality of the top of the ranking, where the alerts are.


The ROC-AUC is 0.921: the model ranks very well. But the PR-AUC is only 0.260 (a random ranking would give 0.008), and at a threshold of 0.5 the logistic regression detects only **10% of the frauds** (recall 0.103): out of 146 frauds, it finds 15 and lets 131 through. The ROC-AUC is **optimistic** when the positive class is rare: the 17,854 negatives weigh so much in the false positive rates that a small error on them looks negligible. The PR-AUC, which ignores the true negatives, is stricter and more informative.

> ✅ **Key takeaways.** Accuracy: to be avoided. ROC-AUC: informative but lenient. **PR-AUC, precision and recall**: the right tools when the rare class is the point. (Details and other metrics: section 5.1.)

### 4.3.2 Class weighting

The first idea is to **tell the model that the rare class counts more**. The loss of a logistic regression is the average log loss (Volume II, section 2.2):

$$L(\boldsymbol\beta)=-\frac1n\sum_{i=1}^n\Bigl[y_i\ln p_i+(1-y_i)\ln(1-p_i)\Bigr].$$

We **weight** it: an error on an example of class 1 costs $w$ times more than an error on an example of class 0.

$$L_w(\boldsymbol\beta)=-\frac1n\sum_{i=1}^n\Bigl[w\,y_i\ln p_i+(1-y_i)\ln(1-p_i)\Bigr].$$

This is equivalent to **copying each positive example $w$ times**. The option `class_weight="balanced"` chooses $w$ so that the two classes weigh the same in total, that is, $w=\frac{n_0}{n_1}$ (here $w\approx122.5$). In scikit-learn, it is a simple parameter of the model:

```python
from sklearn.linear_model import LogisticRegression

weighted_model = LogisticRegression(class_weight="balanced", max_iter=3000)      # w = n0 / n1 for the rare class
# you can also give the weights by hand: class_weight={0: 1, 1: 20}
```

#### What it changes, exactly

Consider the simplest case, with no input feature at all: a constant probability $p$ for everyone. If the proportion of positives is $\pi$, the average weighted loss is $-[\,w\pi\ln p+(1-\pi)\ln(1-p)\,]$. Differentiating with respect to $p$ and setting the derivative to zero,

$$\frac{w\pi}{p}-\frac{1-\pi}{1-p}=0\quad\Longrightarrow\quad\frac{p^\star}{1-p^\star}=w\,\frac{\pi}{1-\pi}.$$

The estimated probability therefore has its **odds multiplied by $w$**: the weighting has not made the model "smarter", it has **shifted its probabilities upwards**. For a well-specified logistic regression with several features, the same reasoning says that only the constant term changes, by $\ln w$, and that the other coefficients (hence the **ranking** of the orders) do not move. Let us check.


```text
weight w = n0/n1 = 122.5 | ln w = 4.808 | observed shift of the constant: 4.675
mean predicted probability: without weights 0.008 | with weights 0.2365 | true frequency 0.0081
at 0.5 with weights: precision 0.049, recall 0.863 (FP 2432, FN 20)
mean probability after correction: 0.0098
```

The findings confirm the theory. The weight is $w\approx122$, so $\ln w\approx4.81$; the constant of the model moved by $4.68$, very close to the predicted value. The mean probabilities go from 0.8% (the true frequency) to **23.7%**: they are **wrong**, inflated, as the calculation predicts. If we correct them by dividing the odds by $w$ ($p=\frac{p_w}{p_w+(1-p_w)\,w}$), the mean falls back to 1.0%, much closer to the true frequency (0.8%); the remaining gap comes from the fact that the model is not perfectly specified. The ROC-AUC stays practically that of the unweighted model (0.923 against 0.921) and the rank correlation between the two scores is 0.985: **overall, the ranking has hardly changed**.

So what is weighting for? For **moving the implicit threshold**. With a threshold of 0.5, the weighted model declares "fraud" as soon as the *inflated* probability exceeds 0.5, which corresponds to a much lower real probability. Recall goes from 0.103 to **0.863**: out of 146 frauds, it finds 126. But precision collapses to 0.049: it triggers 2,432 false alarms, against 9 before. We have gained 111 extra detections (from 15 to 126), at the price of about 2,400 more pointless checks. Is it a good deal? **That depends only on the costs** (4.3.5).

> ⚠️ **With weights, probabilities are no longer probabilities.** If you need reliable probabilities (to put a figure on a risk, to compute an expected gain), **correct them** as above or recalibrate them (section 5.2). If you only use the ranking, weighting changes the ROC-AUC very little, but it can alter the top of the ranking (here, the PR-AUC of the logistic regression goes from 0.260 to 0.187; table in 4.3.3).

For tree-based models, the mechanism is a little different: the weights change the importance of each example in the computation of impurities and gradients (chapter 2), so that the **models themselves** differ, not only their probabilities. On our data, boosting without correction gets a PR-AUC of 0.625 and weighted boosting 0.643: a difference too small, with 146 test frauds, to be told apart from chance (4.3.6).

### 4.3.3 Random resampling

The second family of remedies acts on the **data**: we rebalance the training sample before learning.

- **Undersampling** removes examples of the majority class at random. For instance, we keep 5 non-frauds for 1 fraud. Fast, but we **throw data away**: here, more than 95% of the normal orders.
- **Oversampling** copies examples of the minority class at random until the classes are equal. We lose nothing, but we duplicate: the model sees the same fraud dozens of times and may **memorize** it.

An example worked by hand: 1,000 orders including 10 frauds. Undersampling at 5 to 1 keeps the 10 frauds and 50 normal orders drawn at random, that is, 60 rows; oversampling to equality keeps the 990 normal orders and copies each of the 10 frauds 99 times, that is, 1,980 rows.


```text
          treatment  ROC-AUC  PR-AUC  precision at 0.5  recall at 0.5
               none    0.921   0.260             0.625          0.103
   balanced weights    0.923   0.187             0.049          0.863
  undersampling 5:1    0.921   0.220             0.119          0.534
random oversampling    0.923   0.187             0.049          0.863
```

Here random oversampling gives, to three decimals, the same results as the balanced weights (same AUC, same precision, same recall): the draw copies each fraud $w$ times **on average**, and copying each fraud $w$ times or weighting it by $w$ are, for a logistic regression, one and the same operation. Undersampling places the tradeoff elsewhere (precision 0.119, recall 0.534): we rebalanced to 5 to 1, not 1 to 1, so the shift of the probabilities is smaller. None of the three strategies improves the ROC-AUC (0.921 to 0.923): they **move the operating point**, they do not make the model better.

> ⚠️ **Resampling before splitting is a data leak.** If you oversample the complete table and **then** split it into training and validation (or run a cross-validation), the copies of the same fraud end up on both sides: the model is "tested" on examples it has already seen. The score becomes absurd. We measure it in 4.5. The rule: resampling only applies to the **training folds**, inside the pipeline.

### 4.3.4 The decision threshold: the forgotten lever

A classification model produces a **probability**; the **decision** ("fraud" or not) comes from a **threshold**: we declare "fraud" if the probability exceeds $s$. There is no reason why a threshold of 0.5 should be the right one: it is optimal only if both errors cost the same and if the probabilities are faithful. Varying $s$ moves the model along its **precision-recall curve**: a low threshold detects more frauds (high recall) but triggers more false alarms (low precision), a high threshold does the opposite.


![Precision-recall curves of three models on the 18,000 test orders: boosting clearly dominates the logistic regression, and weighting hardly moves the curve itself.](figures/ch04-precision-recall.png)

The figure says the essential. Boosting dominates the logistic regression over the **whole** range (for example, at a recall of 0.5, it keeps a far higher precision). And weighting the boosting model or not hardly changes the curve: the two curves more or less overlap. **A precision-recall curve is the map of all the possible tradeoffs; choosing a threshold means choosing a point on this map.**

Where should we stand? Not by looking at the test set (choosing the threshold on the test is, once again, a leak): we choose it on **out-of-fold predictions** of the training set, obtained by cross-validation, then we apply it to the test set.


With boosting, the threshold that maximizes F1 on the out-of-fold predictions is $s=0.42$; on the test set, it gives an F1 of 0.598 (precision 0.678, recall 0.534), against 0.601 at the 0.5 threshold (precision 0.710, recall 0.521). **No difference**: F1 gives the same weight to both errors and the probabilities of the boosting model are well calibrated, so the 0.5 threshold was already almost optimal for this criterion. Optimizing a threshold is only useful **for a criterion that matches the real use**; F1 is rarely that criterion. The next section starts from the costs.

### 4.3.5 The cost view

The best threshold is not the one that maximizes an abstract metric, it is the one that **minimizes what the errors cost**. Suppose that an undetected fraud costs on average $c_{FN}=100$ dollars (lost goods), and that a false alarm costs $c_{FP}=5$ dollars (manual check). For an order whose **true** probability of fraud is $p$:

- if we let it through, the expected cost is $p\times c_{FN}$;
- if we block it for checking, the expected cost is $(1-p)\times c_{FP}$.

We block when the second is smaller than the first:

$$p\,c_{FN}>(1-p)\,c_{FP}\quad\Longleftrightarrow\quad p>\frac{c_{FP}}{c_{FP}+c_{FN}}.$$

The **optimal threshold** depends only on the ratio of the costs: $s^\star=\frac{5}{105}\approx0.048$ here. A fraud costs twenty times more than a false alarm, so we must block as soon as the probability exceeds 4.8%. This formula assumes that the probabilities are **calibrated**: those of the unweighted boosting model roughly are, those of a weighted model are not (4.3.2).


```text
                                    decision rule  total cost on the test set ($)
                          threshold 0.5 (default)                            7155
                      theoretical threshold 0.048                            5575
threshold minimizing the out-of-fold cost (0.025)                            5420
                            no alert (lazy model)                           14600
weighted boosting, threshold 0.5: cost $4595; at the corrected equivalent threshold 0.86: $5365
cost of weighted boosting at 0.5 minus cost of boosting at the theoretical threshold, in dollars:
mean -1031, 95% interval [-2198, -37]
```

![Total cost of the decision errors on the 18,000 test orders as a function of the threshold, for boosting: the cost is lowest for low thresholds, well below 0.5.](figures/ch04-cost-threshold.png)

In code, applying a threshold is a simple comparison of the predicted probability:

```python
proba = gb.predict_proba(Xb)[:, 1]            # fraud probability of each test order
alert = proba >= 0.048                        # block as soon as the probability exceeds the threshold
print(alert.sum(), "orders blocked out of", len(alert))
```
<!--output-->
```text
231 orders blocked out of 18000
```

The table and the figure say three things. (1) The default threshold of 0.5 is **the most expensive** of the three thresholds in the table: \$7,155. (2) The theoretical threshold of 0.048 cuts the cost by 22% (\$5,575), and the threshold that minimizes the cost on the out-of-fold predictions (0.025) gives a similar result (\$5,420): with 146 frauds, the formula is enough, without hunting for the exact threshold. (3) Blocking nothing would cost \$14,600.

**Weighted** boosting, at its default threshold of 0.5, costs \$4,595: less than all the previous rows. This should not be seen as a miracle of weighting. The weights changed the **trees themselves**, not only the probabilities (4.3.2). And the advantage, \$1,031 on average, is measured with a wide margin (95% interval by bootstrap of the test set: from −\$2,198 to −\$37): it barely excludes zero, but the bootstrap only resamples the test set and **ignores the variability due to training**. With 146 frauds, remember above all the solid finding: **the default threshold is bad** as soon as the errors do not cost the same.

> 💡 **The role of weights, revisited.** Weighting the classes, resampling and moving the threshold are **three ways to get the same effect**: changing the tradeoff between false negatives and false positives. If you know your costs, the cleanest way is to **let the model learn faithful probabilities, then choose the threshold from the costs**. Weights and resampling are conveniences when the algorithm learns poorly from rare positives, not goals in themselves.

### 4.3.6 Comparing honestly: and moderate imbalance?

With 146 test frauds, any comparison of two strategies carries a **large uncertainty**. Let us measure it with a bootstrap of the test set (Volume I, section 3.3.5): we resample the 18,000 test orders 500 times, and observe the spread of the PR-AUC.


```text
boosting           mean 0.623  95% interval [0.543, 0.701]
weighted boosting  mean 0.642  95% interval [0.561, 0.716]
difference         mean 0.020  95% interval [-0.028, 0.072]
```

The intervals of the PR-AUC of boosting and weighted boosting **overlap widely**, and the interval of their difference contains zero. We have **no evidence** that weighting improves the ranking of the boosting model; only the shift in the decision threshold is real.

That leaves the case of **moderate imbalance**, that of customer churn (14%). Do the same strategies change anything there?


```text
            model  ROC-AUC  PR-AUC  precision at 0.5  recall at 0.5
         boosting    0.899   0.655             0.689          0.458
weighted boosting    0.899   0.663             0.504          0.717
```

With 14% of positives, the two models have almost the same ranking (similar ROC-AUC and PR-AUC); weighting mostly moves the precision-recall tradeoff at 0.5, as before. **An imbalance of this order calls for no special treatment**: a good model, reliable probabilities, and a threshold chosen according to the use (for example, contacting the 10% of customers most at risk, if that is what the customer service team can handle). The precautions of this section come into their own when the rare class falls below a few percent.

> ✅ **Key takeaways (imbalanced classes).** (1) Judge with precision, recall and PR-AUC, never with accuracy. (2) Class weights and resampling **shift the probabilities and the implicit threshold**; in general, they do not improve the ranking. (3) The **decision threshold** is chosen from the costs, on out-of-fold predictions, never on the test set. (4) Resample only inside the training folds. (5) With few test positives, **put a figure on the uncertainty** of your comparisons.

> 📒 **Practice.** Workbook, chapter 4: application 4.5 (comparing all the strategies on the frauds) and application 4.6 (choosing a threshold from the costs); exercises 4.9 to 4.11.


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


```text
selection BEFORE the cross-validation: mean AUC 0.831 (min 0.762, max 0.909)
selection INSIDE the cross-validation: mean AUC 0.510 (min 0.351, max 0.663)
```

![Distribution of the cross-validated AUC over 40 simulated datasets where the target is pure chance: selecting features before the validation gives a deceptively high AUC, selecting them inside the validation stays around 0.5.](figures/ch04-selection-bias.png)

The contrast is total. When we select first, **all** the simulated datasets give an AUC well above 0.5 (from 0.76 to 0.91, mean 0.83) for data with no information at all; when we select inside the validation, we honestly find chance level again (mean 0.51, from 0.35 to 0.66 depending on the dataset, which is also a reminder that a single AUC on 150 customers is very noisy). Why? Among 500 random features, there are always 20 that, **by luck**, resemble the target on these 150 customers; the selection chose them *by looking at the labels of all the customers, including those of the validation folds*. The validation fold is no longer untouched: the information about its labels was used to choose the columns.

> ⚠️ **Absolute rule.** Any operation that **looks at the target** (feature selection, choice of thresholds, target encoding, tuning) must be **inside** the validated pipeline, redone fold by fold. And once the final model is chosen, the test set must be used only **once**, at the end.

> ✅ **Key takeaways (selection).** Filter: fast, blind to interactions. Wrapper: faithful to the model, but expensive. Embedded: a good compromise. Prefer **permutation importance** to impurity importance. And put the selection **inside the pipeline**: otherwise the cross-validation is distorted.

> 📒 **Practice.** Workbook, chapter 4: application 4.7 (comparing filter, wrapper and embedded methods, and reproducing the selection trap); exercise 4.12.


## 4.5 ➕ Going further: SMOTE and its variants

> 🧭 **Optional section.** It presents the best-known resampling method for rare classes and, above all, shows on our data **when it is of no use**. You can skip it on a first reading.

Random oversampling (4.3.3) copies the rare examples. Its flaw is obvious: it makes **exact duplicates**, which the model can learn by heart. The idea of **SMOTE** (*Synthetic Minority Over-sampling TEchnique*, Chawla et al., 2002) is to create examples that are **new but plausible**, by **interpolating** between neighboring rare examples.

### 4.5.1 The idea: interpolating between neighbors

To make a synthetic example, SMOTE proceeds as follows:

1. choose at random an example of the rare class, $x$;
2. find its $k$ nearest neighbors **within the rare class** (by default $k=5$) and choose one of them at random, $x'$;
3. draw a number $\lambda$ at random between 0 and 1, and create the point $x_{\text{new}}=x+\lambda\,(x'-x)$, on the segment that joins $x$ to $x'$.

We repeat until we reach the desired balance. Here is an example worked by hand with a real fraud from our training set and its **nearest neighbor** among the frauds, described by two features (the amount and the age of the account in days):


```text
types of the two frauds (1 = new account, 2 = account takeover): [1, 1]
fraud 1: [72.4  2. ] | fraud 2: [77.4  1. ]
synthetic point for lambda = 0.4: [74.4  1.6]
```

The first fraud is an order of \$72.40 on an account that is 2 days old; its nearest neighbor among the frauds is an order of \$77.40 on a 1-day-old account (both are frauds of the same type, the "new account"). For $\lambda=0.4$, the synthetic point is $x_1+0.4\,(x_2-x_1)$, that is, an order of about \$74.40 on an account aged 1.6 days: a plausible "cousin" of the two frauds, located 40% of the way from the first to the second.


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


## Chapter 4 summary

You can now:

- **prepare the features according to the model**: encode a categorical feature (one-hot, ordinal, frequency, target), scale (standardization, min-max, robust, quantile) when the model compares distances or penalizes coefficients, correct skewness (logarithm, Box-Cox, Yeo-Johnson) when it really helps, and **know that trees do not need any of this scaling**;
- **use target encoding without leakage**: out-of-fold computation and smoothing, and why the naive computation turns noise into "signal" (AUC of 0.678 in training, 0.510 on the test set);
- **handle missing values** by understanding their mechanism (MCAR, MAR, MNAR, structural), add a **missingness indicator** when being missing is informative, and never impute before the split;
- **assemble a `Pipeline`** with `ColumnTransformer`, so that everything that is learned is learned on the training folds only;
- **build business features** (ratios, rates, RFM, situation indicators, interactions, cyclical features), **discover thresholds on the training set**, and understand that a simple model equipped with the right features can match a flexible one (AUC of 0.900 for the enriched logistic regression, the same as boosting);
- **spot data leakage** with the question "when is this value known?": no statistic detects it for certain;
- **deal with imbalanced classes**: never judge on accuracy, read precision, recall and PR-AUC, understand that **weights and resampling shift the probabilities and the threshold** without improving the ranking, and choose the **threshold from the costs** ($s^\star=\frac{c_{FP}}{c_{FP}+c_{FN}}$) on out-of-fold predictions;
- (optionally) **compare the selection methods** (filter, wrapper, embedded), prefer **permutation** importance, and **put the selection inside the cross-validation**; **use SMOTE and its variants** in a pipeline, knowing that it does not always improve things, and that applied before the validation it produces absurd scores.

The common thread of the chapter fits in one sentence: **what learns, learns on the training set, and only there**. Target encoding, imputation, scaling, choice of thresholds, feature selection, resampling: six ways to cheat inadvertently, which the `Pipeline` and cross-validation make impossible when they are used properly.

Chapter 5 takes up the question that concludes all modeling: **how do we judge a model, trust it and explain it?** Metrics suited to the problem, calibration of probabilities, interpretability (permutation importance, SHAP, LIME), then fairness and uncertainty.

> 📒 **Practice.** Workbook, chapter 4: applications 4.1 to 4.8 and exercises 4.1 to 4.14.


---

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


## 5.1 Metrics

A metric answers a precise question. Choosing the one that answers the **right** question, before comparing models, saves weeks of work in the wrong direction. This section follows a thread: we start from a model that outputs a **score** for each customer, we turn it into a **decision** (contact them or not) by choosing a threshold, then we measure the **value** of that decision.

### 5.1.1 What we measure: a score, a decision, a value

Three things are often confused, and each has its own measures.

- The **score** (or probability) that the model gives to each customer. We judge it with measures that do not depend on any threshold: the **AUC**, the **average precision**, the **log loss**, the **Brier score**.
- The **decision** obtained by comparing the score with a **threshold**: "contact if the risk exceeds $t$". We judge it with measures that depend on the threshold: accuracy, precision, recall, $F_1$…
- The **value** of that decision, in dollars: what the campaign brings in, once its costs are deducted. It is the only measure that matters to the owner, and the one that lets us choose the threshold.

> 💡 **Intuition.** A thermometer (the score) is not a diagnosis (the decision), and a diagnosis is not a successful treatment (the value). A good thermometer is necessary; it is never enough.

From here on, **the positive case is churn** (`churn_90d` = 1). We call a customer who leaves a *positive*, and a customer whom the model flags as risky an *alert*.


### 5.1.2 The confusion matrix and its derivatives

Let us fix a threshold. Each customer falls into one of the four cells of the table that crosses reality with prediction:

| | Predicted: stays | Predicted: leaves |
|---|---|---|
| **Actual: stays** | true negatives (TN) | false positives (FP), the *false alarms* |
| **Actual: leaves** | false negatives (FN), the *missed churners* | true positives (TP) |

**An example entirely by hand.** Out of 1,000 customers, 140 are going to leave. The model issues 120 alerts, 84 of which are correct. So TP = 84, FP = 120 − 84 = 36, FN = 140 − 84 = 56 and TN = 1,000 − 84 − 36 − 56 = 824. From these four numbers:

- the **accuracy** is the share of right answers: $\dfrac{TP+TN}{n}=\dfrac{84+824}{1000}=0.908$;
- the **precision** is the share of alerts that are correct: $\dfrac{TP}{TP+FP}=\dfrac{84}{120}=0.70$;
- the **recall** (or *sensitivity*, or true positive rate) is the share of churners detected: $\dfrac{TP}{TP+FN}=\dfrac{84}{140}=0.60$;
- the **specificity** is the share of staying customers rightly left in peace: $\dfrac{TN}{TN+FP}=\dfrac{824}{860}\approx0.958$; its complement, $1-$ specificity, is the **false alarm rate** (or false positive rate, FPR);
- the **$F_1$** is the **harmonic** mean of precision and recall: $F_1=\dfrac{2PR}{P+R}=\dfrac{2\times0.7\times0.6}{1.3}\approx0.646$.

The $F_1$ gives equal weight to precision and recall. If missing a churner costs more than a false alarm, we use its generalization, the **$F_\beta$**: $F_\beta=\dfrac{(1+\beta^2)\,PR}{\beta^2P+R}$. With $\beta=2$, recall is treated as twice as important as precision ($F_2\approx0.618$ here); with $\beta=0.5$, it is the reverse ($F_{0.5}\approx0.677$).

Finally, the **Matthews correlation coefficient** (MCC) sums up the four cells in a single number between $-1$ and $1$:
$$\text{MCC}=\dfrac{TP\cdot TN-FP\cdot FN}{\sqrt{(TP+FP)(TP+FN)(TN+FP)(TN+FN)}},$$
here $\dfrac{69{,}216-2{,}016}{\sqrt{120\cdot140\cdot860\cdot880}}\approx0.596$. It is the correlation between prediction and reality; it remains informative even when the classes are very imbalanced.

> ⚠️ **The accuracy trap.** Here, a model that always answered "nobody leaves" would have an accuracy of $860/1000=86\%$. Our model, at 90.8%, therefore does only about five points better, even though it detected 60% of the churners. When a class is rare, accuracy mostly rewards caution. Always compare it with that of the "always the majority class" model.

Now let us see these measures on the **actual** test set (2,400 customers, 337 of them churners), with boosting and the usual threshold of 0.5.


Here are the four cells:

| | Predicted: stays | Predicted: leaves |
|---|---:|---:|
| **Actual: stays** (2,063) | 1,996 | 67 |
| **Actual: leaves** (337) | 174 | 163 |

They give: accuracy 0.900 (against 0.860 for "nobody leaves"), precision 0.709, recall 0.484, specificity 0.968, $F_1=0.575$, $F_2=0.517$, $F_{0.5}=0.648$ and MCC = 0.533. The reading is crystal clear: when the model raises an alert, it is right seven times out of ten, but it lets more than half of the churners slip through.

```python
from sklearn.metrics import confusion_matrix, precision_score, recall_score, roc_auc_score

yhat = (p >= 0.5).astype(int)                     # p: probabilities predicted by boosting on the test set
print(confusion_matrix(yt, yhat))                 # rows: reality; columns: prediction
print(round(precision_score(yt, yhat), 3), round(recall_score(yt, yhat), 3), round(roc_auc_score(yt, p), 3))
```
<!--output-->
```text
[[1996   67]
 [ 174  163]]
0.709 0.484 0.897
```

These measures take one line each in `scikit-learn`. The hard part is **reading** them.

### 5.1.3 The threshold changes everything

There is nothing sacred about the 0.5 threshold: it is "natural" only if false alarms and missed churners cost the same. Let us see what becomes of the same model output at other thresholds:

| Threshold | Alerts | Precision | Recall | $F_1$ |
|---:|---:|---:|---:|---:|
| 0.1 | 692 | 0.399 | 0.819 | 0.536 |
| 0.2 | 460 | 0.517 | 0.706 | 0.597 |
| 0.3 | 350 | 0.603 | 0.626 | 0.614 |
| 0.5 | 230 | 0.709 | 0.484 | 0.575 |

When we lower the threshold, we flag more customers: **recall goes up** (we detect more churners) but **precision goes down** (more false alarms). It is a **tradeoff**, not a setting to optimize once and for all. The $F_1$ peaks around 0.3, but this "maximum" says nothing about what really matters to the shop; we will come back to it in 5.1.7 when we turn to costs.

> 💡 **What to remember about the threshold.** The same model can be a cautious detector (precision 71%, recall 48%) or a broad one (precision 40%, recall 82%). Comparing two models at an arbitrary threshold mixes up the quality of the score and the choice of the threshold. To judge the **score** alone, we need measures that sweep through all the thresholds.

### 5.1.4 The ROC curve and the AUC

The **ROC curve** (*Receiver Operating Characteristic*) sweeps through every possible threshold. For each threshold $t$, it places a point whose x-coordinate is the false alarm rate $\mathrm{FPR}(t)$ and whose y-coordinate is the recall $\mathrm{TPR}(t)$. A very high threshold flags nobody: we are at $(0,0)$. A zero threshold flags everybody: we are at $(1,1)$. In between, the closer the curve gets to the top left corner $(0,1)$, the better the score; the diagonal corresponds to chance.


![ROC curves (left) and precision-recall curves (right) of the three models on the test set. Boosting dominates, but the gap is much easier to see on the precision-recall curve.](figures/ch05-roc-pr.png)

**The area under the ROC curve** (AUC) sums up the curve in a number between 0.5 (chance) and 1 (perfect ranking). It has a remarkable probabilistic interpretation.

> 📐 **Proof: the AUC is a probability.** Let $S^+$ be the score of a churner drawn at random and $S^-$ that of a staying customer drawn at random, independently. For a threshold $t$, $\mathrm{TPR}(t)=P(S^+>t)$ and $\mathrm{FPR}(t)=P(S^->t)$. As $t$ runs from the largest value to the smallest, $\mathrm{FPR}$ increases from $0$ to $1$, and its "speed" is the density $f^-$ of $S^-$: $d\,\mathrm{FPR}=-f^-(t)\,dt$. So
> $$\mathrm{AUC}=\int \mathrm{TPR}\;d\mathrm{FPR}=\int_{-\infty}^{+\infty}P(S^+>t)\,f^-(t)\,dt=P(S^+>S^-),$$
> where the last equality is the law of total probability, conditioning on the value $S^-=t$. (When two scores are tied, we count half a pair.) $\blacksquare$

**The AUC is therefore the probability that a customer who leaves has a higher score than a customer who stays.** An AUC of 0.90 means: if you take a churner and a staying customer at random, the model puts them in the right order nine times out of ten. On our test set, there are $337\times2{,}063=695{,}231$ (churner, stayer) pairs; comparing them one by one, we find exactly the same value as the AUC calculation: **0.8971**.

This is the same thing as the **$U$ statistic of the Mann-Whitney test** (volume I, section 3.7.2): $\mathrm{AUC}=U/(n^+n^-)$. Testing whether two models have the same AUC means comparing ranks.

> ⚠️ **The AUC says nothing about calibration or the threshold.** Two scores that rank the customers in the same order have exactly the same AUC, even if one announces 1% and the other 90% for the same customer. The AUC measures the **ranking**, not the accuracy of the probabilities (see 5.2).

### 5.1.5 Precision-recall: what the ROC curve does not see

The right-hand curve of the figure plots **precision against recall**. Its summary is the **average precision** (AP): $\mathrm{AP}=\sum_n(R_n-R_{n-1})P_n$, the mean of the precisions reached at each newly detected churner. "Chance" is not a diagonal here: it is a horizontal line at the height of the **prevalence** (14% here).

Why two curves? Because they do not react in the same way when positives are rare. The ROC curve compares **rates** computed separately among the positives and among the negatives; precision mixes the two populations: its value depends on the **number of negatives**. An experiment shows it well. Let us multiply (with a weight) the number of staying customers by 10, without changing the scores: the prevalence falls from 14% to 1.6%.

| | Before | After (negatives × 10) |
|---|---:|---:|
| Prevalence | 0.140 | 0.016 |
| **AUC** | 0.8971 | **0.8971** |
| **Average precision** | 0.6496 | **0.2343** |

The AUC did not move by a thousandth; the average precision collapsed. And rightly so: with 10 times more staying customers, an alert is much more likely to be a false alarm. The ROC curve calls this model "as good as before" because it looks at the ranking; the precision-recall curve describes what you will live with in practice, namely a mountain of false alarms.

> 💡 **Rule of thumb.** When positives are rare (fraud at 1%, churn at 5%…) and they are the ones you care about, **look at the precision-recall curve**. The AUC remains handy for comparing rankings, but it can stay high (0.95!) for a model whose alerts are 90% false.

### 5.1.6 Judging the probabilities: log loss and Brier score

The previous measures look only at the **order** of the scores. If we want to use the probability itself (to compute an expected cost, for example), we need a measure that judges its **accuracy**. Two are standard. For $n$ customers with predicted probabilities $\hat p_i$ and outcomes $y_i\in\{0,1\}$:

$$\text{log loss}=-\frac1n\sum_i\bigl[y_i\ln\hat p_i+(1-y_i)\ln(1-\hat p_i)\bigr],$$

$$\text{Brier}=\frac1n\sum_i(\hat p_i-y_i)^2.$$

The log loss is the **negative log-likelihood** (averaged per customer): it is what logistic regression minimizes (volume II, section 2.2). It punishes very hard a model that announces "1%" for an event that does happen. The Brier score is the mean squared error of the probabilities: gentler, but more robust.

Both measures are **proper scoring rules**: in expectation, they are minimized by announcing the **true** probability. For the Brier score, this is immediate. If the true probability of churn, for a type of customer, is $q$, and we announce $p$, then $E[(p-Y)^2]=(p-q)^2+q(1-q)$: the first term vanishes exactly when $p=q$, and the second is the irreducible share of uncertainty. There is no way to "cheat" by exaggerating or by playing things down.

We need a reference point. The constant model, which announces 14% to everyone, has a Brier score of $0.14\times0.86\approx0.1207$ and a log loss of 0.4057. Our boosting model gets 0.0758 and 0.2548, a **37% gain on the Brier score** (the "skill score" $1-0.0758/0.1207$). Logistic regression is at 0.0872 and 0.2886: better than chance, not as good as the forest (0.0808; 0.2687) or boosting. The order is the same as with the AUC, but this is not a rule: in 5.2 we will see models with a good AUC and a bad Brier score.

### 5.1.7 Choosing the threshold from the costs

Here at last is a way to choose a threshold that means something. The owner wants to make a retention offer to at-risk customers. Each contact costs \$5. A contacted customer who was about to leave is "saved" with a probability of 40%, and a saved customer is worth \$60 of future margin. For a customer whose probability of churn is $p$, the **expected net gain** of a contact is

$$g(p)=p\times0.4\times60-5=24\,p-5.$$

> 📐 **The optimal threshold.** We should contact the customer if and only if $g(p)>0$, that is, if $p>\dfrac{5}{24}\approx0.208$. More generally, with a contact cost $c$, a probability of success $s$ and a value $V$, the optimal threshold is $t^\star=\dfrac{c}{sV}$. It depends only on the economics of the problem, not on the model. (In the classical form of "misclassification costs", $t^\star=\dfrac{C_{FP}}{C_{FP}+C_{FN}}$.)

This formula assumes that $p$ is a **true** probability: we therefore need a calibrated model (section 5.2). Let us check it on the test set, by counting the net gain achieved at each threshold:


| Threshold | Customers contacted | Net gain |
|---:|---:|---:|
| 0.10 | 692 | \$3,164 |
| 0.20 | 460 | \$3,412 |
| 0.208 (theoretical) | 446 | \$3,386 |
| 0.30 | 350 | \$3,314 |
| 0.50 (usual) | 230 | \$2,762 |
| contact everyone | 2,400 | −\$3,912 |

![Net gain of the campaign as a function of the threshold. The observed maximum is reached around 0.18; the curve is flat between 0.15 and 0.30.](figures/ch05-cost-threshold.png)

The message is threefold. First, **the 0.5 threshold leaves about \$700 on the table** (\$2,762 against \$3,473 at the best threshold of the grid, 0.18). Next, the theoretical threshold (0.208) gives \$3,386, that is, \$87 less than the observed maximum: the curve is flat around the optimum, and the exact optimum on a set of 2,400 customers is noisy. Finally, **contacting everyone loses money**: that is what a campaign without a model does in practice.

> ⚠️ **The gain measured on the test set is there to illustrate, not to choose.** To choose the threshold in a real project, use the **calibration** set (or cross-validation), then measure one last time on the test set.

### 5.1.8 Gain and lift: the marketing view

A campaign often has no threshold: it has a **budget** ("we can contact 20% of the customers"). We then rank the customers by decreasing score, cut them into tenths (deciles), and look at where the churners are.


| Decile | Customers | Churners | Churn rate | Lift | Cumulative share of churners |
|---:|---:|---:|---:|---:|---:|
| 1 | 240 | 168 | 70.0% | 4.99 | 49.9% |
| 2 | 240 | 76 | 31.7% | 2.26 | 72.4% |
| 3 | 240 | 36 | 15.0% | 1.07 | 83.1% |
| 4 | 240 | 27 | 11.2% | 0.80 | 91.1% |
| 5 | 240 | 10 | 4.2% | 0.30 | 94.1% |
| 6 | 240 | 11 | 4.6% | 0.33 | 97.3% |
| 7 | 240 | 6 | 2.5% | 0.18 | 99.1% |
| 8 | 240 | 1 | 0.4% | 0.03 | 99.4% |
| 9 | 240 | 2 | 0.8% | 0.06 | 100.0% |
| 10 | 240 | 0 | 0.0% | 0.00 | 100.0% |

The **lift** of a decile is its churn rate divided by the average rate (14%): the first decile is "worth" 4.99 times a random draw. The last column gives the **gain curve**: **by contacting only 20% of the customers, we reach 72% of the churners**. There is no churner at all in the last decile: the model is good at spotting the customers who will not leave, so we can avoid bothering them.

![Gain curve: share of churners reached as a function of the share of customers contacted, ranked by score. The diagonal is random targeting.](figures/ch05-gain.png)

> 💡 **What is this view good for?** It speaks the language of budgets: "for 20% of the effort, 72% of the result". It needs no threshold, and it compares directly with a random draw, which makes it readable by non-specialists.

### 5.1.9 More than two classes

When the target has more than two categories, we keep the confusion matrix (one row per actual class), and we **average** the metrics by class in one of three ways:

- the **macro** average computes the metric for each class, then takes a plain mean: every class weighs the same;
- the **micro** average adds up all the TP, FP and FN before computing: every *customer* weighs the same (for a problem with a single label per customer, the micro $F_1$ equals the accuracy);
- the **weighted** average is a mean over the classes, with weights proportional to the class sizes.

As an illustration, let us try to recognize which **segment** a customer belongs to (4 simulated latent segments, with shares of 39, 29, 20 and 12%) from their behavior. This is only a demonstration: everywhere else, this segment is never used as an input.

| Actual segment \ predicted | 0 | 1 | 2 | 3 | Recall |
|---|---:|---:|---:|---:|---:|
| 0 (936 customers) | 873 | 44 | 0 | 19 | 0.933 |
| 1 (703) | 30 | 655 | 5 | 13 | 0.932 |
| 2 (479) | 0 | 1 | 478 | 0 | 0.998 |
| 3 (282) | 31 | 7 | 0 | 244 | 0.865 |

The accuracy is 0.9375, the micro $F_1$ is equal to it (0.9375), the weighted $F_1$ is 0.9374 and the **macro** $F_1$ 0.9328. The macro value is the lowest because it gives as much weight to the smallest class (the "big spenders", 12% of the customers, recall 0.865) as to the largest. **If a rare class is precisely the one you care about, look at the macro average, or at the recall by class.**

### 5.1.10 Regression: choosing your loss

For a numerical target, the metrics measure the gap between the predicted value $\hat y_i$ and the actual value $y_i$. Let us take the **spend over the following six months** (in dollars). It is hard to predict: 36% of the customers in the test set spend nothing, and the rest have a very spread-out distribution (over the whole test set, the mean is \$83.2 and the standard deviation \$125.7).

| Measure | Formula | Remark |
|---|---|---|
| **MAE** (mean absolute error) | $\frac1n\sum\lvert y_i-\hat y_i\rvert$ | in dollars; robust to extreme values; targets the **median** |
| **RMSE** (root mean squared error) | $\sqrt{\frac1n\sum(y_i-\hat y_i)^2}$ | in dollars; punishes large errors; targets the **mean** |
| **$R^2$** | $1-\frac{\sum(y_i-\hat y_i)^2}{\sum(y_i-\bar y)^2}$ | share of variance explained relative to the mean |
| **MAPE** | $\frac1n\sum\frac{\lvert y_i-\hat y_i\rvert}{\lvert y_i\rvert}$ | relative error; **undefined if $y_i=0$**, asymmetric |
| **Pinball loss** | $\max\bigl(\tau(y-q),\,(\tau-1)(y-q)\bigr)$ | judges a **quantile** $q$ of level $\tau$ |

A gradient boosting model trained to minimize the squared error gets **MAE = \$59.2, RMSE = \$98.6 and $R^2=0.385$** on the test set. To know whether this is good, we need baselines: predicting the training mean for everyone gives MAE = \$83.5 and RMSE = \$125.7; predicting the median (\$41.9) gives MAE = \$75.1. The model therefore reduces the absolute error by 29% compared with the mean. We can check that the $R^2$ is consistent: $1-(98.6/125.7)^2\approx0.385$.

> 💡 **MAE and RMSE do not measure the same thing.** The RMSE is always greater than or equal to the MAE, and the gap between the two tells you whether the errors are even or concentrated. Here, the largest 1% of errors account for **35%** of the squared error but only **10%** of the absolute error. If a few badly predicted big customers are what is at stake, the RMSE is the right judge; if you want to judge the "typical" customer, it is the MAE.

**The MAPE trap.** It is computed by dividing by the actual value: impossible for the 860 customers of the test set whose spend is zero. Restricting ourselves to positive spends, we find 60%, a number that depends a lot on how small amounts are handled. As for the sMAPE (which divides by the mean of $\lvert y\rvert$ and $\lvert\hat y\rvert$), it is 1.07 here, because every positive prediction for a zero spend gives an error of 200%. **On a target that contains zeros, avoid relative errors.**

**Predicting a quantile.** Sometimes we do not want a central value but a "high" one: *which spend will be exceeded in only 10% of cases?* (to size a stock, for example). We then train the model with the **pinball loss** of level $\tau=0.9$, which penalizes underestimating more than overestimating. The quantile model gets a pinball loss of 17.2, against 29.0 for the mean model used as a quantile predictor. But we must check its **coverage**: only 85.8% of the customers spend less than the announced quantile, not 90%. (The mean model covers 61.2% of them.) An estimated quantile comes with no guarantee: in 5.5, we will repair it.

> ✅ **Key takeaways**
> - Always compare accuracy with that of the "majority class" model; with rare classes, prefer recall, precision, $F_\beta$ and MCC.
> - The **AUC** is the probability that a positive scores higher than a negative (the Mann-Whitney statistic): it measures the ranking, not the accuracy of the probabilities, and it does not see the prevalence.
> - With rare positives, the **precision-recall curve** and the AP tell you what the AUC hides.
> - The **log loss** and the **Brier score** judge the probabilities; they are proper scoring rules.
> - The threshold follows from the **costs**: $t^\star=c/(sV)$ for a campaign, provided the probabilities are calibrated.
> - The **lift** and the gain curve speak the language of budgets.
> - In regression, **MAE** (median) and **RMSE** (mean) answer different questions; avoid the MAPE when there are zeros; the **pinball** loss judges a quantile.

> 📒 **Practice.** Workbook, chapter 5: applications 5.1 to 5.4, exercises 5.1 to 5.6.


## 5.2 Calibration

A probability is useful only if we can take it at its word. When the owner reads "30%" on a customer's record, she derives an expected cost, a threshold, a priority from it. If this "30%" is really "55%", everything that follows is wrong, even if the ranking of the customers is perfect. This section teaches you to **check** that the probabilities are right, to understand why they are not always so, and to **repair** them.

### 5.2.1 What is a "right" probability?

A model is **calibrated** if, among all the customers to whom it gives a probability $p$, a proportion $p$ actually experience the event:
$$P(Y=1\mid \hat p=p)=p\quad\text{for all } p.$$
This property is distinct from **discrimination** (the ability to rank well, measured by the AUC). A score can rank perfectly and be very badly calibrated: if you divide all the probabilities of a perfectly calibrated model by two, the order stays the same (the AUC does not move), but none of the probabilities is right any more.

**An example by hand.** Twenty customers: ten receive the probability $0.10$ and two of them leave (observed rate $0.20$); the other ten receive $0.60$ and five leave (observed rate $0.50$). The model is too optimistic in the first group (it announces 10%, the reality is 20%) and too pessimistic in the second (60% announced, 50% observed).

We sum this up with the **reliability diagram**: we group the customers into bins of similar probabilities (here, bins of equal size) and plot, for each bin, the **observed rate** against the **mean predicted probability**. A calibrated model follows the diagonal. The **expected calibration error** (ECE) is the mean gap to the diagonal, weighted by the size $n_b$ of each bin $b$:
$$\mathrm{ECE}=\sum_{b}\frac{n_b}{n}\,\bigl|\,\bar p_b-\bar y_b\,\bigr|.$$
In our example, $\mathrm{ECE}=\tfrac12\times0.10+\tfrac12\times0.10=0.10$.

> ⚠️ **The ECE is noisy.** With 10 bins of 240 customers, the observed rate of a bin where the risk is 14% naturally fluctuates by $\sqrt{0.14\times0.86/240}\approx0.022$. An ECE of 0.01 or 0.02 is therefore **indistinguishable from perfect calibration** on this dataset. The ECE also depends on how the bins are cut. Read it with the diagram, never alone.


### 5.2.2 Who is well calibrated, and who is not?

Let us compare five models on the test set: the three of the chapter, plus two models "damaged" on purpose: an **overfitted boosting** model (300 iterations, learning rate 0.3, trees with 63 leaves) and a **logistic regression with class weights** (`class_weight="balanced"`, which gives as much weight to the 14% of churners as to the 86% of customers who stay).

| Model | AUC | Brier | Log loss | ECE | Mean probability |
|---|---:|---:|---:|---:|---:|
| Logistic regression | 0.859 | 0.0872 | 0.2886 | 0.012 | 0.136 |
| Random forest | 0.888 | 0.0808 | 0.2687 | 0.031 | 0.139 |
| Boosting (default settings) | 0.897 | 0.0758 | 0.2548 | 0.014 | 0.128 |
| Overfitted boosting | 0.876 | 0.1010 | 0.7143 | 0.098 | 0.094 |
| Weighted logistic | 0.857 | 0.1542 | 0.4588 | 0.209 | 0.349 |

(The observed prevalence on the test set is 0.140.)


![Reliability diagrams of the five models on the test set (bins of equal size), and distribution of the probabilities of two of them. A calibrated model follows the diagonal.](figures/ch05-reliability.png)

Each model tells a different story.

**Logistic regression is calibrated by construction.** It maximizes the likelihood, and so sets to zero the derivative of the log-likelihood with respect to the intercept: $\sum_i(y_i-\hat p_i)=0$. The sum of the predicted probabilities on the training set equals the number of churners: on average, the model is right (mean probability 0.136 for a prevalence of 0.140). When the model is correctly specified, it is also right at every level. And even when it is not, the calibration usually remains very decent.

**The forest is too cautious at the extremes.** It averages the proportions observed in the leaves of its trees, with at least 5 customers per leaf: its probabilities are pulled towards the middle. In the bin of the riskiest customers, it announces **54%** for an observed rate of **68%**; in the least risky bin, it announces 0.3% for 0.4%. It is an *underconfident* model (ECE 0.031, the worst of the three "healthy" models).

**Default boosting is well calibrated** (ECE 0.014, log loss 0.255): it optimizes the log loss, with a small learning rate, and stops before overfitting. But the **overfitted boosting** model is the opposite of the forest: it is *overconfident*. Its probabilities stick to 0 or to 1 (eight bins out of ten have a mean predicted probability below 0.001), and the riskiest bin receives **89%** for an observed rate of **63%**. Its log loss is 0.714, nearly three times that of the properly tuned model. Remember that boosting is well calibrated only if you do not let it train too long.

**The weighted logistic model ranks as well as the ordinary one (AUC 0.857 against 0.859), but its probabilities are wrong:** it announces 35% of churners on average when there are 14%. Class weights shift the apparent prevalence. We come back to this in 5.2.6.

> 💡 **What this table shows.** AUC and calibration are two separate things. The weighted logistic model has almost the same AUC as the ordinary one, and a Brier score almost twice as bad (0.154 against 0.087). Do not choose a model on its AUC alone if you intend to use its probabilities.

> 🧭 **What about the other models?** SVMs produce scores that are distances to a boundary, not probabilities (section 2.5); k-nearest neighbors announce proportions of neighbors, pulled towards the extremes when $k$ is small; naive Bayes is often overconfident, because assuming that the features are independent counts the same information several times. In every case, **check**.

### 5.2.3 Repairing: Platt scaling

If the calibration defect is a regular distortion of the probabilities, we can correct it afterwards by **recalibration**: we learn a function $g$ such that $g(\hat s)$ is calibrated, where $\hat s$ is the score of the model. The first method is **Platt scaling**: we assume that the log-odds of the true probability are an affine function of the log-odds of the score,
$$P(Y=1\mid \hat s)=\sigma\bigl(a\cdot\operatorname{logit}(\hat s)+b\bigr),\qquad \sigma(z)=\frac1{1+e^{-z}}.$$
Two parameters $(a,b)$, estimated by maximum likelihood: it is a **logistic regression with one feature** (the logit of the score), fitted on the **calibration** set, which was not used to train the model.

The parameters can be interpreted. A **slope $a>1$** stretches the probabilities towards the extremes (it corrects an underconfident model); a slope **$a<1$** squeezes them towards the center (it corrects an overconfident model); the **intercept $b$** shifts the overall level. On our three damaged models:

| Model | Slope $a$ | Intercept $b$ | Reading |
|---|---:|---:|---|
| Forest | 1.42 | 0.55 | stretches: the model was underconfident |
| Overfitted boosting | 0.28 | −0.19 | squeezes strongly: it was overconfident |
| Weighted logistic | 1.06 | −1.79 | almost no change of shape, but a large shift in level |

### 5.2.4 Repairing: isotonic regression

Platt scaling assumes a precise shape (a sigmoid). **Isotonic regression** assumes none, except that the true probability is an **increasing** function of the score. By least squares, it fits the increasing step function closest to the outcomes observed on the calibration set (with the classical "pool adjacent violators" algorithm: neighboring steps that violate the order are merged). It is therefore more flexible, but it needs **more data** (count on at least a few thousand examples), and it produces plateaus: several customers receive exactly the same probability.

Here is the effect of both methods on the three damaged models, fitted on the 2,400 customers of the calibration set and evaluated on the test set:


| Model | Method | Brier | Log loss | ECE |
|---|---|---:|---:|---:|
| Forest | raw | 0.0808 | 0.2687 | 0.031 |
| | Platt | 0.0785 | 0.2629 | 0.009 |
| | isotonic | 0.0780 | 0.2741 | 0.014 |
| Overfitted boosting | raw | 0.1010 | 0.7143 | 0.098 |
| | Platt | 0.0842 | 0.2911 | 0.042 |
| | isotonic | 0.0821 | 0.2734 | 0.012 |
| Weighted logistic | raw | 0.1542 | 0.4588 | 0.209 |
| | Platt | 0.0881 | 0.2906 | 0.014 |
| | isotonic | 0.0887 | 0.3129 | 0.019 |

![Reliability diagrams before (red) and after recalibration by Platt scaling (blue) or isotonic regression (green), on the test set.](figures/ch05-recalibration.png)

Recalibration is spectacular for the two most damaged models: the Brier score of the weighted logistic model goes from 0.154 to 0.088, almost that of the ordinary logistic model (0.087), and that of the overfitted boosting model from 0.101 to 0.082. For the forest, which was already almost calibrated, the gain is modest but real.

Two nuances. **Platt scaling is more stable with little data** (only two parameters) but can only correct S-shaped distortions; here, on the overfitted boosting model, it leaves an ECE of 0.042 that the isotonic method brings down to 0.012. **Isotonic regression, being more flexible, can lose on the log loss**: on the forest, it goes from 0.2687 to 0.2741, because its plateaus produce probabilities close to 0 for customers whose risk is not zero. The Brier score, more tolerant, improves in both cases.

### 5.2.5 Calibrating without cheating

Recalibration is **one more model**, and it can overfit too. Three rules.

1. **Calibrate on data that neither the model nor you have used for training.** Calibrating on the training set means correcting a model for data it already knows by heart, and so correcting nothing.
2. **Do not touch the test set before the end.** It is there to *measure* calibration, not to obtain it.
3. **If data are scarce**, use **cross-validation**: for each fold, fit the model on the others and calibrate on that fold. `CalibratedClassifierCV` does this automatically.

```python
from sklearn.calibration import CalibratedClassifierCV

forest = RandomForestClassifier(150, min_samples_leaf=5, random_state=0)
calibrated_forest = CalibratedClassifierCV(forest, method="isotonic", cv=3).fit(Xtr, ytr)   # 3 folds: each one calibrates the model fitted on the other two
p_cal = calibrated_forest.predict_proba(Xte)[:, 1]
print("Brier:", round(M.brier_score_loss(yte, p_cal), 4), "| ECE:", round(ece(yte.to_numpy(), p_cal), 4), "| AUC:", round(M.roc_auc_score(yte, p_cal), 4))
```
<!--output-->
```text
Brier: 0.0782 | ECE: 0.0089 | AUC: 0.8888
```

On the forest, cross-validated calibration gives a Brier score of 0.0782 and an ECE of 0.009, against 0.0808 and 0.031 before. The AUC is almost unchanged (0.8888 against 0.8881): each recalibration is an increasing function of the scores, so it preserves the order, except for the ties that a step function can create (and here we also average three models, each fitted on two folds, instead of using a single one).

> ⚠️ **Recalibrate after any change.** A calibration depends on the population: if tomorrow's customers differ from yesterday's (new campaign, new channel), the probabilities drift. A production dashboard must include a reliability diagram computed on recent data.

### 5.2.6 Class weights and resampling: a prevalence shift

Chapter 4 (section 4.3) presents remedies for class imbalance: **weighting** the rare examples, or **resampling** (oversampling the rare ones, undersampling the frequent ones). They often improve recall, but they shift the prevalence that the model "sees", and therefore its probabilities. Fortunately, the shift can be **corrected exactly**.

> 📐 **Correcting a prevalence shift.** By Bayes' theorem (volume I, section 2.1.6), the *posterior* odds are the *prior* odds multiplied by a likelihood ratio that depends only on the features: $\dfrac{P(Y=1\mid x)}{P(Y=0\mid x)}=\dfrac{\pi}{1-\pi}\times\mathrm{LR}(x)$, where $\pi$ is the prevalence. A model trained as if the prevalence were $\pi'$ (with `class_weight="balanced"`, we have $\pi'=\tfrac12$) learns $\dfrac{\pi'}{1-\pi'}\times\mathrm{LR}(x)$: the same $\mathrm{LR}(x)$, but another prior. We therefore recover the true odds by multiplying them by $\dfrac{\pi/(1-\pi)}{\pi'/(1-\pi')}$.

With $\pi=0.1404$ (training prevalence) and $\pi'=\tfrac12$, the factor is $0.1404/0.8596\approx0.163$. Applied to the weighted logistic model, the correction brings the mean probability from **0.349 to 0.135** (the test prevalence is 0.140), the Brier score from **0.1542 to 0.0881** and the ECE from **0.209 to 0.015**, **without any calibration set** and without changing the AUC. This explains the intercept found by Platt scaling in 5.2.3: $b=-1.79$, very close to $\ln(0.163)=-1.81$. **Platt scaling finds the prevalence shift all by itself.**

> 💡 **When should you correct?** If you use only the **ranking** (targeting the riskiest 20%, or computing an AUC), the shift does not matter: the order is preserved. If you use the **probability** (computing a threshold from the costs as in 5.1.7, estimating an expected number of churners), you must correct or recalibrate. The same reasoning holds after oversampling or undersampling (section 4.3 and ➕ 4.5): the apparent prevalence is that of the rebalanced sample.

> ✅ **Key takeaways**
> - A model is **calibrated** if $P(Y=1\mid\hat p=p)=p$. Calibration is distinct from discrimination (AUC).
> - The **reliability diagram** reveals it; the **ECE** sums it up but is noisy (≈ ±0.02 with 240 customers per bin).
> - Logistic regression is calibrated by construction; forests are underconfident; boosting trained too long is overconfident; class weights shift the prevalence.
> - **Platt scaling** (two parameters, a sigmoid) and **isotonic regression** (an increasing step function, more data) recalibrate on a **separate** set.
> - A prevalence shift can be corrected exactly: odds × $\frac{\pi/(1-\pi)}{\pi'/(1-\pi')}$.
> - A recalibration must be **monitored**: it depends on the population.

> 📒 **Practice.** Workbook, chapter 5: application 5.5, exercises 5.7 and 5.8.


## 5.3 Interpretability

A boosting model with 150 trees has no "formula" that anyone can read. Yet we must be able to answer simple questions: *which features matter? Why is this customer flagged? Has the model learned something reasonable, or a mistake?* This section presents the standard tools, from the simplest to the best founded, and above all their **limits**.

### 5.3.1 Explaining what, and to whom?

An "explanation" can answer several questions, which must be told apart.

- **Global or local.** A *global* explanation describes the general behavior of the model ("recency is the most decisive feature"). A *local* explanation describes **one** prediction ("this customer is flagged at 92% mainly because their last order was more than a year ago").
- **Intrinsic or post hoc.** Some models are *interpretable by construction*: a logistic regression (each coefficient is an effect on the odds, volume II, section 2.2), a shallow tree (section 2.2). For the others, we apply methods after the fact that query the model like a black box.
- **For whom?** The owner wants a sentence; the data scientist wants a diagnosis; the auditor wants traceability. The useful explanation depends on the use.

Throughout this section, the model being explained is a **LightGBM gradient boosting** model with 150 trees (AUC of 0.902 and Brier score of 0.0744 on the test set), trained on the 7,200 training customers.

> ⚠️ **An explanation explains the model, not the world.** If the model says "customers under 28 leave more often", the explanation will show it faithfully. It does not say that *age causes churn*: it says that *the model uses age*. Confusing the two is the most common mistake (see 5.3.7).


### 5.3.2 Permutation importance

The idea is disarmingly simple: **if a feature is useful, destroying its information must damage the model**. We measure the performance on the test set (here the AUC), then we **shuffle at random** the values of a single feature (which breaks its link with the target and with the other features) and measure again. The **drop in performance** is the importance of that feature. We repeat the shuffle several times (here 5) to get a standard deviation.

| Feature | AUC drop | Standard deviation |
|---|---:|---:|
| `age` | 0.0655 | 0.0049 |
| `recency_days` | 0.0612 | 0.0073 |
| `average_satisfaction` | 0.0409 | 0.0029 |
| `spend_12m` | 0.0403 | 0.0047 |
| `promo_share` | 0.0200 | 0.0022 |
| `loyalty_program` | 0.0088 | 0.0034 |
| `orders_12m` | 0.0072 | 0.0013 |

Seven features dominate; the other 40 (including the 20 cities) weigh less than 0.003 each. This is consistent with what was programmed: age (through a U-shaped effect), recency, satisfaction, spend and the share of purchases made on promotion play a central role in churn.

The method has two advantages: it works with **any model**, and it measures the effect on **performance** (which is what matters), not on the internal structure. It also has two serious limits.

> ⚠️ **Correlated features share the importance.** If two features carry the same information, shuffling one leaves the other to compensate: neither looks important, although their information is. An experiment: we add to the dataset a *noisy* copy of `recency_days` (correlation of about 0.99, noise with a standard deviation of 15 days). Recency alone was worth 0.0612 of AUC; with the copy, the importance is split between the two features (0.0189 for the original and 0.0126 for the copy, 0.0315 in total, half of the initial importance), while the AUC of the model is practically unchanged. Neither seems crucial, and yet their information is. **Never conclude "this feature is useless" from a low importance when there are similar features around.**

> ⚠️ **Importance is not an effect.** Importance says "the model loses 0.06 of AUC without recency", not "recency increases (or decreases) the risk". For the *direction* of the effect, we need the following tools.

### 5.3.3 Average and individual effects: PDP and ICE

The **partial dependence plot** (PDP) answers the question "*what does the model do when I vary this feature?*". We set the feature $x_j$ to a value $v$ for **all** customers, ask the model to predict, and take the mean of the probabilities; we repeat this over a grid of values $v$:
$$\mathrm{PDP}_j(v)=\frac1n\sum_{i=1}^n\hat f\bigl(x_{ij}\!:=v,\ x_{i,-j}\bigr).$$
If we do not average, we get one curve per customer: these are the **ICE** curves (*individual conditional expectation*). The PDP is their mean.


![Left: ICE curves (40 customers, in blue) and their mean, the PDP (in orange), for recency. Right: the same PDP computed separately for the less satisfied customers and for the others.](figures/ch05-pdp-ice.png)

The PDP of recency is almost flat up to 100 days (mean probability of 0.079 at 10 days and 0.087 at 100 days), then rises sharply: 0.137 at 150 days, 0.189 at 200 days, 0.203 at 300 days. A quick reading would conclude that "the risk increases with recency, especially between 100 and 200 days".

The ICE curves say that **there is something more**. They are not parallel: the PDP averages very different behaviors. Let us split the customers into two groups by satisfaction. For customers with a satisfaction below 3.2 (17% of the sample), the mean probability goes from **0.135 at 100 days to 0.549 at 200 days**; for the others, from **0.078 to 0.116**. This is exactly what was programmed: recency becomes really dangerous only when combined with low satisfaction. An effect that depends on another feature is an **interaction**; the PDP alone would have hidden it, the ICE curves revealed it.

> ⚠️ **The limit of the PDP.** Setting recency to 365 days *for all* customers creates unrealistic customers (a customer who placed ten orders last month and whose last order was a year ago). The PDP assumes that the features are independent; when they are not, it evaluates the model where it has no data.

### 5.3.4 LIME: a simple model around one customer

**LIME** (*Local Interpretable Model-agnostic Explanations*) explains an individual prediction by **replacing the model locally with a simple one**. For a customer $x_0$:

1. we make up thousands of fictitious customers *around* $x_0$ (by perturbing its features);
2. we ask the complex model to predict on these fictitious customers;
3. we fit a **weighted linear regression** (customers close to $x_0$ count more) to approximate these predictions;
4. the coefficients of this regression are the explanation.

In other words, LIME minimizes $\sum_k w_k\,\bigl(\hat f(z_k)-g(z_k)\bigr)^2$ over points $z_k$ near $x_0$, with $g$ linear (and sparse).


Let us take a customer of the test set whose probability of churn is 0.548 (in the end, they stayed). With seed 0, LIME answers that this risk is explained by: a recency above 148 days (+0.147), an age of 28 or less (+0.133), a promotion share above 0.34 (+0.051), an annual spend of \$40 or less (+0.048), no loyalty program (+0.035). It is a readable explanation, in sentences.

But let us run LIME again with other seeds, on **the same customer and the same model**. The weights change (with seed 1, age goes from +0.133 to +0.115), and the features kept in the top five are not always the same: the mean overlap (Jaccard index) between the sets of five features of two seeds is 0.80, and it goes down to 0.67 for some pairs. **An explanation that varies with the random seed is not a stable explanation.** LIME is useful to *get an idea* of a case, not to *justify* it to a third party without further checks.

### 5.3.5 Shapley values

We would like a method that splits the prediction among the features in a **fair and unambiguous** way. Cooperative game theory has one, invented by Lloyd Shapley in 1953.

**The sharing problem.** Three players cooperate and win a sum together. How do we share the winnings fairly, knowing that each player contributes differently, and that some are useful only in the presence of others? Here, the "players" are *features* (recency R, satisfaction S and the number of support tickets T), and the "winnings" are the *probability of churn* predicted for a customer. We write $v(S)$ for the value obtained by the coalition $S$ of known features. Imagine, for a given customer, the following values:

| Coalition | $\varnothing$ | R | S | T | R, S | R, T | S, T | R, S, T |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| $v$ | 0.14 | 0.30 | 0.20 | 0.15 | 0.62 | 0.34 | 0.22 | 0.66 |

($v(\varnothing)=0.14$ is the prevalence: the risk without any information; $v(R,S,T)=0.66$ is the prediction of the model when everything is known.) Recency and satisfaction have a strong joint effect: $v(R,S)=0.62$, much more than $0.30+0.20-0.14=0.36$. How do we attribute the $0.66-0.14=0.52$ of risk?

**Shapley's idea.** Let the features arrive **in some order**, and count what each one adds when it arrives. So that the order favors nobody, take the mean over **all possible orders** (here $3!=6$). Here are the marginal contributions of each feature:

| Order of arrival | Contribution of R | Contribution of S | Contribution of T |
|---|---:|---:|---:|
| R, S, T | $0.30-0.14=0.16$ | $0.62-0.30=0.32$ | $0.66-0.62=0.04$ |
| R, T, S | $0.16$ | $0.66-0.34=0.32$ | $0.34-0.30=0.04$ |
| S, R, T | $0.62-0.20=0.42$ | $0.20-0.14=0.06$ | $0.04$ |
| S, T, R | $0.66-0.22=0.44$ | $0.06$ | $0.22-0.20=0.02$ |
| T, R, S | $0.34-0.15=0.19$ | $0.66-0.34=0.32$ | $0.15-0.14=0.01$ |
| T, S, R | $0.66-0.22=0.44$ | $0.22-0.15=0.07$ | $0.01$ |
| **Mean** | $\mathbf{1.81/6\approx0.302}$ | $\mathbf{1.15/6\approx0.192}$ | $\mathbf{0.16/6\approx0.027}$ |

Recency is responsible for 0.302 of the risk, satisfaction for 0.192 and the tickets for 0.027. Their sum is $(1.81+1.15+0.16)/6=0.52=v(R,S,T)-v(\varnothing)$: **the total is shared out exactly, with nothing left over.**

> 📐 **General definition.** For a game with $p$ players, the Shapley value of player $j$ is
> $$\varphi_j=\sum_{S\subseteq N\setminus\{j\}}\frac{|S|!\,(p-|S|-1)!}{p!}\Bigl[v(S\cup\{j\})-v(S)\Bigr],$$
> the mean of its marginal contribution over all orders of arrival. It is **the only** attribution that satisfies four reasonable properties: (1) **efficiency**: $\sum_j\varphi_j=v(N)-v(\varnothing)$; (2) **symmetry**: two players who bring the same thing to every coalition receive the same value; (3) **null player**: a player who never brings anything receives zero; (4) **additivity**: if two games are added, the values add up.

The exact calculation requires evaluating $2^p$ coalitions: impracticable for 47 features (more than $10^{14}$ coalitions). This is where SHAP comes in.

### 5.3.6 SHAP: Shapley applied to a model

**SHAP** (*SHapley Additive exPlanations*) applies this idea to a model: the "players" are the features, and $v(S)$ is the **mean prediction of the model when only the features in $S$ are known** (the others being averaged over their distribution). For **each customer and each feature**, we get a value $\varphi_{ij}$, with the efficiency property:
$$\hat f(x_i)=\varphi_0+\sum_{j=1}^p\varphi_{ij},$$
where $\varphi_0$ is the **base value** (the mean prediction of the model). For a tree-based classifier, the prediction is expressed in *log-odds*; a positive value increases the risk, a negative value decreases it.

The ingenious **TreeSHAP** algorithm computes these values **exactly** for trees, in polynomial time, instead of going through the $2^p$ coalitions. In practice, two lines are enough:

```python
import shap

explainer = shap.TreeExplainer(mg)                 # mg: the LightGBM model trained above
values = explainer.shap_values(Xte.iloc[:500])     # one Shapley value per customer and per feature
print(np.shape(values), "| base value (log-odds):", round(float(np.ravel(explainer.expected_value)[-1]), 3))
```
<!--output-->
```text
(500, 47) | base value (log-odds): -2.993
```


We get a matrix of 500 customers by 47 features, and the base value is $-2.993$ in log-odds, that is, a probability of $0.048$. (This is much lower than the 14% prevalence: the base value is the *mean of the log-odds*, not the log-odds of the mean. A few very risky customers pull the mean of the probabilities up without moving that of the log-odds much.) Let us check efficiency: for each customer, the base value plus the sum of the 47 SHAP values must give back exactly the raw output of the model. The largest gap over the 500 customers is $10^{-14}$: computer rounding. Nothing here is "approximate": the explanation is an **exact decomposition** of the prediction.

**Global reading.** The mean of the absolute SHAP values of each feature gives a global importance, this time in the unit of the model (log-odds). At the top: age (0.683), annual spend (0.648), recency (0.558), promotion share (0.278), satisfaction (0.267), number of orders (0.218) and the loyalty program (0.204). The ranking is close to that of permutation, but not identical:

| Feature | SHAP rank | Permutation rank |
|---|---:|---:|
| `age` | 1 | 1 |
| `spend_12m` | 2 | 4 |
| `recency_days` | 3 | 2 |
| `promo_share` | 4 | 5 |
| `average_satisfaction` | 5 | 3 |
| `orders_12m` | 6 | 7 |
| `loyalty_program` | 7 | 6 |
| `email_open_rate` | 8 | 47 |
| `average_order` | 10 | 45 |

The clearest gap concerns `email_open_rate` (8th for SHAP, 47th for permutation): this feature has a **real but weak** effect on each customer, which SHAP shows, but shuffling it does not measurably damage the AUC. These are two different questions: SHAP answers "*how much does this feature move the predictions?*", permutation answers "*how much does the model lose by ignoring it?*".

![SHAP summary: one point per customer (500 customers) and per feature; horizontal position = effect on the log-odds; color = value of the feature (red: high).](figures/ch05-shap-summary.png)

![Dependence of the SHAP value of recency on recency itself, colored by satisfaction.](figures/ch05-shap-dependence.png)

**How to read the summary.** Each row is a feature, each point a customer; the horizontal position is the effect on that customer's log-odds of churn (to the right: the risk increases) and the color is the value of the feature for that customer (red: high). We find again what was programmed. **Recency**: the red points (long absence) are on the right, up to $+1.9$; the blue points (recent purchase) on the left. **Satisfaction**: the dissatisfied customers (blue points) push the risk up by $+0.3$ to $+1.5$, the satisfied customers lower it slightly. **Annual spend**: a high spend protects (down to $-1.1$), a zero or low spend exposes. **Loyalty program**: the members (red) are on the protective side. Finally, **age** shows the **U-shaped** effect: the youngest customers (blue points) have strongly positive contributions, which reach $+2.1$, the central zone is negative, and a few older customers (red points, on the right) are back to positive contributions. An average curve, or a single importance, would not have shown this shape.

**How to read the dependence plot.** For recency, the contribution goes from about $-1$ (very recent purchase) to just under $0$ around 100 days, then climbs steeply after 150 days. Beyond 150 days, the points separate vertically by color: the **dissatisfied** customers (blue) reach $+1.3$ to $+1.9$, the **satisfied** customers (red or purple) stay between $+0.5$ and $+1.3$. This is the interaction spotted in 5.3.3, this time measured on each customer. The vertical stack at 365 days is made of the customers who placed no order during the year.

**Local reading.** Among the 500, let us take the riskiest customer. Their raw output is $2.398$ in log-odds (probability $0.917$), against $-2.993$ for the base value (probability $0.048$). The difference, $5.39$, is shared among the features:

- **recency** (365 days, that is, no order for a year): $+1.78$;
- **satisfaction** (2.4): $+1.21$;
- **age** (24): $+0.77$;
- **annual spend** (\$0): $+0.76$;
- **number of orders** (0): $+0.28$;
- **tenure** (38 months): $+0.22$, and other smaller ones.

Each contribution can be read by a non-specialist: "this customer is flagged because they have bought nothing for a year, they are not very satisfied and they are young".

![Decomposition of the prediction for the riskiest customer of the 500: from the base value through the 7 largest contributions and the sum of the others.](figures/ch05-shap-case.png)

### 5.3.7 The pitfalls of interpretation

**SHAP is not causality.** SHAP values describe how the *model* uses the features. They do not say what would happen if we *intervened* on a feature. The fact that satisfaction has a strong contribution does not say that raising satisfaction will reduce churn; that is a matter of causal inference (volume II, chapter 7, optional).

**Correlated features blur the reading.** As in 5.3.2, when two features carry the same information, SHAP shares it between them in a way that depends on the model. Reading "feature A weighs twice as much as B" makes sense only if A and B are more or less independent.

**An explanation can be wrong without the model being wrong.** Explanations depend on assumptions (the background distribution used to "remove" the features, the number of perturbations for LIME…). Two tools can give two different stories for the same prediction; you need to know it.

**But interpretability also helps to flush out mistakes.** Remember the trap of chapter 1: the column `orders_after_target`, which contains the orders of the *following* three months, that is, the future. Let us train the same kind of model with this column left among the features. The AUC on the test set goes up from 0.902 to **0.933**, which is tempting. But SHAP gives the model away at once: the top feature is `orders_after_target` (mean importance 1.394), far ahead of age (0.531) and annual spend (0.452). A forecasting model whose most important feature is a piece of information from the future is a model that cheats. **Always look at the features your model considers most important: if one of them is suspicious, you probably have a data leak.**

> ✅ **Key takeaways**
> - Distinguish **global** from **local** explanations, and remember what is being explained: the **model**, not the world.
> - **Permutation importance** measures the loss of performance without a feature; it is misled by correlated features.
> - **PDP** and **ICE** show *how* a feature acts; the ICE curves reveal the interactions that the PDP averages out.
> - **LIME** fits a local linear model: readable, but **unstable** (it varies with the seed).
> - **Shapley values** share out the prediction in a unique way (efficiency, symmetry, null player, additivity); **TreeSHAP** computes them exactly for trees. Their sum gives back the prediction.
> - Use interpretability as a **diagnostic tool**: it flushes out data leaks.

> 📒 **Practice.** Workbook, chapter 5: applications 5.6 and 5.7, exercises 5.9 and 5.10.


## 5.4 ➕ Going further: fairness, bias and ethics

> 🧭 **Optional section.** It assumes sections 5.1 (metrics) and 5.2 (calibration).

A model can be excellent "on average" and treat two groups of people very differently. When its decisions affect people (granting a loan, picking customers to follow up with, sorting job applications), this difference is no longer just a technical defect: it is a question of justice, and sometimes of law. This section does not claim to settle it. It teaches you to **measure** it, to understand why **no single measure is enough**, and to discuss the remedies honestly.

### 5.4.1 A real dataset, and a warning

For once, we leave the shop: the subject calls for **real** data, with sensitive attributes. We use the public dataset "Default of Credit Card Clients" (Yeh and Lien, 2009; CC0 license): **30,000 customers of a bank in Taiwan in 2005**, 22.1% of whom defaulted the following month. For each customer: the credit limit, **sex**, education level, marital status, **age**, six months of repayment history (delays, bills, payments) and the target (default). We train a gradient boosting model on 70% of the customers and evaluate it on the other 9,000.

> ⚠️ **What this study is, and is not.** It is a methodological illustration on an old and particular sample. The results describe *this model on these data*. They say nothing about the practices of a real institution, or about what should be done elsewhere. In several countries, using sex or age in a credit decision is restricted or forbidden: the legal framework varies by place and by field, and this is not legal advice.

The model reaches an AUC of **0.777** on the test set. To go from scores to decisions, we set a threshold that **flags 25% of the cases** (the riskiest), that is, a score above 0.271: for example, cases to be examined more closely.


### 5.4.2 Measuring: the fairness criteria

Let us split the test set into groups. Here is what the model gives by **sex** (1 = men, 2 = women in the original data):

| Group | Size | Default rate | Alert rate | Recall | False alarms | Precision | Mean predicted probability | AUC |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Women | 5,353 | 0.206 | 0.234 | 0.571 | 0.147 | 0.502 | 0.213 | 0.780 |
| Men | 3,647 | 0.244 | 0.273 | 0.574 | 0.176 | 0.513 | 0.230 | 0.771 |


```python
alert = s_with >= t_alert                                  # the 25% of cases judged the riskiest
audit = pd.DataFrame({"sex": g_sex, "default": y5, "alert": alert})
print(audit.groupby("sex").mean().round(3))                # default rate and alert rate, by group
```
<!--output-->
```text
        default  alert
sex                   
female    0.206  0.234
male      0.244  0.273
```

And by **age** (three classes):

| Group | Size | Default rate | Alert rate | Recall | False alarms | Precision | AUC |
|---|---:|---:|---:|---:|---:|---:|---:|
| Under 30 | 2,885 | 0.216 | 0.258 | 0.608 | 0.162 | 0.509 | 0.785 |
| 30 to 44 | 4,497 | 0.212 | 0.234 | 0.533 | 0.154 | 0.483 | 0.770 |
| 45 and over | 1,618 | 0.255 | 0.279 | 0.610 | 0.165 | 0.559 | 0.781 |

Several definitions of fairness are in circulation. Each one compares a quantity between the groups:

- **Demographic parity**: the **alert rate** is the same in all groups. It does not look at reality: it only compares the decisions.
- **Equal opportunity**: the **recall** (true positive rate) is the same. Among the customers who will default, each group is detected in the same proportion.
- **Equalized odds**: the recall **and** the false alarm rate are the same. Among those who will not default, each group is wrongly flagged in the same proportion.
- **Predictive parity**: the **precision** is the same. An alert has the same probability of being justified in all groups.
- **Calibration by group**: $P(Y=1\mid \hat p=p,\text{group})=p$ for each group.

Let us measure the largest gaps between groups. By **sex**, the recall is almost identical (0.571 against 0.574: a gap of **0.003**), so equal opportunity is almost achieved; but the alert rate differs by **0.039** (23.4% against 27.3%), and the false alarm rate by **0.030** (14.7% against 17.6%). By **age**, the picture is different: the gap in **recall** is **0.077** (the 30 to 44 group is detected less well: 53.3% against 61% for the others), and the gap in precision is **0.076**.

> 💡 **The same model looks fair or unfair depending on the criterion.** For sex, it almost passes equal opportunity and fails demographic parity; for age, it fails equal opportunity. No single criterion says whether "the model is fair". Choosing the criterion is a choice **of values**, not of statistics.

Part of the gap in alert rate between men and women has a simple explanation: **the default rates differ in the data** (24.4% against 20.6%). A well-calibrated model flags more often the group where default is more frequent; the gap in alert rate (0.039) is of the same order as the gap in default rate (0.038). Calibration by group is in fact good: the ECE is 0.0205 for men and 0.0144 for women; it is slightly worse for the 45 and over (0.039, on only 1,618 customers), while it is 0.016 and 0.020 for the other two age classes.

### 5.4.3 Removing the sensitive variable is not enough

The most common reaction is: "*let us remove sex from the variables, and the model will no longer be able to discriminate*". This is **fairness through unawareness**. Let us try it.

The AUC goes from 0.777 to 0.774: sex adds almost nothing to the predictive power. The gaps between groups shrink a little, without disappearing: the gap in alert rate by sex goes from 0.039 to **0.030**, that in false alarms from 0.030 to 0.019, but the gap in **precision** *increases*, from 0.011 to 0.025. And above all, the information about sex **has not disappeared from the other variables**: a model trained to recover sex from the remaining variables (education level, marital status, credit limit, payment habits…) reaches an AUC of **0.644**, well above 0.5. The variables that remain are **proxies** (substitutes) for sex.

> ⚠️ **Removing a sensitive variable erases neither the bias nor the information.** It only stops you from measuring it: without the "sex" column, you can no longer audit the gaps between groups. As a rule, you should **keep** the attribute for the audit, even if the model does not use it to decide.

### 5.4.4 Why you cannot have everything

Can we require **at the same time** equal opportunity (same recall), predictive parity (same precision) and equal false alarm rates? In general, **no**, as soon as the default rates differ between groups. This is a mathematical result, not a flaw of the model.

> 📐 **The identity that forbids equalizing everything.** For a group with default rate $p$, precision $\mathrm{PPV}$, recall $1-\mathrm{FNR}$ and false alarm rate $\mathrm{FPR}$, since these four quantities are functions of the same four counts (TP, FP, FN, TN), we have:
> $$\mathrm{FPR}=\frac{p}{1-p}\cdot\frac{1-\mathrm{PPV}}{\mathrm{PPV}}\cdot(1-\mathrm{FNR}).$$
> Indeed, $\mathrm{PPV}=\dfrac{TP}{TP+FP}$ gives $FP=TP\cdot\dfrac{1-\mathrm{PPV}}{\mathrm{PPV}}$; with $TP=(1-\mathrm{FNR})\cdot pn$ and $\mathrm{FPR}=FP/((1-p)n)$, we get the formula. **If two groups have the same precision and the same recall but different default rates $p$, they cannot have the same false alarm rate** (unless the model makes no mistakes at all).

Let us check on our data: for women ($p=0.2057$, precision 0.502, false negative rate 0.4287), the formula gives a false alarm rate of 0.1468, exactly the observed value; for men ($p=0.244$, precision 0.5125, false negative rate 0.4258), 0.1763, again exactly the observed value. Now imagine the two groups with the **same precision** (0.507) and the **same recall** (0.573), the means of the observed values: the formula imposes false alarm rates of 0.144 for women and 0.180 for men. This gap of 0.036 is required by the gap between the default rates.

> 💡 **What this means.** There is no imperfect model that is "fair" for every criterion when the base rates differ (this is the result known as the *impossibility theorem* of Alexandra Chouldechova and of Jon Kleinberg and his coauthors, 2016-2017). You must **choose** which type of error should be equalized, and own that choice.

### 5.4.5 Correcting: thresholds by group

One of the simplest corrections is a **post-processing** step: using a **different threshold for each group**. Let us compare three policies for sex, then for age, with costs where missing a default costs 5 units and flagging a case wrongly costs 1 unit:

| Policy | Variable | Thresholds by group | Alerts | Cost per 1,000 cases | Alert gap | Recall gap | Precision gap | False alarm gap |
|---|---|---|---:|---:|---:|---:|---:|---:|
| Single threshold | sex | 0.271 / 0.271 | 25.0% | 596.1 | 0.039 | 0.003 | 0.011 | 0.030 |
| Equal opportunity | sex | 0.267 (W) / 0.272 (M) | 25.1% | 597.0 | 0.036 | 0.001 | 0.016 | 0.025 |
| Demographic parity | sex | 0.256 (W) / 0.291 (M) | 25.0% | 594.9 | 0.000 | 0.040 | 0.052 | 0.009 |
| Single threshold | age | 0.271 for all | 25.0% | 596.1 | 0.044 | 0.077 | 0.076 | 0.011 |
| Equal opportunity | age | 0.235 / 0.294 / 0.307 | 25.5% | 601.1 | 0.036 | 0.002 | 0.143 | 0.054 |
| Demographic parity | age | 0.255 / 0.277 / 0.302 | 25.0% | 598.3 | 0.000 | 0.051 | 0.121 | 0.031 |

(For age, the thresholds are in the order 30 to 44, under 30, 45 and over.)

We can read three things. **Each policy equalizes what it aims at**: demographic parity cancels the gap in alert rate, equal opportunity brings the recall gap from 0.077 down to 0.002 for age. **Each policy damages something else**: when recall is equalized between age classes, the *precision* gap climbs from 0.076 to 0.143 and the false alarm gap from 0.011 to 0.054: this is the identity of 5.4.4 in action. Finally, **the average cost varies little** (between 595 and 601 units per 1,000 cases): here, correcting the gaps costs almost nothing in overall performance. This is not a general rule.

![Left: ROC curves by sex on the real dataset; right: calibration by age class. The gaps are small but not zero.](figures/ch05-fairness.png)

### 5.4.6 Ethics begins where the calculation stops

The figures above do not answer the questions that matter most.

- **Is the target neutral?** Here, the target is "defaulted". But default depends on past credit decisions (who got credit, and how much), which may themselves have been biased. A model trained on history sometimes reproduces what it inherited, with an appearance of objectivity.
- **Who is in the data?** The customers who were refused in the past do not appear in them: we do not know whether they would have repaid. The model is evaluated only on the cases it has seen.
- **Which criterion, and who chooses it?** The criteria of 5.4.2 correspond to different ideas of justice, which become incompatible as soon as the base rates differ. Arbitrating between them is not a decision the data scientist should make alone.
- **What about the people concerned?** Explaining the decision, the right to contest it, human intervention, monitoring over time: these belong to the **governance** of the model, not to its statistics.
- **Feedback loops.** A model that refuses loans changes tomorrow's data. Monitor the gaps between groups **after** deployment, not only before.

> ✅ **Key takeaways**
> - Audit the model **by group**: alert rate, recall, false alarms, precision, calibration. Keep the sensitive attribute for the audit.
> - The criteria (demographic parity, equal opportunity, equalized odds, predictive parity) measure **different** things; the same model can satisfy one and not another.
> - When the base rates differ, you **cannot** equalize everything: $\mathrm{FPR}=\frac{p}{1-p}\cdot\frac{1-\mathrm{PPV}}{\mathrm{PPV}}\cdot(1-\mathrm{FNR})$.
> - **Removing** the sensitive variable is not enough: proxies remain.
> - **Thresholds by group** equalize one quantity at the expense of another. The choice of the criterion is a choice of values, to be discussed with everyone concerned.

> 📒 **Practice.** Workbook, chapter 5: applications 5.8 and 5.9, exercises 5.11 and 5.12.


## 5.5 ➕ Going further: quantifying uncertainty with conformal prediction

> 🧭 **Optional section.** It extends 5.2 (calibration) and 5.1.10 (predicting a quantile).

A classification model announces "62% risk of churn". A regression model announces "\$83 of spend". In both cases, **the model does not say how wrong it may be**. Calibration (5.2) repairs the probabilities, but only approximately, and provided that the recalibration is good. **Conformal prediction** offers something else: turning *any* already fitted model into one that announces not a value but a **set** (in classification) or an **interval** (in regression), with a coverage **guarantee** that holds in finite samples, without any assumption on the distribution of the data.

### 5.5.1 The goal: a coverage guarantee

We choose an error level $\alpha$ (for example $0.10$). For a new customer, we want a set $C(x)$ of plausible answers such that
$$P\bigl(Y\in C(X)\bigr)\ \ge\ 1-\alpha.$$
In classification, $C(x)$ is a subset of the classes ({stay}, {churn}, or both). In regression, it is an interval $[\ell(x),u(x)]$. This probability is taken over the draw of the customer *and* of the calibration set: we speak of **marginal coverage**.

### 5.5.2 The recipe: "split" conformal prediction

The simplest version, called **split conformal**, uses three sets (those of our common thread): training (to fit the model), **calibration** (to measure its errors), and test (to check).

1. Fit the model on the training set.
2. Define a **nonconformity score** $s(x,y)$, which is large when the pair $(x,y)$ is "surprising" for the model. In classification, we take $s(x,y)=1-\hat p_y(x)$: one minus the probability that the model gave to the **true** class.
3. Compute this score for each of the $n$ customers of the calibration set, and take its **quantile** of order $\lceil(n+1)(1-\alpha)\rceil/n$: the $k$-th smallest score, with $k=\lceil(n+1)(1-\alpha)\rceil$. Call it $\hat q$.
4. For a new customer, the predicted set is $C(x)=\{y:\ s(x,y)\le\hat q\}$: all the classes whose score does not exceed $\hat q$.

**An example by hand.** Nine calibration customers ($n=9$), $\alpha=0.20$. Their scores, sorted: 0.05; 0.10; 0.14; 0.22; 0.31; 0.38; 0.47; 0.55; 0.71. We have $k=\lceil10\times0.8\rceil=8$: $\hat q$ is the 8th score, **0.55**. A customer for whom the model announces $\hat p_{\text{churn}}=0.62$ gives the score $0.38$ for the class "churn" and $0.62$ for "stay". The set is $\{y:s\le0.55\}=\{\text{churn}\}$. Another customer with $\hat p_{\text{churn}}=0.48$ gives $0.52$ and $0.48$: both are $\le0.55$, so the set is {stay, churn}: the model **admits that it hesitates**.

Let us apply this to the 2,400 calibration customers and to the gradient boosting model of the chapter, with $\alpha=0.10$:


```python
cal_scores = 1 - pcal[np.arange(len(ycal)), ycal]       # nonconformity: 1 - probability of the TRUE class, on the calibration set
k = int(np.ceil((len(cal_scores) + 1) * (1 - alpha)))   # rank of the quantile: ⌈(n + 1)(1 - α)⌉
q = np.sort(cal_scores)[k - 1]                          # the k-th smallest score
sets = (1 - ptest) <= q                                 # for each test customer: the classes whose score is <= q
covered = sets[np.arange(len(y5c)), y5c]                # is the true class in the set?
print("k =", k, "out of", len(cal_scores), "| q =", round(q, 4), "| coverage:", round(covered.mean(), 4))
```
<!--output-->
```text
k = 2161 out of 2400 | q = 0.5221 | coverage: 0.9025
```

It is the 2,161st smallest of the 2,400 scores ($k=\lceil2401\times0.9\rceil=2{,}161$): $\hat q=0.5221$. A customer receives a class in their set if the probability of that class is at least $1-0.5221=0.4779$. In binary classification, this amounts to saying: **if the probability of churn is between 0.478 and 0.522, answer "both"; otherwise, answer a single class**. On the test set, 99.4% of the customers receive a single answer, and 0.6% receive both; the **overall coverage is 0.9025**, in line with the 90% target.

### 5.5.3 Why it works

The guarantee is surprisingly simple to prove. It assumes **neither** that the model is good, **nor** that the probabilities are calibrated, **nor** any particular distribution: only that the calibration data and the new customer are **exchangeable** (for example, drawn independently from the same population).

> 📐 **Theorem (coverage of split conformal).** Let $(X_i,Y_i)$, $i=1,\dots,n+1$, be exchangeable, and let $s_i=s(X_i,Y_i)$ be the scores computed with a model fixed independently of them. Let $\hat q$ be the $k$-th smallest of the $n$ calibration scores, $k=\lceil(n+1)(1-\alpha)\rceil$ (by convention $\hat q=+\infty$ if $k>n$). Then
> $$1-\alpha\ \le\ P\bigl(s_{n+1}\le\hat q\bigr)\ \le\ 1-\alpha+\frac1{n+1},$$
> where the upper bound requires the scores to be almost surely distinct.
>
> *Proof.* The event $\{s_{n+1}\le\hat q\}$ means that $s_{n+1}$ is at most equal to the $k$-th smallest of the $n$ calibration scores, that is, that the **rank** of $s_{n+1}$ among the $n+1$ scores is at most $k$. By exchangeability, the $n+1$ scores play symmetric roles: if the scores are all distinct, the rank of $s_{n+1}$ is **uniform** on $\{1,\dots,n+1\}$. The probability is therefore $\dfrac{k}{n+1}=\dfrac{\lceil(n+1)(1-\alpha)\rceil}{n+1}\in\Bigl[1-\alpha,\ 1-\alpha+\dfrac1{n+1}\Bigr)$. If there are ties, the rank is no longer uniform but $P(\text{rank}\le k)\ge\dfrac{k}{n+1}$, and the lower bound still holds. $\blacksquare$

Notice what the proof does not use: the model, the calibration, the distribution of the data. The better the model, the **smaller** the sets; but the coverage is guaranteed whatever the model.

**The guarantee, seen by simulation.** The guaranteed coverage is a mean over the draw of the calibration set: for *one* given calibration set, the actual coverage fluctuates. We can even say how: it follows a **Beta**$(k,\,n+1-k)$ distribution. To see it, we shuffle the 4,800 customers of the calibration and test sets 1,000 times, take 300 customers each time to calibrate, and measure the coverage on the other 4,500.


![Coverage on the test set for 1,000 random splits (300 calibration customers each time), and density of the theoretical Beta distribution. The coverage fluctuates, but around 90%.](figures/ch05-conformal-coverage.png)

Here $n=300$ and $k=\lceil301\times0.9\rceil=271$: the theory gives a Beta(271, 30) distribution, with mean $0.9003$ and standard deviation $0.0172$. The simulation gives a mean of **0.9003** and a standard deviation of **0.0177**, with coverages ranging from 0.841 to 0.945. The mean coincides with the theory (0.9003, inside the guaranteed interval $[0.9,\ 0.9033]$) and the standard deviation is close to 0.0172. The theory describes the experiment faithfully.

> 💡 **How many calibration customers?** With $n=300$, the actual coverage of a given calibration set can easily fall to 87% or rise to 93% (± two standard deviations: ±3.5 points). With $n=2{,}400$, the standard deviation is about $0.006$. The guarantee is valid for any $n$, but the larger $n$ is, the closer the *actual* coverage gets to the *announced* coverage.

### 5.5.4 A marginal guarantee, not a conditional one

Here is the nuance that gets lost most often. Let us compute the coverage **separately** for each actual class:

| | Coverage | Mean size of the set |
|---|---:|---:|
| **Overall** | 0.9025 | 1.006 |
| Among the customers who **leave** | **0.4955** | |
| Among the customers who stay | 0.969 | |

The overall coverage is 90%, but it is **only 49.6% for the customers who leave**, the ones we care about. How is this possible? The guarantee is *marginal*: it averages over all customers. Now 86% of the customers stay, and the model covers them at 97%; that is enough to reach 90% on average, even while leaving one churner in two uncovered. It is the counterpart, for set prediction, of the accuracy trap of 5.1.2.

**The remedy: Mondrian conformal prediction (conditional on the class).** We compute one quantile **per class** (using only the calibration customers of that class). The guarantee then holds *within each class*. The table compares it with the global method used so far, known as LAC (*least ambiguous set-valued classifier*):

| | LAC (global) | Mondrian |
|---|---:|---:|
| Coverage among the churners | 0.4955 | **0.9021** |
| Coverage among the customers who stay | 0.969 | 0.9157 |
| Mean size of the sets | 1.006 | 1.213 |

The price: larger sets (1.21 classes on average instead of 1.01), that is, more hesitations on display. This is normal: you cannot be sure of covering the churners at 90% and stay precise at the same time, with a model whose AUC is 0.90.

There are other nonconformity scores. The **APS** score (*adaptive prediction sets*) accumulates the class probabilities in decreasing order; with a small dose of randomness, it gives here a coverage of 0.900 and a mean size of 1.107, with 4.5% of empty sets. The choice of the score is a compromise between the size of the sets and the evenness of the coverage.

### 5.5.5 In regression: intervals with a guarantee

The same principle applies to a numerical target, here the spend over six months. The score is the **absolute error** $s(x,y)=\lvert y-\hat f(x)\rvert$, and the interval is $[\hat f(x)-\hat q,\ \hat f(x)+\hat q]$ (cut at zero, since a spend cannot be negative).


With $\alpha=0.10$, the half-width is $\hat q=142.4$ dollars. The coverage on the test set is **0.910**, in line with the guarantee. But the defect is obvious: **the width is the same for all customers**, whether they are small or big spenders. Let us split the customers into three thirds by predicted spend:

| Third of the predicted spend | Coverage (constant-width interval) | Coverage (CQR) | Mean CQR width |
|---|---:|---:|---:|
| Low forecast | 0.994 | 0.922 | \$74 |
| Medium forecast | 0.975 | 0.916 | \$138 |
| High forecast | **0.760** | 0.892 | \$344 |

The constant-width intervals are **too wide** for the small customers (99% coverage, a waste of precision) and **too narrow** for the big ones (76%, well below the target). We prefer intervals that adapt. **Conformalized quantile regression** (CQR) offers a way: we first train two quantile regression models (at levels 5% and 95%, with the pinball loss of 5.1.10), which provide an interval $[\hat\ell(x),\hat u(x)]$ of variable width. But, as we saw in 5.1.10, an estimated quantile has no guarantee. We therefore correct by conformalization: the score is $s(x,y)=\max\bigl(\hat\ell(x)-y,\ y-\hat u(x)\bigr)$ (negative when $y$ is inside the interval), and the final interval is $[\hat\ell(x)-\hat q,\ \hat u(x)+\hat q]$.

Here, the correction is **exactly zero** ($\hat q=0$): the two quantile models already covered 90% of the calibration customers. (With 36% of customers at zero spend, the 5% quantile model predicts exactly 0 for every customer in the calibration set, so the nonconformity score of those who spend nothing is exactly 0.) The coverage is **0.910**, the mean width **\$185** (against \$210 for the constant interval: *shorter* intervals for equal coverage), and the coverages by third are much more even (0.92, 0.92 and 0.89). The width adapts: \$74 for the low spenders, \$344 for the big ones.

![90% intervals for one customer in 24, sorted by predicted spend: constant width (left) and CQR (right). The orange points are the actual spends.](figures/ch05-conformal-regression.png)

### 5.5.6 Limits and good practice

- **The coverage remains marginal.** Even with CQR, the coverage among the customers whose spend is strictly positive is only 0.860 (the 36% of customers who spend nothing are covered at 100% and raise the average). A guarantee that is *conditional* on a subgroup requires calibrating on that subgroup (like Mondrian) or more advanced methods.
- **Exchangeability is a real assumption.** If tomorrow's customers do not look like those of the calibration set (a change of season, of population), the guarantee falls. Monitor the empirical coverage in production, and recalibrate.
- **The guarantee does not replace a good model.** A bad model gives huge sets or very wide intervals: they are valid, but useless. The mean width is therefore, in itself, a measure of quality.
- **You need calibration data** (a few hundred at least) that you cannot reuse for training. The *cross-conformal* or *jackknife+* variants avoid sacrificing data, at the cost of heavier computation.

> ✅ **Key takeaways**
> - Conformal prediction turns **any model** into one that announces a **set** or an **interval** with a guaranteed coverage $\ge1-\alpha$.
> - Recipe: a nonconformity score, its quantile of order $\lceil(n+1)(1-\alpha)\rceil/n$ on a separate calibration set, then the set $\{y:s(x,y)\le\hat q\}$.
> - The proof needs only **exchangeability**: the rank of one score among $n+1$ is uniform.
> - The guarantee is **marginal**: it can hide a very low coverage for a rare class (49.6% for the churners!); the **Mondrian** version makes it valid class by class.
> - In regression, constant-width intervals are ill-suited; **CQR** makes them adaptive.

> 📒 **Practice.** Workbook, chapter 5: application 5.10, exercises 5.13 and 5.14.


## Chapter 5 summary

You can now:

- **choose the right measure**: accuracy compared with the "majority class" model, precision, recall, $F_\beta$ and MCC for a decision with a threshold; the **AUC** (the probability that a positive is ranked above a negative) and the **average precision** to judge a score, the latter being the only one of the two that sees the prevalence; the **log loss** and the **Brier score** to judge probabilities; MAE, RMSE, $R^2$ and the pinball loss in regression, avoiding the MAPE when the target contains zeros;
- **turn a score into a decision** through the costs, with the threshold $t^\star=c/(sV)$, and read the **gain** and the **lift** when you think in terms of budget;
- **check the calibration** of a model with a reliability diagram, understand why forests are underconfident, overfitted boosting overconfident and why class weights shift the prevalence, and **repair** it with Platt scaling, isotonic regression (both on a separate set) or the exact correction of a prevalence shift;
- **explain a model**: permutation importance (and its trap with correlated features), PDP and ICE, LIME (and its instability), **Shapley values** and SHAP, with the efficiency property that decomposes each prediction exactly; and use interpretability to **flush out a data leak**;
- (optionally) **audit the fairness** of a model by group, understand that recall, precision and false alarms cannot all be equalized at once when the base rates differ, and not confuse removing a sensitive variable with removing the bias;
- (optionally) **quantify uncertainty** with conformal prediction: a coverage guarantee that holds in finite samples for any model, but marginal, not conditional.

One thread runs through the chapter: **a metric, a threshold or an explanation is worth only as much as the question it is attached to**. The AUC that pleases the data scientist, the accuracy that reassures the client and the 0.5 threshold that everyone has always used answer three different questions; none of them is "the" question of the owner, which is in dollars.

The complementary chapters that follow apply these tools to particular problems: anomaly and fraud detection (chapter 6, where the positive class is extremely rare, and so where the precision-recall curve is king), recommender systems (chapter 7), semi-supervised and active learning (chapter 8) and reinforcement learning (chapter 9).

> 📒 **Practice.** Workbook, chapter 5: applications 5.1 to 5.10 and exercises 5.1 to 5.14.


---

# Chapter 6: ➕ Anomaly and Fraud Detection

> "Looking for a needle in a haystack, without knowing what the needle looks like."

> 🧭 **Supplementary chapter.** This chapter is entirely optional: chapters 1 to 5 can be read and understood without it. It is for readers who want to see how machine learning applies to one particular and very common problem: spotting what is out of the ordinary.

An online shop receives hundreds of orders every day. The vast majority are normal. A few, about one in a hundred, are fraudulent: a stolen card, a hacked account, a throwaway delivery address. Each fraud costs the amount of the order (the shop refunds the victim and loses the goods); each manual check costs time. The owner cannot look at every order; she can examine a few dozen a day. **Which ones?**

This is the problem of **anomaly detection**: ranking the observations from the most suspicious to the least suspicious, so that by looking at the first ones, we find far more frauds than by chance. Three features set it apart from the classification problems of chapter 2:

- **the interesting cases are extremely rare** (fewer than one order in a hundred), which changes the way we judge a model;
- **we do not always know what a fraud looks like**: fraudsters change their methods, and what has never been seen does not appear in any label;
- **mistakes are expensive in both directions**: missing a fraud costs the order, casting the net too wide costs checking time and bothers honest customers.

## The path through this chapter

- **6.1 The problem and its evaluation**: what an anomaly is, why supervised learning is not always enough, and above all how to **measure** a detector when 99% of the cases are normal (accuracy no longer means anything).
- **6.2 Statistical methods, distances, and densities**: the z-score and its robust version, the Mahalanobis distance, the nearest neighbors, and the *Local Outlier Factor* (LOF). The oldest ideas, and often the most solid.
- **6.3 The isolation forest**: isolating a point with random cuts, and the reason why anomalies are isolated quickly.
- **6.4 Autoencoders**: learning to reconstruct normal data, and measuring the reconstruction error. Followed by an **honest comparison** of all the methods of the chapter.
- **Chapter summary** and pointers to the workbook.

> 📒 **Practice.** Each section of this chapter ends with a pointer to chapter 6 of the volume's **workbook** of exercises and applications.

## The data and the protocol

We work on the file `data/transactions.csv`: **60,000 online orders** of the shop, with, for each one, the amount, the hour, the channel, the payment method, and a few behavioral clues.

| Variable | Meaning |
|---|---|
| `amount` | amount of the order, in \$ |
| `hour`, `weekday` | when the order was placed |
| `known_device` | 1 if the device has already been used to order on this account |
| `billing_shipping_distance_km` | distance between the billing address and the delivery address |
| `orders_24h` | number of orders placed by the account in the previous 24 hours |
| `account_age_days` | age of the account, in days |
| `foreign_ip` | 1 if the country of the IP address differs from the billing country |
| `hours_since_last_order` | hours elapsed since the account's last order |
| `items`, `payment_method`, `channel` | size of the order, means of payment, channel |
| `fraud`, `fraud_type` | **the label** (0/1) and the type of fraud (0: none; 1: new account; 2: account takeover) |

The data are **simulated** (fixed seed): the shop and its customers are fictitious, and we know how the frauds were made. The file contains **486 frauds** out of 60,000 orders, or **0.81%**, of two types:

- **type 1, "new account"**: an account created only recently places a large order, often at night, with a delivery address far from the billing address;
- **type 2, "account takeover"**: an old account is hacked; the fraudster orders from an unknown device, from an IP address in another country, in rapid bursts.

Real frauds disguise themselves: none of the clues above is infallible, and many **normal** orders look like frauds (a customer on a trip, a new account buying a gift). This is deliberate.

> 💡 **The protocol of the whole chapter.** We set aside 30% of the orders (18,000, including 146 frauds) as a **test set**, used only to **judge**. The **unsupervised** methods are fitted on the remaining 70% **without ever seeing the label**; so they have no advantage over real life, where the fraud is not known in advance. Among these 42,000 training orders, 10,000 form a **reference sample** (used to fit the neighborhood methods and the autoencoders) and the other 32,000 a **labeled validation set** (246 frauds), used to **choose the settings** (the number of neighbors, the architecture of a network, and so on). Choosing a setting on the test set would make it useless for judging: this is the rigorous evaluation of chapter 1 (sections 1.1 and 1.4). As for the training data, they contain frauds themselves (0.8%): a real unsupervised detector is also trained on "contaminated" data.


## 6.1 The problem and its evaluation

Before looking for *how* to detect anomalies, we have to agree on what we are looking for and on how to know whether we have succeeded. This section is the most important of the chapter: it explains why the reflexes of the previous chapters (accuracy, a simple training/test split) are no longer enough when 99% of the cases are normal.

### 6.1.1 What is an anomaly?

An **anomaly** is an observation that departs so much from what is usual that it seems to come from a different mechanism. There are three kinds, depending on what is strange:

| Type | What is strange | Example in the shop |
|---|---|---|
| **Point anomaly** | the observation, taken alone | an order of \$2,400 when the usual order is \$60 |
| **Contextual anomaly** | the observation *in its context* | an order of \$80 at three in the morning, placed from an account created the day before; the same order at noon, from an old account, is ordinary |
| **Collective anomaly** | a group of observations, each one ordinary | fifteen orders of \$20, within ten minutes, on the same account |

In our data, each row is an order, but several columns summarize its context (the age of the account, the number of orders in the last 24 hours): this is how a contextual or collective anomaly is turned into a *point anomaly in a space of good features*. Choosing these features is, here as elsewhere, half the work (chapter 4).

> ⚠️ **An anomaly is not a fraud.** An anomaly is a **statistical** fact ("it is rare"); a fraud is a **business** fact ("it is dishonest"). A loyal customer who buys a \$900 gift is an anomaly that is not a fraud (false alarm); a careful fraudster who orders \$40 worth of goods from an old hacked account is a fraud that is not an anomaly (missed fraud). An anomaly detector only ever produces **leads**: it is the check that settles the matter.

The figure below shows why the problem is hard. The two types of fraud differ from normal orders on several variables, but **the distributions overlap widely**: no single variable is enough.


![Distribution of the amount, of the distance between the addresses, and of the age of the account (logarithmic scales) for normal orders (gray) and the two types of fraud (orange and violet). The frauds are shifted, but their distributions overlap that of the normal orders.](figures/ch06-fraud-types.png)

### 6.1.2 Why supervised learning is not always enough

If we have labels ("fraud" or "normal"), why not simply train a classifier, as in chapter 2? It works, and we will do it in 6.1.4: when labels are plentiful and representative, it is often the **best** solution. But several obstacles arise, and they explain why a whole field of unsupervised methods exists:

1. **The extreme imbalance.** Out of 60,000 orders, 486 are frauds: about **one in 123**. The model sees very few positive examples, and a classifier that answers "normal" everywhere is hardly ever wrong (6.1.3). Chapter 4 (section 4.3) presents the remedies (weighting, resampling).
2. **The delay of the labels.** A fraud is only *confirmed* when the victim disputes the charge, often **one to three months later**. The labels therefore describe the world of two months ago: the model learns the past.
3. **The adversary adapts.** Fraudsters change their methods as soon as they get caught. A model trained on yesterday's frauds recognizes yesterday's frauds.
4. **The frauds never seen before.** A classifier only recognizes what looks like labeled examples. An anomaly detector flags *everything that is unusual*, including a brand new type of fraud.
5. **The labels are biased.** Only orders that were **examined** or **disputed** receive a label; the frauds that were never discovered appear in the data as "normal" (a selection bias, in the sense of Volume II, section 7.1).

None of these difficulties rules out supervised learning; but they justify having **several tools**, knowing how to compare them, and combining them (6.4.5).

### 6.1.3 Accuracy no longer means anything

Imagine a lazy detector that answers "normal" to every order. On our test set, its **accuracy** (the proportion of correct answers) is high:


The accuracy of the lazy detector is **99.19%**: nothing extraordinary there, it is simply the share of normal orders (1 − 0.0081). Yet it detects **no** fraud at all. A measure that gives 99.19% to a useless detector cannot be used to choose a detector.

A second, subtler pitfall concerns the **probability that an alert is correct**. Suppose we have a rather good detector: it spots **80%** of the frauds (recall) and raises a false alarm on only **1%** of the normal orders (false alarm rate). Out of 100,000 orders with one fraud in 123 orders (0.8%), how many alerts are real frauds? By Bayes' theorem (Volume I, section 2.1.6), with $F$ = "the order is a fraud" and $A$ = "the detector raises an alert":

$$P(F\mid A)=\frac{P(A\mid F)\,P(F)}{P(A\mid F)\,P(F)+P(A\mid \bar F)\,P(\bar F)}=\frac{0.80\times0.008}{0.80\times0.008+0.01\times0.992}=\frac{0.0064}{0.01632}\approx 0.39.$$

**Fewer than four alerts in ten are real frauds**, even though the detector is excellent on paper. The reason is the same as for the medical tests of Volume I: when the event is rare, even a low false alarm rate on the immense normal majority produces many more false alarms than true ones. That is why we must reason in terms of **precision** ("among the alerts, what share is correct?"), and not only in terms of error rates.

> 💡 **Remember this for any rare problem.** Accuracy mostly measures the majority class. We need two complementary questions: *"how many of the frauds do we find?"* (**recall**) and *"among the alerts, how many are real frauds?"* (**precision**).

### 6.1.4 A supervised reference model

Before looking at the unsupervised methods, let us set a point of comparison: a **supervised classifier** trained with the labels of the training set. It is the method of chapter 2 (gradient boosting, section 2.4), with **class weighting** to compensate for the imbalance (section 4.3). The details of such a model are those of chapters 2 and 4; here, all we need is to fit it and score the test set:

```python
from sklearn.ensemble import HistGradientBoostingClassifier

model = HistGradientBoostingClassifier(class_weight="balanced", max_iter=150, random_state=0)
model.fit(X_train, y_train)                           # the labels are used here
scores_gbm = model.predict_proba(X_test)[:, 1]        # estimated probability of fraud
```


On the test set, this reference model reaches an area under the ROC curve of **0.971**: a result that looks almost perfect. We will see that this measure is misleading (6.1.5), because reality is much more modest: at the budget of 180 alerts (1% of the orders), **55%** of the alerts are real frauds and **68%** of the test frauds are found.

### 6.1.5 The right measuring tools

A detector produces a **score** (the higher it is, the more suspicious the order); we raise an alert above a threshold. For each threshold, we count four numbers: the true alerts ($TP$), the false alarms ($FP$), the missed frauds ($FN$), and the normal orders let through ($TN$). Here is an example by hand, with 10,000 orders including 80 frauds, and a detector that raises 100 alerts, 40 of them correct:

| | Fraud | Normal | Total |
|---|---:|---:|---:|
| **Alert** | $TP=40$ | $FP=60$ | 100 |
| **No alert** | $FN=40$ | $TN=9{,}860$ | 9,900 |
| **Total** | 80 | 9,920 | 10,000 |

- **Accuracy**: $(40+9{,}860)/10{,}000=99.0\%$ (worse than that of the lazy detector, 99.2%, although this one is far more useful).
- **Precision**: $TP/(TP+FP)=40/100=40\%$: out of ten alerts, four are correct.
- **Recall**: $TP/(TP+FN)=40/80=50\%$: half of the frauds are found.
- **F1 score** (the harmonic mean of the two): $2\times0.4\times0.5/(0.4+0.5)\approx 0.44$.

Precision and recall move in opposite directions when we shift the threshold: lowering the threshold raises recall (we find more frauds) but lowers precision (we raise more false alarms). The **precision-recall curve** (PR curve) traces this tension for all thresholds, and its area is the **average precision** (AP). The **ROC** curve, seen in chapter 5 (section 5.1), plots recall against the false alarm rate, and its area is the AUC.

> ⚠️ **On imbalanced data, the AUC is too optimistic.** The false alarm rate is computed relative to the 59,500 or so normal orders: even 1,000 false alarms are only about 2% of that total, and the ROC curve stays glued to the upper left corner. Precision, on the other hand, is computed relative to the **alerts**: 1,000 false alarms swamp the few hundred true ones. The PR curve is therefore much harsher, and so more informative. A **random** detector has an AUC of 0.5 but an AP equal to the prevalence (here 0.008): the AP is read against this floor.


![The same supervised detector, seen through the ROC curve (left) and through the precision-recall curve (right). The AUC of 0.971 suggests an almost perfect detector, whereas precision drops as soon as we want to find more than half of the frauds. The orange point is the operating point at the budget of 180 alerts.](figures/ch06-pr-roc.png)

The same detector gets an AUC of **0.971** and an AP of **0.646**. At the budget of 180 alerts, we have only 99 true alerts and 81 false ones: the false alarm rate is just **0.45%** (which looks negligible on the ROC curve), whereas **45% of the alerts are false** (which is what matters to the owner). It is the PR curve that tells the operational truth.

Three measures are used throughout the chapter, with a detector evaluated **at a fixed budget**:

- the **AP** (average precision), which summarizes the whole PR curve;
- the **precision at $k$**: the share of real frauds among the $k$ most suspicious orders, where $k$ is the number of frauds in the test set;
- the **recall at the budget**: the share of the frauds found among the 180 alerts (1% of the orders), broken down by type of fraud.

### 6.1.6 From score to money

The alert budget is a constraint of the owner, not a law of nature. The right number of alerts depends on the **costs**. Let us make simple assumptions:

- an undetected fraud **costs the amount of the order** (refund and lost goods);
- an alert **costs \$4** of checking (whether the order is fraudulent or not, someone has to look at it);
- a detected fraud is blocked: it costs nothing more than its check.

If we raise the $n$ most suspicious alerts, the total cost is the sum of the amounts of the frauds that slip through the net, plus $4n$. We can plot this cost as a function of $n$:


![Total cost (missed frauds plus checks) as a function of the number of alerts examined, with the supervised detector. With no alert at all, the shop loses the full amount of the frauds. The cost goes through a minimum, then climbs again when the checks cost more than the frauds they find.](figures/ch06-cost.png)

With no alert at all, the frauds of the test set cost **\$14,404**. With the 180 alerts of the budget, the cost falls to **\$5,230**; it is lowest at **461 alerts** (about 2.6% of the orders), at **\$4,453**, or **69% less** than without a detector. Beyond that, each additional alert costs more (\$4) than it brings in (the further down the list we go, the less likely the alerts are to be frauds).

Two remarks about this curve. It depends entirely on the **assumptions** (the cost of a check, the cost of a missed fraud): the owner knows them better than the modeler, and we have to ask her. And it tells us where to stop: a threshold is chosen on the **cost**, not on an abstract statistical measure (chapter 5, section 5.1, discusses the choice of a threshold for a classifier).

> ✅ **Key takeaways.**
> - An anomaly is a statistical fact ("it is rare"); a fraud is a business fact. The detector produces ranked **leads**, which we then check.
> - Supervised learning is often the best choice when labels are plentiful; it suffers from the imbalance, the delay of the labels, the adaptation of the fraudsters, and brand new frauds.
> - **Accuracy is useless** (99.19% for a detector that detects nothing). We need **precision** and **recall**, summarized by the PR curve and the **AP**, compared with the floor given by the prevalence.
> - The ROC curve is too optimistic when positive cases are extremely rare.
> - A threshold is chosen by comparing the **costs** (missed fraud versus check).

> 📒 **Practice.** Workbook, chapter 6: application 6.1, exercises 6.1 to 6.4.


## 6.2 Statistical methods, distances, and densities

The oldest methods of anomaly detection rest on a simple idea: **an observation is suspicious if it is far from the others**. The whole art lies in defining "far". This section presents four increasingly refined definitions: the distance **to the median**, the distance that **takes correlations into account** (Mahalanobis), the distance **to the nearest neighbors**, and the distance **relative to the local density** (LOF). These methods never use the label: they learn what a "normal" order is from the features alone.


### 6.2.1 The z-score, and why it sometimes has to be made robust

The **z-score** of a value $x$ measures its distance from the mean in standard deviations: $z=(x-\bar x)/s$. A value whose $|z|$ exceeds 3 is considered abnormal. But the mean and the standard deviation are themselves **sensitive to anomalies**.

Take seven order amounts from the same account: 12, 15, 14, 13, 16, 15, and **480** dollars. The mean is \$80.70 and the standard deviation \$176.10: the anomaly has inflated the two measures that were supposed to spot it. Its z-score is only $(480-80.7)/176.1=\mathbf{2.27}$, **below the usual threshold of 3**: the classical z-score does not see the \$480 order. This is the phenomenon of **masking**: the anomaly hides behind its own influence.

The remedy is to replace the mean with the **median** and the standard deviation with the **median absolute deviation** (MAD):

$$\mathrm{MAD}=\operatorname{median}\bigl(|x_i-\operatorname{median}(x)|\bigr),\qquad z^{\text{rob}}=\frac{x-\operatorname{median}(x)}{1.4826\ \mathrm{MAD}}.$$

On our seven amounts: the median is 15, the absolute deviations from 15 are 3, 0, 1, 2, 1, 0, and 465, sorted 0, 0, 1, 1, 2, 3, 465, with median **1**. The MAD is 1 and the robust z-score of 480 is $465/(1.4826\times1)\approx\mathbf{314}$: the anomaly jumps out. The median and the MAD hardly move when we add an extreme value: they are said to be **robust**.

> 📐 **Where does the constant 1.4826 come from?** It makes the MAD comparable to a standard deviation. For a normal distribution $\mathcal N(\mu,\sigma^2)$, half of the values lie within $a\sigma$ of the median, where $a$ satisfies $P(|Z|\le a)=\tfrac12$, that is, $a=\Phi^{-1}(0.75)\approx 0.6745$. So $\mathrm{MAD}\approx0.6745\,\sigma$ and $\sigma\approx\mathrm{MAD}/0.6745=1.4826\ \mathrm{MAD}$.


**Several variables.** Our orders have ten features. For a continuous or count variable, we compute the z-score of each variable, then add up the absolute values: a fraud that is *moderately* strange on several variables gets a high score, even if no single variable exceeds the threshold. Binary variables (unknown device, foreign IP) have no meaningful z-score; here we use only the six continuous or count variables: amount, distance between the addresses, number of orders in the last 24 hours, age of the account, time since the last order, and number of items (on a logarithmic scale for the amount, the distance, the age of the account, and the time since the last order, because they are very skewed: chapter 4, section 4.1).

> ⚠️ **The zero-MAD pitfall.** If more than half of the values are equal (and therefore equal to the median), the MAD is **zero** and the robust z-score is undefined. This is exactly the case of the number of orders in the last 24 hours: **74%** of the orders have no other order from the same account in the previous 24 hours, so the median is 0 and the MAD is 0. If we ignore this variable (or leave it at zero), the "robust" detector becomes blind to **bursts of orders**, which are precisely the sign of account takeovers. A classical solution, when the MAD is zero, is to use the **mean absolute deviation** from the median multiplied by 1.2533 (the constant that makes it comparable to a standard deviation for a normal distribution: $E|X-\mu|=\sigma\sqrt{2/\pi}$, so $\sigma\approx1.2533\,E|X-\mu|$).


The three variants give **very different** results (average precision AP, and share of the frauds of each type found among the 180 alerts):

| z-score (sum of the deviations) | AP | recall type 1 | recall type 2 |
|---|---:|---:|---:|
| classical | 0.433 | 0.46 | 0.48 |
| robust, MAD only | 0.296 | 0.57 | 0.17 |
| robust, with fallback | 0.331 | 0.22 | 0.60 |

We should not conclude that "robust" is a flaw, but that **choosing the scale amounts to choosing the weight of each variable**. The MAD alone ignores bursts of orders (the variable with zero MAD): it finds type 1 frauds (new account) well but few of type 2 (account takeover). The fallback gives bursts a narrow scale (0.38, against 0.8 to 1.5 for the other variables): the slightest excess of orders weighs heavily, account takeovers stand out, and type 1 frauds fade into the background. The classical z-score, with its wide scales, balances the two. Here the contamination (0.8%) is too low to distort the mean and the standard deviation noticeably, which explains why the classical version does well. Robustness is an **insurance policy**: it costs a little when there is no accident, and it saves you when there is one.

One fundamental flaw remains: the z-score looks at **each variable separately**. An order can have an ordinary amount, an ordinary hour, and an ordinary distance, and still be unusual because of the **combination** (for example, a small amount, at night, from a two-day-old account). The next section takes these relationships into account.

### 6.2.2 The Mahalanobis distance

Consider two correlated variables, for example the amount and the number of items: large orders usually contain more items. A point (large order, few items) is unusual *because it goes against the correlation*, without being extreme on any variable. The Euclidean distance does not see it; the **Mahalanobis distance** does, because it measures the deviation while taking the shape of the cloud into account:

$$d_M^2(x)=(x-\mu)^\top\Sigma^{-1}(x-\mu),$$

where $\mu$ is the vector of means and $\Sigma$ the covariance matrix.

**Worked by hand.** Two standardized variables (mean 0, variance 1) with correlation $\rho=0.9$: $\Sigma=\begin{pmatrix}1&0.9\\0.9&1\end{pmatrix}$, with inverse $\Sigma^{-1}=\dfrac{1}{0.19}\begin{pmatrix}1&-0.9\\-0.9&1\end{pmatrix}$ (the determinant is $1-0.81=0.19$). Let us compare two points at the same Euclidean distance from the origin:

- $x=(2,\,2)$, which follows the correlation: $d_M^2=\dfrac{1}{0.19}\bigl(4-2\times0.9\times4+4\bigr)=\dfrac{0.8}{0.19}\approx\mathbf{4.21}$;
- $x=(2,\,-2)$, which goes against it: $d_M^2=\dfrac{1}{0.19}\bigl(4+2\times0.9\times4+4\bigr)=\dfrac{15.2}{0.19}=\mathbf{80}$.

Both points are at Euclidean distance $\sqrt 8$ from the origin, but one is perfectly ordinary and the other extremely rare. Mahalanobis says that the first is inside the cloud and the second far outside it.

> 📐 **Why this formula, and which threshold?** Write the Cholesky decomposition $\Sigma=LL^\top$ and set $y=L^{-1}(x-\mu)$. If $x\sim\mathcal N(\mu,\Sigma)$, then $y\sim\mathcal N(0,I_p)$: we have "whitened" the variables, which become independent with variance 1. Now $y^\top y=(x-\mu)^\top L^{-\top}L^{-1}(x-\mu)=(x-\mu)^\top\Sigma^{-1}(x-\mu)=d_M^2$. It is therefore a sum of $p$ squares of independent standard normal variables, which follows a **$\chi^2$ distribution with $p$ degrees of freedom**. A point is "to be rejected" at the 99.9% level if $d_M^2$ exceeds the 0.999 quantile of this distribution: 13.8 for $p=2$, 29.6 for $p=10$ (our ten features).

This theory assumes Gaussian data, which is not the case of our orders (some variables are binary, others very skewed). On the test set, **2.3%** of the normal orders exceed the threshold of 29.6, whereas the theory would predict 0.1%. The theoretical threshold is therefore **not calibrated**; we do not use it to decide, but we do use the distance to **rank** (we keep the 180 orders with the largest distance).


**Masking, again.** The mean $\mu$ and the covariance $\Sigma$ are **estimated on the data**, and therefore distorted by the anomalies themselves. When anomalies are numerous or clustered, they inflate $\Sigma$ and their distances shrink. The **minimum covariance determinant** estimator (MCD) computes $\mu$ and $\Sigma$ on the subset of $h\approx90\%$ of the points whose covariance has the smallest determinant: the points that stretch the cloud are left out. The figure shows the effect on a simulated example where 20% of the points form a distant group.


![A simulated example: 800 correlated normal points (gray) and 200 contaminating points (red). The classical ellipse (orange), estimated on all the points, is stretched towards the contaminating points and swallows them; the robust MCD ellipse (blue) hugs the normal points and leaves the contaminating points outside.](figures/ch06-masking.png)

The classical ellipse, stretched by the contaminating points, **swallows them**: **none** of them (0%) exceeds the threshold, against 100% with the robust estimator. On our transactions, however, frauds make up only 0.8% of the data: there is no masking to fear, and the robust estimator does not add much (average precision of 0.410 against 0.382 for the classical version, with a much longer computing time). **Robustness has a cost, which is worth paying only if the contamination justifies it**: the more numerous or clustered the anomalies are in the training data, the more necessary it becomes.


### 6.2.3 The nearest neighbors

The Mahalanobis distance assumes a single cloud with an elliptical shape. Real data often have several groups, curved shapes, empty areas. The idea of the **nearest neighbors** frees itself from any shape: *an order is suspicious if its neighbors are far away*. For each order, we compute the **average distance to its $k$ nearest neighbors** in a reference sample of orders (assumed to be mostly normal); the larger it is, the more isolated the order.

The number of neighbors $k$ is a **setting**. With $k=1$, a single close neighbor is enough to "clear" an order, and the score is noisy; with a very large $k$, we compare the order with the whole mass of orders, and lose the fine detail. We choose it **on the validation set** (never on the test set), among 1, 3, 5, 10, 30, and 100:

```text
   k   validation AP   test AP
   1           0.261     0.303
   3           0.321     0.378
   5           0.350     0.411
  10           0.382     0.444
  30           0.400     0.460
 100           0.399     0.448
k chosen on the validation set: 30
```


The average precision on the validation set goes from 0.261 for $k=1$ to **0.400 for $k=30$**, then levels off (0.399 for $k=100$): we keep $k=30$. The test set ranks the settings in the same way (0.303 for $k=1$, 0.460 for $k=30$), which is reassuring about the choice.

```python
from sklearn.neighbors import NearestNeighbors

neighbors = NearestNeighbors(n_neighbors=k_knn).fit(Z_train[reference])  # 10,000 reference orders, standardized features
distances, _ = neighbors.kneighbors(Z_test)
score_knn = distances.mean(axis=1)                                       # average distance to the k nearest neighbors
```


A few points of method:

- **The features must be on comparable scales** (chapter 4, section 4.1): otherwise, the feature with the largest scale decides the distances on its own. Standardization is the default choice, and we apply it to all the detectors of this chapter so as to compare them on an equal footing. Yet it is not always the best choice: here our features have already been put on a logarithmic scale and have similar spreads, whereas the two binary features (foreign IP, unknown device) have a small standard deviation (0.20 and 0.30, against 0.56 to 1.22 for the others): standardizing **multiplies them by 5 and 3.3** and gives them a much greater weight in the distance. With the raw features, the average precision of the same neighbors rises to **0.511** (against 0.460); by standardizing only the continuous features and leaving the two binary ones as 0/1, we get **0.513**, which confirms the explanation. Application 6.3 of the workbook reproduces these calculations.
- **The computing cost.** Comparing each order with all the others is quadratic; we use a **reference sample** of 10,000 orders, which is enough to describe normal behavior (application 6.3 shows that the average precision goes from 0.37 with 500 reference orders to 0.46 with 2,000, then improves only slowly, up to 0.48 with 20,000). Index structures (trees, approximate neighborhood graphs) speed up the calculation when the dimension is modest.

This very simple method reaches an average precision of **0.460** on the test set, and finds **69%** of the type 2 frauds in the 180 alerts (against 26% of those of type 1). It rests on very few assumptions, and this is one of the reasons why it remains an excellent first try.

### 6.2.4 The local outlier factor (LOF)

One limitation of the distances to the neighbors: they assume that the **density is the same everywhere**. Imagine two groups of customers, one very concentrated (very regular buying habits) and the other very spread out. A point located 1.3 units from the center of the concentrated group is a **real anomaly for that group**, but its distance to its neighbors is *smaller* than that of many ordinary points of the spread-out group. A global distance drowns it.

The **LOF** (*Local Outlier Factor*) compares the density around a point with that of its neighbors. Here are the definitions, for an integer $k$:

1. the **$k$-distance** $d_k(p)$: the distance from $p$ to its $k$-th nearest neighbor; $N_k(p)$ is the set of its $k$ nearest neighbors;
2. the **reachability distance** of $p$ from $o$: $\operatorname{rd}_k(p,o)=\max\{d_k(o),\,d(p,o)\}$ (we never go below the $k$-distance of the neighbor, which smooths out the fluctuations);
3. the **local reachability density**: $\operatorname{lrd}_k(p)=\Bigl(\dfrac{1}{|N_k(p)|}\sum_{o\in N_k(p)}\operatorname{rd}_k(p,o)\Bigr)^{-1}$, the inverse of the average reachability distance;
4. the **outlier factor** $\mathrm{LOF}_k(p)=\dfrac{1}{|N_k(p)|}\sum_{o\in N_k(p)}\dfrac{\operatorname{lrd}_k(o)}{\operatorname{lrd}_k(p)}$: the ratio between the density of the neighbors and that of $p$.

A $\mathrm{LOF}$ close to **1** means that $p$ is as dense as its neighbors; a $\mathrm{LOF}$ **well above 1** means that $p$ is more isolated than its neighbors.

**Worked by hand: six points on a line**, at positions $0,\ 1,\ 3,\ 4.4,\ 6.1,\ 10$, with $k=2$. The table gives, for each point, its two neighbors, its 2-distance, its density, and its LOF (computed row by row with the formulas above, then checked with `scikit-learn`):

```text
position   neighbors (positions)   2-distance   lrd density   LOF
    0.0   [1.0, 3.0]                  3.0        0.4000   1.176
    1.0   [0.0, 3.0]                  2.0        0.4000   1.176
    3.0   [4.4, 1.0]                  2.0        0.5405   0.733
    4.4   [3.0, 6.1]                  1.7        0.3922   1.220
    6.1   [4.4, 3.0]                  3.1        0.4167   1.119
   10.0   [6.1, 4.4]                  5.6        0.2105   1.921
(check: same LOFs as scikit-learn)
```

How to read it: the point at position **10**, isolated at the end of the line, has a LOF of **1.92**; the points in the middle of the group (3, 4.4, and 6.1) have LOFs fairly close to 1 (0.73, 1.22, and 1.12); point 3, which is well surrounded, is even denser than its neighbors (0.73).


![Six points on a line. The area of each disk is proportional to the square of the outlier factor (LOF): the isolated point at 10 has the highest LOF (1.92).](figures/ch06-lof-toy.png)

Now for the advantage of the LOF over the distance to the neighbors, on a simulated example: a concentrated group of 200 points (standard deviation 0.25), a spread-out group of 100 points (standard deviation 1.5), and a point **added 1.3 units** from the center of the concentrated group (orange circle).


![Two groups of different densities. The points are colored by the average distance to the neighbors (left) or by the LOF (right); the darker the color, the higher the score. The point added near the concentrated group (orange circle) is drowned among the points of the spread-out group on the left, and it is the most abnormal on the right.](figures/ch06-lof-densities.png)

According to the distance to the neighbors, the added point only comes in **26th place** out of 301: the points of the spread-out group, naturally further from one another, dominate it (the largest distance in the spread-out group exceeds 4). According to the LOF, it comes **first**, with a LOF of about 5: relative to its neighbors, it is five times less dense.

The LOF also depends on a setting $k$, and much more so than the plain neighbors. We choose it on the validation set, among 10, 30, 100, and 300:

```text
   k   validation AP   test AP
  10           0.114     0.113
  30           0.243     0.306
 100           0.408     0.471
 300           0.433     0.492
k chosen on the validation set: 300
```

The average precision on the validation set goes from **0.114** for $k=10$ to **0.433** for $k=300$: a carelessly tuned LOF is a very poor detector, a well-tuned LOF is one of the best. The reason is that the "local" density estimated with few neighbors is very noisy; with 300 neighbors, it becomes stable. The best $k$ is at the edge of the grid: a wider grid might have done better, which we have not explored.

```python
from sklearn.neighbors import LocalOutlierFactor

lof = LocalOutlierFactor(n_neighbors=k_lof, novelty=True).fit(Z_train[reference])
score_lof = -lof.score_samples(Z_test)               # novelty=True: we score new points
```


On our transactions, the LOF tuned to $k=300$ reaches an average precision of **0.492** on the test set, better than the plain neighbors (0.460); it finds **52%** of the type 1 frauds and **49%** of those of type 2. The LOF spots orders that are isolated *relative to their neighborhood*, which suits frauds that depart locally from the usual habits without being extreme in absolute terms.

### 6.2.5 What these methods see, and what they miss

All the methods of this section are fitted without labels, on the same training set (or on a sample of it). The table summarizes their performance on the test set.

```text
                                  AUC     AP  precision at k  recall type 1  recall type 2
Classical z-score               0.939  0.433           0.452          0.457          0.477
Robust z-score (with fallback)  0.930  0.331           0.342          0.222          0.600
Mahalanobis                     0.946  0.382           0.356          0.198          0.615
Robust Mahalanobis (MCD)        0.949  0.410           0.404          0.235          0.677
Nearest neighbors (k = 30)      0.959  0.460           0.432          0.259          0.692
LOF (k = 300)                   0.944  0.492           0.493          0.519          0.492
```

Two lessons, which section 6.4.5 will take up again with the methods that follow:

1. **Each method defines "normal" differently**, and therefore finds different frauds. Mahalanobis and the neighbors (with 69%) mostly find type 2 and little of type 1 (from 20 to 26%); the classical z-score balances them (0.46 and 0.48); and the LOF tuned to $k=300$ finds the two types in roughly equal shares (52% and 49%). There is no "best method" in absolute terms.
2. **The tuning matters as much as the method.** The LOF goes from an average precision of 0.11 (with 10 neighbors) to 0.49 (with 300); the plain neighbors vary from 0.30 to 0.46 depending on $k$. No setting is universal, and without labels we cannot know which one is suitable: that is why we keep a **labeled validation set**, even a small one, for tuning, and a test set for judging.

> ✅ **Key takeaways.**
> - The **z-score** judges each variable on its own; the mean and the standard deviation are distorted by the anomalies (**masking**): the median and the **MAD** (constant 1.4826) are robust. Beware of the **zero MAD** (more than half of the values identical).
> - The **Mahalanobis distance** $d_M^2=(x-\mu)^\top\Sigma^{-1}(x-\mu)$ takes correlations into account; under the Gaussian assumption it follows a $\chi^2_p$. The robust version (MCD) is only useful if the contamination is substantial.
> - The **distance to the $k$ nearest neighbors** assumes no shape; it needs features on comparable scales and a $k$ **chosen on a validation set**.
> - The **LOF** compares the density of a point with that of its neighbors: it detects **local** anomalies when densities vary; it is **very sensitive to $k$** (average precision from 0.11 to 0.49 depending on the setting).
> - None of these methods is the best everywhere; each has its favorite frauds.

> 📒 **Practice.** Workbook, chapter 6: applications 6.2 and 6.3, exercises 6.5 to 6.7.


## 6.3 The isolation forest

The methods of the previous section first describe what is **normal** (a center, a covariance, a density), then declare abnormal whatever departs from it. They do unnecessary work: our aim is not to describe normal orders well, but to spot the rare ones that are not normal. The **isolation forest** (Liu, Ting, and Zhou, 2008) tackles the problem the other way round: instead of describing what is normal, it measures **how easily each point can be isolated**.


### 6.3.1 The idea: isolate rather than describe

Here are eight values: seven close to one another (2, 3, 3.5, 4, 4.5, 5, 5.5) and one very far away (30). Let us play a game: we draw a **random cut** between the minimum and the maximum, which splits the values into two groups; we keep the group that contains the value under study, we start again, and we count the number of cuts needed to **leave it alone**.

- For the value 30, the first cut isolates it as soon as it falls between 5.5 and 30: this happens with probability $(30-5.5)/(30-2)=\mathbf{87.5\%}$. **One or two cuts** are enough.
- For the value 4, in the middle of the group, it usually takes **five cuts**: it is surrounded by neighbors that have to be pushed aside one by one.

By repeating this game with 5,000 sequences of random cuts, we get the average number of cuts needed to isolate each value:

```text
value   average cuts to isolate it
  2.0    2.95
  3.0    4.19
  3.5    4.70
  4.0    4.76
  4.5    4.70
  5.0    4.40
  5.5    3.55
 30.0    1.14
probability that 30 is isolated by the 1st cut (simulation): 0.869 ; exact calculation: 0.875
```

The value 30 is isolated in **1.14 cuts** on average, against 4.4 to 4.8 for the central values. **Anomalies are few and different: they are isolated quickly.** That is the whole principle of the method: the average length of the "path" that leads to an observation is a measure of abnormality, without our ever having had to describe what normality is.

> 💡 **Why it works.** Normal points lie in dense regions: it takes many cuts to separate them from their neighbors. An isolated point has empty space around it: almost any cut separates it from the rest.

### 6.3.2 The path length and the anomaly score

This idea extends to several variables: at each step, we choose **a variable at random**, then a **random cut** between the minimum and the maximum of that variable in the current group. We repeat until each point is alone (or until a maximum height is reached). The result is an **isolation tree**; the **path length** $h(x)$ of a point $x$ is the number of cuts that isolate it. A **forest** of many trees, each built on a subsample, gives an average length $E[h(x)]$.

To turn this length into a score that is comparable from one dataset to another, we normalize it. An isolation tree with $n$ points has the same structure as a **binary search tree**, in which the average length of a path is known. It is that of an unsuccessful search, namely

$$c(n)=2H(n-1)-\frac{2(n-1)}{n},\qquad H(i)\approx\ln(i)+0.5772\ \ (\text{Euler's constant}),$$

where $H(i)$ is the $i$-th harmonic number. We then define the **anomaly score**

$$\boxed{\ s(x,n)=2^{-E[h(x)]/c(n)}\ }$$

The score is always between 0 and 1, and reads as follows:

- if $E[h(x)]$ is **very small** (isolated almost immediately), $s\to 1$: strong anomaly;
- if $E[h(x)]=c(n)$ (an average point), $s=2^{-1}=\mathbf{0.5}$: nothing special;
- if $E[h(x)]$ is **large** (deeply buried), $s\to 0$: a very normal point.

```text
n      c(n)
    2   1.000
    8   3.296
   16   4.696
   64   7.472
  256  10.245
 1000  12.970

score for n = 256 (c = 10.24): {'E[h] = 2': 0.873, 'E[h] = 4': 0.763, 'E[h] = 10.2': 0.502, 'E[h] = 20': 0.258}
```

For $n=256$ points, $c(256)\approx10.2$: a point isolated in 2 cuts has a score of 0.87, a point isolated in 4 cuts 0.76, an average point 0.50, and a point that takes 20 cuts to isolate 0.26.

> ⚠️ **An approximation, not an identity.** The normalization $c(n)$ is an *analogy* with search trees (this is the argument of the original paper). Our cuts are drawn uniformly between the minimum and the maximum, and not according to the ranks, which slightly changes the structure of the trees. By directly simulating uniform cuts on samples of $n$ normal values, we find an average depth slightly greater than $c(n)$ (7 to 10% more, for $n=8$, 64, and 256). This does not change the **order** of the scores, which is what we use to rank the alerts; only the balance point at 0.5 is slightly shifted.


### 6.3.3 From the tree to the forest

In practice, the isolation forest builds **$t$ trees** (200 in our trials). Each one is built on a **small subsample** of $\psi$ points drawn at random (256 by default), with a maximum height of $\lceil\log_2\psi\rceil=8$: there is no point in growing the tree deeper, since anomalies are isolated well before that. These choices give it three valuable properties:

- **It computes no distance** and estimates neither a mean nor a covariance: its building cost hardly depends on the size $n$ of the dataset (each tree uses only $\psi$ points), and scoring one point costs $t\log\psi$ operations. It scales to millions of rows.
- **Subsampling protects it from masking and from *swamping***: with few points per tree, anomalies are no longer drowned in dense regions of neighboring normal points, and normal points are no longer mistaken for anomalies because they lie next to them.
- **It is invariant to linear changes of scale** of each variable (the cut is drawn within the range of the variable), but not to nonlinear transformations such as the logarithm: that is why our very skewed variables (amount, distance, account age, time since the last order) are put on a logarithmic scale first (chapter 4, section 4.1).

The choices of $t$ and $\psi$ matter. Here is the average precision (AP) obtained on the test set for different values, averaged over three seeds:

```text
number of trees (psi = 256): {10: 0.216, 50: 0.318, 200: 0.366}
size of the subsample psi (100 trees): {32: 0.287, 64: 0.3, 256: 0.355, 1024: 0.373, 4096: 0.398}
```

With too few trees (10), the score is noisy; beyond 100 trees, we gain little. As for the subsample, here, **the larger, the better** (from 0.29 for $\psi=32$ to 0.40 for $\psi=4096$): the value of 256 recommended by the original paper is a reasonable default, not an optimum. As always, these settings are better decided with a few labels to evaluate them.

### 6.3.4 The contamination parameter and the threshold

The forest produces a **score**, not a decision. To decide, `scikit-learn` offers a `contamination` parameter: the assumed proportion of anomalies in the data. It sets the **threshold** at the corresponding quantile of the training scores. Its default value, `"auto"`, uses a fixed threshold (a score of 0.5) taken from the original paper.


On our data, the default threshold raises an alert on **20.5%** of the orders (3,699 alerts): we find **92.5%** of the frauds, but precision falls to **3.6%**, and the owner would be buried under the checks. By setting `contamination = 0.0081` (the true proportion of frauds), we get 150 alerts, with a precision of **34%** and a recall of **35%**.

This example says something important: **the contamination is not a statistical parameter that the data reveal, it is an operational choice.** In practice we do not know the proportion of frauds; what we do know is the **alert budget** we can handle. That is why we always rank the orders by score and keep the 180 most suspicious (1% of the test set), rather than trusting a theoretical threshold.

### 6.3.5 On our transactions

```python
from sklearn.ensemble import IsolationForest

forest = IsolationForest(n_estimators=200, random_state=0).fit(Z_train)  # no labels
isolation_score = -forest.score_samples(Z_test)                          # score s: higher = more abnormal
```


![Left, the small example with eight values: average number of cuts needed to isolate each one (the value 30, in red, is isolated in about one cut). Right, the distribution of the isolation forest scores on the test set for normal orders (gray) and the two types of fraud; the dashed line marks the threshold that keeps 180 alerts.](figures/ch06-isolation.png)

The isolation forest reaches an average precision of **0.332**: well below the neighbors (0.460) and the LOF (0.492), and a little below Mahalanobis (0.382). Its strength is that it is **fast and needs no delicate tuning**. But as the figure on the right shows, its scores separate **type 2** frauds well (their average score of 0.626 is well above that of normal orders, 0.459) and **type 1** frauds much less well (0.555): 68% of the type 2 frauds are in the 180 alerts, against only 12% of those of type 1.

Why this difference? It is not for lack of extreme values: the check above shows that **78%** of the type 1 frauds have at least one feature more than 3 standard deviations out (against 89% for type 2 and 10% for normal orders), and that on average they are more than 1.5 standard deviations out on 3 features (3.6 for type 2). Both types are therefore quite far from normal, type 2 a little more so. We have **not demonstrated** why this is enough to place type 2 frauds much higher in the ranking of the forest. One hypothesis, which we have not tested, is that the features typical of type 2 (unknown device, foreign IP address, bursts of orders) are rare and take discrete values, so that a single cut is enough to isolate them, whereas those of type 1 (amount, distance) have heavy tails that make many **normal** orders almost as easy to isolate. The only established fact is empirical: on these data, the forest ranks type 2 well and type 1 badly.

> ✅ **Key takeaways.**
> - The isolation forest measures **how easily** a point can be isolated by random cuts: anomalies, being rare and different, are isolated quickly.
> - The score $s=2^{-E[h(x)]/c(n)}$ is 0.5 for an average point and tends to 1 for an anomaly; $c(n)=2H(n-1)-2(n-1)/n$ is an approximate normalization.
> - It is **fast**, with no distance and no distributional assumption, and it scales thanks to subsampling.
> - The **contamination** is an operational choice (the alert budget), not a statistical truth: the default threshold can give thousands of false alarms.
> - Its quality depends on the nature of the anomalies: here it finds type 2 frauds well and type 1 frauds badly.

> 📒 **Practice.** Workbook, chapter 6: application 6.4, exercises 6.8 and 6.9.


## 6.4 Autoencoders, and a comparison of the methods

The isolation forest measures how easy it is to *isolate* a point. An **autoencoder** follows the opposite logic: it learns to *reproduce* its inputs after compressing them, and we call abnormal whatever it fails to reproduce. This section presents the idea, its exact link with PCA, an example with `scikit-learn`, and its pitfalls. It ends with the **honest comparison** of all the methods of the chapter.


### 6.4.1 The idea: compress, then reconstruct

An **autoencoder** is a neural network made of two parts:

- an **encoder** $f$ that turns an order $x\in\mathbb R^p$ into a small summary $z=f(x)\in\mathbb R^q$ with $q<p$ (the **bottleneck**);
- a **decoder** $g$ that reconstructs $\hat x=g(z)$, of the same size as $x$.

It is trained to minimize the **reconstruction error** $\sum_i\lVert x_i-g(f(x_i))\rVert^2$ on data, **without any label**. Since the bottleneck is narrow, the network cannot copy its inputs: it has to retain what is **typical** (the regularities of most orders). A normal order is reconstructed well, with a small error. An order that does not follow these regularities is reconstructed badly: its **reconstruction error** is large, and that is our **anomaly score**.

> 💡 **The portrait artist.** An artist who is shown a face for three seconds remembers the usual features (two eyes, a nose, a mouth) and draws an average face that looks right. If the face has three eyes, the drawing will not reproduce them: the gap between the face and the drawing gives the anomaly away. This only works if the artist's memory is **limited**: with a perfect memory, they would copy the third eye too.

### 6.4.2 PCA is a linear autoencoder

If the encoder and the decoder are **linear**, finding the best matrices amounts to finding the rank-$q$ approximation of the data table that is closest in the least squares sense. The **Eckart-Young theorem** (Volume I, section 1.1.4 on the singular value decomposition) says that this best approximation is the projection onto the first $q$ principal directions: this is exactly **PCA** (Volume II, section 3.1, and in particular 3.1.7 on compression and reconstruction). A linear autoencoder is therefore nothing but a PCA; nonlinear autoencoders generalize it to curved surfaces.

**Worked by hand.** Let us go back to the two standardized variables with correlation $\rho=0.9$ of section 6.2.2. The principal directions are $(1,1)/\sqrt2$ (variance $\lambda_1=1.9$) and $(1,-1)/\sqrt2$ (variance $\lambda_2=0.1$). With a single component ($q=1$), each point is reconstructed by its projection onto $(1,1)/\sqrt2$.

- The point $x=(2,2)$ is **on** this direction: its reconstruction is exact, **error 0**.
- The point $x=(2,-2)$ is **perpendicular** to it: the projection is zero, the reconstruction is the origin, and the squared error is $\lVert x\rVert^2=8$. Its coordinate on the second direction is $y_2=(2+2)/\sqrt2=2.83$, hence $y_2^2=8$.

This is the same verdict as Mahalanobis (section 6.2.2, where the two points had squared distances 4.21 and 80), and the link is exact: $d_M^2=\sum_j y_j^2/\lambda_j$, which for the second point gives $8/0.1=80$. The reconstruction error of PCA keeps only the components that were **left out**, **without dividing them by their variance** ($8$ instead of $80$). The Mahalanobis distance weights them by the inverse of their variance: it is more sensitive to the small directions.

Let us apply this to our transactions, reconstructing them with $k=1$ to $9$ components. The number of components plays the role of the size of the bottleneck; we **choose it on the validation set**, and then look at what the test set gives:


The result is counterintuitive: **the best PCA is the one that keeps a single component**, and the quality collapses after that (on the test set, the average precision goes from 0.39 for one component to 0.14 for two, then to 0.02-0.06 for three or more, against a floor of 0.008). The validation set chooses the same value, one component, even though it explains only **12.8%** of the variance: our ten features are weakly correlated with one another, so there is little linear structure to compress, and the reconstruction error with one component is almost the sum of the squares of the ten standardized features, that is, a distance to the center (close to the classical z-score of section 6.2.1). With few components, the reconstruction error aggregates many directions: it is large as soon as the order departs from the main pattern. With more components, the model becomes able to reconstruct the **directions in which the frauds lie** as well: the anomaly "hides" in the learned subspace. This is the **central pitfall of reconstruction**: *a model that is too rich also reconstructs the anomalies*, so its capacity must be **constrained**.

### 6.4.3 A nonlinear autoencoder with `scikit-learn`

`scikit-learn` has no autoencoder library, but a regression neural network (`MLPRegressor`) trained to predict **its own inputs** is one: hidden layers of decreasing then increasing sizes, with a bottleneck in the middle. The network below has three hidden layers of 6, 3, and 6 neurons (a bottleneck of 3 for 10 features):

```python
from sklearn.neural_network import MLPRegressor

ae = MLPRegressor(hidden_layer_sizes=(6, 3, 6), activation="tanh", max_iter=100, random_state=0)
ae.fit(Z_train[reference], Z_train[reference])                     # learn to reconstruct its own inputs
error = ((ae.predict(Z_test) - Z_test) ** 2).sum(axis=1)           # reconstruction error = anomaly score
```

Three choices of method deserve attention:

- **The training data are contaminated.** The network is trained on orders that contain about 0.8% of frauds. As long as they are rare, it treats them as noise and does not learn them; if they were numerous, it would learn to reconstruct them.
- **The features must be standardized**, otherwise the features with the largest scale dominate the reconstruction error.
- **The architecture is a setting that must not be tried out on the test set.** It is very tempting to try several sizes, look at which one gives the best average precision on the test set, and present it as the result. This is exactly the methodological mistake that chapter 1 condemns (section 1.4): the test set would have been used to choose, so it would no longer measure anything. We therefore use the **validation set** defined above.

We compare five architectures, each trained with **four random seeds** (the result of a network depends on its initialization), on the reference sample. For each seed, the reconstruction error is scaled with the mean and the standard deviation of the error **on the validation set** (no information from the test set), then the four scores are averaged: this is a small **committee** of networks.


![Left: average precision of PCA by number of components kept, on the validation set (orange, dashed) and the test set (blue). Right: average precision of five autoencoder architectures: the small gray points are the four individual seeds (test set), the blue diamond is the committee of four networks (test), and the empty orange diamond is the same committee on the validation set.](figures/ch06-autoencoder.png)

What the figure on the right shows is instructive and **cannot be summed up in a simple rule**:

- **The seeds matter.** For the architecture (6, 3, 6), the average precision of the four networks ranges from **0.24 to 0.49**: the same model, trained four times, gives detectors of very different quality. A single autoencoder is a lottery.
- **The committee stabilizes.** For all five architectures, averaging the four scores gives a better result than the four networks do on average; for (6, 3, 6), it even beats **each** of the four networks: **0.53 on the test set**.
- **Capacity is not monotonic.** The architecture (6, 3, 6) (committee at 0.53) does better than (5,) and (16, 8, 16) (committees at 0.14 and 0.15), but larger is not better (the network (64, 32, 64) gives 0.37), and neither is smaller ((2,) gives 0.32). We have **no simple explanation** for this lack of monotonicity. One natural hypothesis, that training was too short (100 iterations), is **ruled out**: when the two worst architectures are allowed 400 iterations, the average precision does not change (workbook, application 6.5). Networks converge to different solutions depending on their initialization and their size, and a network is not good or bad *on principle*.
- **The validation set points to the right architecture.** The one it chooses, (6, 3, 6), is also the best on the test set: we can therefore report its result as an honest estimate (no information from the test set was used to choose).

This last point still calls for a caveat: **a labeled validation set** (here 246 frauds) is needed to choose. An unsupervised detector does not need labels to *work*, but it needs them to *be tuned*. A few hundred confirmed examples are enough, and the owner has them after a few months.

> ⚠️ **The pitfalls of the autoencoder.**
> - *A bottleneck that is too wide*: the network copies everything, including the anomalies (small error everywhere).
> - *Training data that are too contaminated*: the network learns to reconstruct the frauds.
> - *Instability from one seed to another*: always **average several networks**.
> - *A score that adds up errors of features of different scales or kinds* (continuous, binary): rare binary features weigh heavily when they take their rare value. Standardizing does not solve everything.

### 6.4.4 The PyTorch version

In practice, autoencoders are usually written with a deep learning library, which allows richer architectures (convolutions for images, recurrent layers for sequences), batch training on a graphics card, and fine control of the optimization (early stopping, regularization). Here is the PyTorch equivalent of the previous network. **This code is not run in this book**: PyTorch is not installed in the environment that produced the outputs.

```python
import torch
from torch import nn

autoencoder = nn.Sequential(
    nn.Linear(10, 6), nn.Tanh(), nn.Linear(6, 3), nn.Tanh(),     # encoder: 10 -> 3
    nn.Linear(3, 6), nn.Tanh(), nn.Linear(6, 10))                 # decoder: 3 -> 10
optimizer = torch.optim.Adam(autoencoder.parameters(), lr=1e-3)
X_train_t = torch.tensor(Z_train[reference], dtype=torch.float32)
for epoch in range(100):
    optimizer.zero_grad()
    loss = ((autoencoder(X_train_t) - X_train_t) ** 2).sum(dim=1).mean()   # reconstruction error
    loss.backward(); optimizer.step()
```

> *Not run.* The figures quoted in this section come exclusively from `MLPRegressor`; the PyTorch code above is given as an illustration.

### 6.4.5 Comparing the methods honestly

We now have all the methods. So as not to fool ourselves, let us recall the protocol: all the unsupervised methods were fitted **without labels** on the training set; their settings were **chosen on the validation set** (number of neighbors, number of neighbors of the LOF, number of components of the PCA, architecture of the autoencoder) or **fixed in advance** with no tuning (z-scores, Mahalanobis, 200 trees for the isolation forest); the test set was only used to judge them. The last row is a **combination** fixed in advance, with no tuning at all: we rank the orders with each of the three detectors from different families (neighbors, isolation forest, autoencoder) and take the **mean of the ranks**.


```text
                                  AUC     AP  precision at k  recall type 1  recall type 2
Gradient boosting (supervised)  0.971  0.646           0.616          0.716          0.631
Classical z-score               0.939  0.433           0.452          0.457          0.477
Mahalanobis                     0.946  0.382           0.356          0.198          0.615
Robust Mahalanobis (MCD)        0.949  0.410           0.404          0.235          0.677
Nearest neighbors (k = 30)      0.959  0.460           0.432          0.259          0.692
LOF (k = 300)                   0.944  0.492           0.493          0.519          0.492
Isolation forest                0.937  0.332           0.342          0.123          0.677
PCA (reconstruction error)      0.946  0.391           0.363          0.198          0.615
Autoencoder (committee of 4)    0.962  0.526           0.514          0.519          0.677
Mean rank (3 families)          0.958  0.438           0.404          0.259          0.662
```


![Left: average precision of each method (the dotted line is the floor of a random score). Right: for each method, the share of the type 1 frauds (orange circles) and type 2 frauds (violet squares) found among the 180 alerts of the budget.](figures/ch06-comparison.png)

What can we read in this table?

1. **Supervised learning wins when we have labels**: average precision of 0.65, against 0.53 for the best unsupervised detector (the committee of autoencoders) and 0.49 for the tuned LOF. The gap is the price of not knowing the fraud: it is modest, and the supervised detector will struggle with a brand new fraud.
2. **The unsupervised methods do far better than chance** (floor at 0.008): an average precision of 0.33 to 0.53 is 41 to 65 times better.
3. **They do not find the same frauds.** Mahalanobis, the neighbors, the isolation forest, and PCA mostly find type 2 (from 0.62 to 0.69, against 0.12 to 0.26 for type 1); the classical z-score balances them (0.46 and 0.48); the **two best unsupervised detectors, the committee of autoencoders (0.52 and 0.68) and the tuned LOF (0.52 and 0.49), find both types well**.
4. **The best detectors are also the most delicate to tune.** The LOF is at 0.11 with 10 neighbors and 0.49 with 300; the architecture (5,) gives 0.14 and (6, 3, 6) gives 0.53. The simple methods (the classical z-score at 0.43, the neighbors at 0.46) are much less sensitive to their settings. Sophistication can pay off, but **only if you have a validation set for tuning**, and it is better to **try the simple methods first**.
5. **A combination is not magic.** The mean rank of three families (neighbors, isolation forest, autoencoder) reaches an average precision of 0.44: **less** than its best member (the committee of autoencoders, 0.53). The other two members, which find type 1 badly, pull the average ranking down. A combination helps when its members are of comparable quality and truly complementary; it does not replace measurement.

> ⚠️ **The limits of this comparison.** (i) The data are **simulated**: the frauds were made in a certain way, and the rankings could change on real frauds. (ii) There is a single test set, with 146 frauds: differences of a few hundredths are not significant (another seed for the split would change some ranks). (iii) The detectors are compared only at the **same alert budget** and with a simple cost structure. (iv) None is evaluated on a drift over time, which is the real challenge of real fraud.

In practice, what to take away from this chapter is an approach more than a method:

- **start simple** (distance to the neighbors or Mahalanobis, plus a supervised reference model if you have labels);
- **evaluate under imbalance** with the AP, the recall at the budget, and the cost, never with accuracy;
- **do not tune on the test set**: keep a labeled validation set, even a small one;
- **test combinations** of families of detectors, without assuming that they help (see above), and use their scores as input features of a supervised model when labels exist;
- **monitor over time**: fraud evolves, and so does the quality of the detector (a regular check on the confirmed alerts will show it);
- remember that a detector only produces **leads**: the last word belongs to a human check, whose time is the real budget.

> ✅ **Key takeaways.**
> - An **autoencoder** learns to reconstruct normal data through a narrow bottleneck; the **reconstruction error** is the anomaly score. When it is linear, it is **equivalent to PCA**.
> - A model that is too rich also reconstructs the anomalies: the **capacity must be constrained** (few components, narrow bottleneck), and the right setting is **chosen on a validation set**, never on the test set.
> - A single network is unstable from one seed to another: we **average a committee**.
> - Each method finds different frauds; supervised learning is the best when labels exist; a naive **combination** does not necessarily beat its best member.
> - Comparisons on a simulated dataset and a single test set are **indications**, not laws.

> 📒 **Practice.** Workbook, chapter 6: applications 6.5 and 6.6, exercises 6.10 to 6.12.


## Chapter 6 summary

You can now:

- **distinguish** point, contextual, and collective anomalies, and **not confuse** an anomaly (a statistical fact) with a fraud (a business fact);
- **explain** why supervised learning is rarely enough (extreme imbalance, delayed labels, an adversary who adapts, brand new frauds, biased labels) and when it remains the best choice;
- **evaluate a detector under extreme imbalance**: accuracy is misleading (99.19% for a useless detector), Bayes' theorem explains why precision is low, the **precision-recall curve** and the **AP** replace the ROC curve, and the **alert budget** and the **cost** set the threshold;
- **use the z-score** and its **robust** version (median, MAD with its constant 1.4826, zero-MAD pitfall), the **Mahalanobis distance** ($\chi^2$ distribution, masking, MCD), the **distance to the nearest neighbors**, and the **LOF** (local density);
- **understand the isolation forest**: path length, score $s=2^{-E[h]/c(n)}$, subsampling, and why the contamination is an operational choice;
- **build an autoencoder** with `scikit-learn`, knowing that **it is equivalent to PCA when it is linear**, that its capacity must be constrained, that a single network is unstable, and that a committee of networks stabilizes it;
- **compare** several detectors **honestly**: a labeled validation set for tuning, the test set only for judging, and a healthy distrust of naive combinations, which do not necessarily beat their best member.

The common thread of the chapter is the same as that of the volume: **rigorous evaluation matters more than a sophisticated model**. The distances and densities of section 6.2 are old ideas that compete with recent methods; the autoencoder, the most modern one, came out ahead only because we tuned it on a validation set and averaged it over several seeds. On a problem where mistakes cost money, the right question is never "what is the best algorithm?", but "*how much money do we save for a given checking budget, and how do we know it without fooling ourselves?*".

> 📒 **Practice.** Workbook, chapter 6: applications 6.1 to 6.6 and exercises 6.1 to 6.12.

Chapter 7 (also supplementary) changes the problem: instead of flagging what is strange, the task is to **recommend** to each customer the products they will like, based on the purchases of all customers.


---

# Chapter 7: ➕ Recommender Systems

> "Show each person the few products, out of thousands, that they have a real chance of liking: here is a prediction problem whose right answer exists only in the future."

> 🧭 **Supplementary chapter.** This chapter is entirely optional: chapters 1 to 5 can be read and understood without it. It is for readers who want to see how the ideas of this volume (honest validation, baselines, factorization, evaluation) play out in a problem that is neither a classification nor a regression: **ranking products for each customer**.

When the owner opens the home page of her online shop, she would like each visitor to see first the products they are most likely to buy. She has no "customer to retain" variable to predict, as in chapter 2: she has a **purchase history** and a trickier question, "out of the 150 products in the catalog, which ones should I show to *this* customer, and in what order?".

This is the problem of **recommendation**. It is more open-ended than it looks: all we have is purchases (never a "no, this product does not interest me"), most of the cells of the customers × products table are empty, popular products crush the others, and the recommendations themselves change future purchases. The volume has given us the tools to tackle it: a rigorous way of evaluating (chapter 1), baselines to beat (section 1.4), regularization (section 2.1), and a matrix factorization (the singular value decomposition of Volume I, section 1.1.4, and the PCA of Volume II, section 3.1).

## The path through this chapter

- **7.1 Interaction data and simple baselines**: what we really observe, the interaction matrix, and two first methods that need no sophisticated learning: **popularity** and **content-based filtering**.
- **7.2 Collaborative filtering**: "people who bought what you bought also bought…". The **neighborhood** methods, between customers and between products.
- **7.3 Matrix factorization**: summarizing each customer and each product by a few **latent factors**, learned by minimizing a regularized error; the case of **implicit** purchases.
- **7.4 Evaluation and cold start**: how to measure a ranking, why a random split can mislead, what recommendations are worth for a **new customer** or a **new product**, and why recommendations alter the very data that will be used to improve them.

> 💡 **The common thread of the chapter.** At every step, the same question: *compared with what?* A "personalized" recommendation is only of interest if it does better than showing everyone the best-selling products. We will see that, on the shop's data, this very simple baseline is surprisingly hard to beat.

## The data and the protocol

We use two of the shop's files (simulated, like all those of this volume except the credit card data): `data/interactions.csv` (who bought what, and how many times) and `data/products_ml.csv` (the category and price of each product, and whether it is "new").


The table contains **3,000 customers** and **150 products**; in all, the customers made **27,687** distinct purchases (a customer-product pair counts once, however many units were bought). Of the 450,000 possible cells of the table, only **6.2%** are filled: this is what we call a **sparse** matrix.

To evaluate the methods honestly, we apply the rule of chapter 1 from the start: three datasets, separated **before** looking at anything.

- For the evaluation, we keep only the customers with at least **5 purchases**: there are **2,365** of them.
- For each one, we set aside at random about **25%** of their purchases: these are the purchases of the **test set**, which nobody will look at before the end (**6,523** purchases in all).
- Of the remaining purchases, we set aside about **20%**: this is the **validation set** (**3,987** purchases), which will be used to choose the hyperparameters.
- Everything else, **17,177** purchases, forms the **training set**. Customers with fewer than 5 purchases stay in the training set, but are not evaluated.

So a method receives the training purchases and produces, for each evaluated customer, a **ranking** of the products they have not bought yet; we then look at how far the held-out purchases show up at the top of the list. The exact metrics are defined in 7.4.1; in the meantime, remember the idea: the higher the hidden purchases climb in the ranking, the better the model.

> ⚠️ **A limitation to know from the start.** These data contain **no dates**. So we cannot separate "the past" from "the future", as we would in a real project, and we remove purchases at random, customer by customer. We will see in 7.4.3, on a simulation where time exists, how much this choice can flatter the results.

> 📒 **Practice.** Workbook, chapter 7: application 7.1 rebuilds the interaction matrix, popularity and content-based filtering step by step, and the setup of the workbook chapter presents the evaluation protocol.


## 7.1 Interaction data and simple baselines

Before trying to do anything "tailor-made", we need to understand what a shop's data contain, and to give ourselves **baselines**: methods so simple that any sophisticated model will have to beat them to justify its existence. This section sets out the vocabulary, the matrix on which the whole chapter rests, and two first methods: popularity and content-based filtering.

### 7.1.1 What we recommend, and to whom

We call **users** the customers to whom we recommend, and **items** the things we recommend: here, products. A recommender system can pursue two different tasks, which are often confused.

- **Predicting a rating**: "what rating would this customer give this product?". This is a regression problem on a quantity observed from time to time.
- **Ranking**: "which ten products should we display first for this customer?". What matters is not the exact value of a score, but the **order**: a product placed tenth and another placed first do not bring in the same thing.

The second task is the owner's. A rating of 3.9 instead of 4.1 does not matter at all if the two products are ranked correctly relative to each other, whereas a list that leaves out the product the customer would have bought is a failure. The chapter is therefore organized around **ranking**; rating prediction appears only in a few small examples, and on the shop's data in the workbook.

The business goal is never a score: it is a higher conversion rate, a larger order, or the **discovery** of products that the customer would not have found alone. We will see in 7.4 that these goals are not all measured by the same metric.

### 7.1.2 Explicit and implicit feedback

The signals available to us are of two kinds.

- **Explicit** feedback is an expressed opinion: a rating from 1 to 5, a "like". It is precious, but rare: in the shop's data, only one purchase in four comes with a rating.
- **Implicit** feedback is a behavior: a purchase, a click, a page view. It is plentiful, but ambiguous: buying a product does not prove that you liked it (perhaps it was a gift), and not buying it does not prove that you would not like it.

> ⚠️ **Absence is not a "no".** In the purchase matrix, an empty cell means "the customer has not bought this product", which mixes three situations: they have never seen it, they have seen it and do not want it, or they will buy it tomorrow. Treating empty cells as refusals is the most common mistake. It has two consequences that we will meet again: in 7.3, we give the empty cells a **low weight** rather than the same weight as the purchases; in 7.4, we keep in mind that a recommended product the customer did not buy **is not necessarily a mistake**: evaluating on hidden purchases underestimates the real value of a good ranking.

In the shop's data, the `purchases` column counts the units bought: **about one purchase in three** (33%) involves more than one unit. We will ignore this from now on (a customer "has bought" or "has not bought" the product), which amounts to using a binary signal; the end of application 7.3 of the workbook suggests using the quantity as a measure of confidence.

### 7.1.3 The interaction matrix

Let $R$ be the matrix whose row $u$ corresponds to customer $u$, whose column $i$ corresponds to product $i$, and whose entry is $R_{ui}=1$ if the customer bought the product, $0$ otherwise. Here is a tiny example, which we will keep for all the calculations by hand of this section: 5 customers and 6 products.

| Customer | P1 | P2 | P3 | P4 | P5 | P6 |
|---|:-:|:-:|:-:|:-:|:-:|:-:|
| U1 | 1 | 1 | 0 | 1 | 0 | 0 |
| U2 | 1 | 0 | 1 | 1 | 0 | 0 |
| U3 | 0 | 1 | 1 | 1 | 1 | 0 |
| U4 | 1 | 1 | 0 | 0 | 0 | 1 |
| U5 | 1 | 0 | 1 | 1 | 1 | 0 |

Read the matrix by rows (what each customer bought) or by columns (who bought each product). Customer U1 bought P1, P2 and P4. Product P4 was bought by U1, U2, U3 and U5. Here more than half of the cells are filled (17 out of 30); in real life, this is almost never the case.


On the shop's data, the same matrix has 3,000 rows and 150 columns. We never store it as a large table full of zeros, but in **sparse format**: we keep only the positions of the filled cells. The purchase file happens to be a "one row per purchase" table, which we convert like this:

```python
from scipy.sparse import csr_matrix

R = csr_matrix((np.ones(len(inter)), (inter.customer_id - 1, inter.product_id - 1)), shape=(3000, 150))
print(R.shape, R.nnz)   # number of filled cells
```
<!--output-->
```text
(3000, 150) 27687
```

Two regularities stand out immediately when we look at the margins of the matrix.


![Left: number of customers who bought each product, from most to least bought (the most bought was purchased by more than a thousand customers, the least bought by about twenty). Right: number of distinct products bought per customer.](figures/ch07-long-tail.png)

The most bought product was purchased by **1,020** customers, the least bought by **20**: a ratio of more than fifty between the two. The top ten products alone account for **21%** of purchases. On the customer side, the median is **8** products bought, with a long tail (**43** at most). This asymmetry is typical: we speak of a **long tail**. It has two consequences: a customer offers little history from which to learn their tastes, and a product that is rarely bought offers little data for recommending it wisely.

### 7.1.4 Cosine similarity

Almost all the methods of this section and the next rest on the same question: **how alike are two vectors?** Two customers are close if they bought the same products; two products are close if they were bought by the same customers. We need a measure.

The **cosine similarity** between two vectors $a$ and $b$ is the cosine of the angle between them:
$$\cos(a,b)=\frac{a\cdot b}{\|a\|\,\|b\|}=\frac{\sum_k a_kb_k}{\sqrt{\sum_k a_k^2}\ \sqrt{\sum_k b_k^2}}.$$
It equals 1 if the two vectors point in the same direction, 0 if they are orthogonal. For purchase vectors (0s and 1s), the calculation gets simpler: if $n_i$ and $n_j$ are the numbers of customers who bought products $i$ and $j$, and $n_{ij}$ the number of those who bought **both**,
$$\cos(i,j)=\frac{n_{ij}}{\sqrt{n_i\,n_j}}.$$

> 📐 **Why this formula.** The dot product of two binary vectors counts the positions where both equal 1, that is, $n_{ij}$. The squared norm of a binary vector is its number of 1s, that is, $n_i$. The numerator measures the purchases in common; the denominator, $\sqrt{n_in_j}$, is the geometric mean of the sizes: it **normalizes**, so that a best-selling product is not automatically "close to everything".

**Worked by hand.** Let us go back to the small table. Products P3 and P5 were bought by $n_3=3$ customers (U2, U3, U5) and $n_5=2$ customers (U3, U5) respectively, with $n_{35}=2$ in common. So
$$\cos(\text{P3},\text{P5})=\frac{2}{\sqrt{3\times2}}=\frac{2}{\sqrt6}\approx0.816.$$
Conversely, P5 and P6 have no buyer in common: $n_{56}=0$ and the similarity is 0.


> 💡 **Cosine, Jaccard, correlation.** You will also come across the **Jaccard** index $n_{ij}/(n_i+n_j-n_{ij})$, which gives the share of common buyers among all the buyers, and the Pearson **correlation**, which centers the vectors. For sparse binary data, cosine is the usual choice: it ignores shared zeros (a customer who bought neither of two products does not make them "alike"), which correlation does not.

### 7.1.5 The baseline: popularity

The simplest method is to recommend to everyone **the most bought products**, removing for each customer those they already have. It is not personalized (two customers who bought the same things receive the same list) and needs no learning: a simple count.

**Worked by hand.** In the small table, the numbers of buyers are $(4,3,3,4,2,1)$ for P1 to P6. Customer U1 bought P1, P2 and P4; that leaves P3 (3 buyers), P5 (2) and P6 (1). So popularity recommends P3, then P5, then P6, in that order.

Why call it a baseline? Because, in almost every catalog, the best-selling products sell well **for a reason**: many people like them. A model that cannot do better than showing these products has learned nothing personal about the customer.

Let us measure it on the shop's data, with the evaluation method described above: we recommend **10 products** to each evaluated customer, and we look at what share of their hidden purchases (validation set) is among those 10. This share is called **recall@10**. As a point of comparison, we also give the results of a list **drawn at random**.

```text
            precision@10  recall@10  MAP@10  NDCG@10  at least one hit
random             0.012      0.071   0.024    0.040             0.119
popularity         0.039      0.241   0.094    0.143             0.352
content            0.020      0.112   0.033    0.059             0.184
```

A list drawn at random finds **7.1%** of the hidden purchases in its ten products; popularity finds **24.1%** of them, **more than three times as many**. In other words, on this catalog, a large part of the useful information fits in a simple count. Whatever personalization can bring comes on top of this foundation.

### 7.1.6 Content-based filtering

**Content-based filtering** recommends to a customer products that **resemble those they have already bought**, relying on the characteristics of the products (category, price, description…) and not on the behavior of other customers.

It is built in three steps. We describe each product by a feature vector; we summarize each customer by a **profile**, the mean of the vectors of their products; we rank the products by their similarity (cosine) to this profile.

**Worked by hand, with a warning.** Let us describe four products by a vector (category A, category B, price), with the price in tens of dollars: P1 $=(1,0,2)$, P2 $=(1,0,3)$ and two candidates, P3 $=(0,1,2.5)$ and P4 $=(1,0,2.5)$. A customer bought P1 and P2; their profile is the mean, $(1,0,2.5)$. Candidate P4 (same category, same average price) has a cosine of 1, which is reassuring. But candidate P3, from **another category**, gets
$$\cos=\frac{0\times1+1\times0+2.5\times2.5}{\sqrt{1+6.25}\ \sqrt{1+6.25}}=\frac{6.25}{7.25}\approx0.862.$$
This is almost as high as for the good candidate: the price, which is not on the same scale as the category dummies, **dominates the calculation**.

> ⚠️ **Scales matter.** Cosine (like any distance) is sensitive to the scale of the variables. Before comparing products, we must **put the features on the same scale**: here, center and standardize the logarithm of the price. This is the same idea as the standardization of chapter 4 (section 4.1) and of PCA (Volume II, section 3.1).


On the shop's data, the available features are poor: one category out of four, and a price. The result, a recall@10 of **11.2%**, lies between chance (7.1%) and popularity (24.1%): content brings a signal, but far less than collective behavior does. Content-based filtering is not useless, though. It works **without any history from other customers**, which makes it the method of choice for a **brand-new product** (section 7.4.5), and its recommendations are easy to explain ("because you bought a product from the same category").

> ✅ **Key takeaways (7.1).**
> - Recommending means **ranking** products for each customer; the result is judged on the order, not on a score.
> - Purchases are **implicit** feedback: an empty cell is not a refusal. The customers × products matrix is **sparse**, and its "long tail" limits the information available.
> - **Cosine similarity** measures how alike two vectors are; for binary purchases, $\cos(i,j)=n_{ij}/\sqrt{n_in_j}$. The features must be on the same scale.
> - Two baselines to beat: **popularity** (very solid) and **content** (useful mostly for cold start).

> 📒 **Practice.** Workbook, chapter 7: application 7.1 (interaction matrix, popularity and content by hand), exercises 7.1 to 7.3.


## 7.2 Collaborative filtering: neighborhood methods

Content-based filtering looks at the **products**. **Collaborative filtering** looks at **collective behavior**: it recommends to a customer what similar customers have bought, or products similar to those they have already bought, without ever needing to know what a product is. This section presents the most direct methods, known as **neighborhood** methods, which have no parameters to fit in the sense of chapter 2: everything comes down to the definition of similarity and the number of neighbors kept.

### 7.2.1 Collective intelligence

The idea fits in one sentence: *people who liked the same things in the past will probably like the same things in the future*. It comes in two symmetric versions.

- **Customer neighbors** (*user-user*): to recommend to customer $u$, we look for the $k$ customers whose history most resembles theirs, and we suggest what those customers bought and $u$ has not bought yet.
- **Product neighbors** (*item-item*): for each candidate product, we measure how much it resembles the products $u$ has already bought. Two products are alike if they are **bought by the same customers**.

In both cases, the resemblance is the cosine similarity of section 7.1.4, applied either to the rows of the matrix $R$ (the customers) or to its columns (the products).

### 7.2.2 Customer neighbors

**Implicit feedback.** For binary purchases, we take for each customer $u$ the set $N_k(u)$ of their $k$ nearest neighbors (in the cosine sense), then give each product $i$ the score
$$\hat s_{ui}=\sum_{v\in N_k(u)}\operatorname{sim}(u,v)\,R_{vi}.$$
A product ranks high if many neighbors bought it, and all the more so if those neighbors are very similar to $u$. We rank only the products that $u$ has not already bought.

**Explicit feedback.** With ratings, a difficulty appears: some customers always rate high, others always rate low. We correct this bias by **centering** the ratings on each customer's mean, $\bar r_u$, and we predict
$$\hat r_{ui}=\bar r_u+\frac{\sum_{v\in N(u)}\operatorname{sim}(u,v)\,(r_{vi}-\bar r_v)}{\sum_{v\in N(u)}|\operatorname{sim}(u,v)|}.$$
The predicted rating is the customer's mean plus the **weighted** average of how far the neighbors' ratings are from their own means.

**Worked by hand.** Four customers rated four products (A to D); we want to predict the rating of $u_1$ for product D.

| Customer | A | B | C | D | Mean $\bar r$ |
|---|:-:|:-:|:-:|:-:|:-:|
| $u_1$ (target) | 5 | 3 | 4 | ? | 4.00 |
| $u_2$ | 4 | 2 | 5 | 4 | 3.75 |
| $u_3$ | 2 | 5 | 1 | 2 | 2.50 |
| $u_4$ | 5 | 4 | 4 | 5 | 4.50 |

We measure similarity on the products rated by both customers (A, B, C), after centering. The centered vector of $u_1$ is $(1,-1,0)$, with norm $\sqrt2\approx1.414$. For $u_2$: $(0.25,-1.75,1.25)$, with norm $\approx2.165$, and the dot product with $u_1$ is $0.25+1.75=2$, hence $\operatorname{sim}(u_1,u_2)=\dfrac{2}{1.414\times2.165}\approx0.653$. In the same way, $\operatorname{sim}(u_1,u_3)\approx-0.717$ (opposite tastes) and $\operatorname{sim}(u_1,u_4)\approx0.816$.

Each of them rated product D; the gap between their rating and their mean is $+0.25$ for $u_2$, $-0.5$ for $u_3$ and $+0.5$ for $u_4$. The prediction is therefore
$$\hat r_{1D}=4+\frac{0.653\times0.25+(-0.717)\times(-0.5)+0.816\times0.5}{0.653+0.717+0.816}=4+\frac{0.930}{2.187}\approx4.43.$$


Notice the role of $u_3$: their tastes are opposite to those of $u_1$ (negative similarity) and they rated D poorly; the negative sign of the similarity turns this poor rating into an argument **in favor** of D. In practice, neighbors with a negative similarity are often dropped, because this inference ("they don't like what I like, so I will like what they hate") is fragile.

### 7.2.3 Product neighbors

The symmetric approach works on the **columns**. Let $I_u$ be the set of products bought by $u$. The score of a candidate product $j$ is the sum of its similarities to the products of $I_u$:
$$\hat s_{uj}=\sum_{i\in I_u}\operatorname{sim}(i,j).$$
We can keep, for each product $i$ of $I_u$, only its $k$ closest products (its **neighbors**); the other similarities are set to zero. In matrix form, writing $S$ for the matrix of similarities between products (with a zero diagonal), the whole calculation is a matrix product: $\hat S=R\,S$.

**Worked by hand.** Let us go back to the small table of 7.1.3 (5 customers, 6 products) and compute the similarities we need with $\cos(i,j)=n_{ij}/\sqrt{n_in_j}$. The numbers of buyers are $(4,3,3,4,2,1)$. Customer U1, who bought P1, P2 and P4, has three candidate products:

- **P3**: $\cos(\text{P3},\text{P1})=\dfrac{2}{\sqrt{12}}=0.577$, $\cos(\text{P3},\text{P2})=\dfrac{1}{\sqrt9}=0.333$, $\cos(\text{P3},\text{P4})=\dfrac{3}{\sqrt{12}}=0.866$. Score: $1.777$.
- **P5**: $\dfrac{1}{\sqrt8}=0.354$, $\dfrac{1}{\sqrt6}=0.408$, $\dfrac{2}{\sqrt8}=0.707$. Score: $1.469$.
- **P6**: $\dfrac{1}{\sqrt4}=0.5$, $\dfrac{1}{\sqrt3}=0.577$, $0$. Score: $1.077$.

The ranking is P3, P5, P6. Here it coincides with that of popularity; personalization only becomes visible on more varied histories, like those of the shop.


> 💡 **Why product neighbors are often preferred.** In a shop, the catalog (150 products) is much smaller and more **stable** than the customer base (3,000 customers, who change from one week to the next): the matrix of similarities between products is small and changes slowly, so it can be computed in advance. Moreover, a customer has only a few purchases, which makes the measure of their resemblance to other customers noisy, whereas the resemblance of two products rests on all the customers who bought them. Finally, the recommendations are easy to explain: "because you bought P1".

Here is this calculation on the shop's data. A single library function is enough for the similarity, and a matrix product for the scores:


```python
from sklearn.metrics.pairwise import cosine_similarity

S = cosine_similarity(R_train.T)       # similarity between products (columns of R)
np.fill_diagonal(S, 0)
scores = R_train @ S                   # score of product j for customer u: sum of the similarities
```


### 7.2.4 Shrinkage and the choice of the neighborhood

A similarity computed on little data is unreliable. Imagine two pairs of products: pair $a$ has a cosine of 0.8 obtained on only $n_{ij}=2$ common customers; pair $b$ has a cosine of 0.6 obtained on 40 common customers. Which one should we believe? The second, rather, despite its lower value, because 0.8 on two customers may be a coincidence.

**Shrinkage** expresses this intuition: we multiply the similarity by a factor that tends to 0 when the number of co-purchases is small,
$$\operatorname{sim}'(i,j)=\operatorname{sim}(i,j)\times\frac{n_{ij}}{n_{ij}+\lambda},$$
where $\lambda>0$ is a caution parameter. With $\lambda=10$, pair $a$ becomes $0.8\times\frac{2}{12}\approx0.133$ and pair $b$ becomes $0.6\times\frac{40}{50}=0.48$: their order is **reversed**. It is the same principle as the regularization of chapter 2 (section 2.1): we pull the least reliable estimates towards zero.

Two settings remain: the **number of neighbors** $k$ (too small, we waste information; too large, we dilute the signal with neighbors that are not very similar) and the coefficient $\lambda$. These are hyperparameters: we choose them on the **validation set**, never on the test set (chapter 1, sections 1.1 and 1.5).


![NDCG@10 on the validation set by number of neighbors kept. Left, product neighbors for three values of the shrinkage; right, customer neighbors. The dashed line is popularity.](figures/ch07-neighbor-tuning.png)

### 7.2.5 First results and limitations

The figure and the grid teach us several things.

- **Popularity is beaten, but not by much.** It gets an NDCG@10 of 0.143 (recall@10 of 24.1%). Product neighbors, well tuned, reach 0.158 (recall of 25.8%) and customer neighbors 0.165 (recall of 27.1%).
- **Too narrow a neighborhood hurts.** With only 5 neighboring products, product neighbors drop to 0.141: **below popularity**. With 10 customer neighbors, we drop to 0.099. The best setting keeps all the products (149 neighbors) or 300 neighboring customers: with a catalog of 150 products, restricting the neighborhood throws information away.
- **Shrinkage helps when the neighborhood is narrow, not when it is wide.** With $k=5$ product neighbors, going from $\lambda=0$ to $\lambda=10$ takes the NDCG from 0.141 to 0.148; with all the neighbors, it no longer brings anything (0.158 in both cases). Pairs of products have indeed **few co-purchases** in the training set (a median of 3, and 84.5% of pairs have fewer than 10): each similarity is noisy, but the noise averages out when we add up the similarities to all the customer's products.
- **Beyond 300 customer neighbors, we dilute**: the NDCG falls back to 0.157 for 1,000 neighbors.
- **The gap between the two methods is small** (0.006 of NDCG): the validation set has 2,365 customers, which is not enough to say which one is better. We will wait for the confidence interval of 7.4.2.

> ⚠️ **Choose a hyperparameter on the validation set, then judge it on the test set.** The figures above are those of the **validation set**, used to choose $k$ and $\lambda$: they are slightly optimistic (we kept the best of several tries). The honest comparison of all the methods will come in 7.4.2, on the test set, with models retrained on the training **and** validation sets.

**The cost of the calculation.** Product neighbors need the matrix of similarities between products: for $m$ products, $m(m-1)/2$ pairs, that is, 11,175 here, an instant calculation. Customer neighbors need the similarities between customers: for $n$ customers, $n(n-1)/2$ pairs, that is, about 4.5 million here (3,000 customers). For a site with several million customers, this matrix no longer fits in memory: we turn to **approximate nearest neighbor** methods or, more often, to the factorization of section 7.3. The number of operations for a sparse matrix depends on the sum of the squares of the history sizes, $\sum_u d_u^2$ for product neighbors, where $d_u$ is the number of purchases of customer $u$: a very active customer weighs far more than an ordinary one.

**The limitations.** Neighborhood methods are simple, interpretable and hard to beat, but they do not **generalize**: two products are linked only if they have customers in common, so that a product that is rarely bought, or a customer with no history, is left without recommendations. They also follow popularity (heavily bought products have many neighbors): we will measure this bias in 7.4.4. Matrix factorization answers some of these limitations by summarizing each customer and each product with a few latent factors.

> ✅ **Key takeaways (7.2).**
> - Collaborative filtering recommends from **collective behavior**: customer neighbors (rows of $R$) or product neighbors (columns of $R$), with cosine similarity.
> - For binary purchases, $\hat s_{uj}=\sum_{i\in I_u}\operatorname{sim}(i,j)$; with ratings, we **center** by the customer's mean.
> - **Shrinkage** $n_{ij}/(n_{ij}+\lambda)$ protects against similarities computed on few co-purchases; $k$ and $\lambda$ are chosen on the **validation set**.
> - Product neighbors are more stable and easier to explain; neither approach recommends anything without co-purchases.

> 📒 **Practice.** Workbook, chapter 7: application 7.2 (neighbors written by hand, shrinkage), exercises 7.4 to 7.6.


## 7.3 Matrix factorization

Neighborhood methods link two products only if they have customers **in common**. Matrix factorization does better: it summarizes each customer and each product by a small number of **latent factors**, hidden quantities that we do not observe but learn from the purchases. Two products with no buyer in common can then have similar factors, and this is what makes it possible to generalize. This principle dominated recommender systems for a decade; it rests on the ideas of the singular value decomposition (Volume I, section 1.1.4) and of regularization (section 2.1).

### 7.3.1 The idea: latent factors

Let us associate with each customer $u$ a vector $p_u\in\mathbb R^k$ and with each product $i$ a vector $q_i\in\mathbb R^k$, with $k$ small (from a few units to a few dozen). The predicted **affinity** between the customer and the product is their dot product:
$$\hat r_{ui}=p_u^\top q_i=\sum_{f=1}^kp_{uf}\,q_{if}.$$
We can imagine that each coordinate $f$ is a "taste": product $i$ has more or less of this trait (value $q_{if}$), the customer is more or less sensitive to it (value $p_{uf}$), and the affinity adds up the matches between the two. Nothing requires us to name these tastes: we let them emerge.

In matrix notation, the matrix $R$ ($n$ customers $\times$ $m$ products) is approximated by a product of two smaller matrices, $R\approx P\,Q^\top$, where $P$ is $n\times k$ and $Q$ is $m\times k$.


![Matrix factorization: the large purchase matrix is approximated by the product of a matrix of customer factors (one row per customer) and a matrix of product factors (one column per product).](figures/ch07-factorization-diagram.png)

The saving is immediate: instead of the 450,000 cells of the matrix, we learn $k(n+m)$ numbers, that is, **18,900** for $k=6$. Above all, these numbers are **shared**: a product has the same vector $q_i$ whoever the customer is, learned from all its buyers.

### 7.3.2 The objective: regularized least squares

To learn $P$ and $Q$ from **explicit** feedback (ratings), we minimize the reconstruction error on the **observed** cells only, denoted $\Omega$, with a penalty that keeps the vectors from becoming enormous:
$$\min_{P,Q}\ \sum_{(u,i)\in\Omega}\bigl(r_{ui}-p_u^\top q_i\bigr)^2+\lambda\Bigl(\sum_u\|p_u\|^2+\sum_i\|q_i\|^2\Bigr).$$
The two terms play their familiar roles. The first measures the error on what we have seen. The second, the **Ridge regularization** of Volume II (section 1.5), prevents overfitting: without it, with enough factors, we would reproduce the known ratings exactly and predict nonsense everywhere else (we will see an example in 7.3.4).

> 💡 **Why we use only the observed cells.** In a matrix of ratings, an empty cell is not a zero: it is an unknown rating. Penalizing the gap to zero on these cells would force the model to predict ratings of zero. So the objective sums only over $\Omega$. For purchases (implicit feedback), empty cells have a different status, which section 7.3.5 deals with.

### 7.3.3 Two algorithms

The problem is not convex in $(P,Q)$ jointly (it is a product of two unknowns), but it is convex **in each of the two separately**. Two strategies follow.

**Stochastic gradient descent (SGD).** We go through the known ratings one by one. For the rating $r_{ui}$ with error $e_{ui}=r_{ui}-p_u^\top q_i$, we move the two vectors a little in the direction that reduces the error, with a learning rate $\gamma$:
$$p_u\leftarrow p_u+\gamma\,(e_{ui}\,q_i-\lambda\,p_u),\qquad q_i\leftarrow q_i+\gamma\,(e_{ui}\,p_u-\lambda\,q_i).$$
This is the gradient descent of Volume I (section 1.3.3), applied to one example at a time.

**Alternating least squares (ALS).** We **fix** $Q$: the objective becomes, for each customer $u$, a Ridge regression of their ratings on the vectors of the products they rated. Let $Q_u$ be the matrix whose rows are the $q_i$ of the products rated by $u$, and $r_u$ the vector of their ratings; setting the gradient to zero gives the **explicit** solution
$$p_u=\bigl(Q_u^\top Q_u+\lambda I\bigr)^{-1}Q_u^\top r_u.$$
Then we fix $P$ and solve in the same way for each product. We **alternate** until things settle. Each step can only lower the objective, so its value converges; the point we reach is in practice a local minimum (which depends on the starting point).

> 📐 **Why this formula.** For a given customer, the objective in $p_u$ is $\|r_u-Q_up_u\|^2+\lambda\|p_u\|^2$: exactly a Ridge regression, whose normal equations are $(Q_u^\top Q_u+\lambda I)p_u=Q_u^\top r_u$ (Volume II, section 1.5.1). The $n$ problems (one per customer) are **independent**: they can be solved in parallel, which is the strength of ALS for large catalogs.

### 7.3.4 One iteration by hand

Take four customers, four products, eleven known ratings and five empty cells (the symbol "?").

| | P1 | P2 | P3 | P4 |
|---|:-:|:-:|:-:|:-:|
| Customer 1 | 5 | 3 | ? | 1 |
| Customer 2 | 4 | ? | ? | 1 |
| Customer 3 | 1 | 1 | ? | 5 |
| Customer 4 | ? | 1 | 5 | 4 |

With a single factor ($k=1$), each customer and each product is a single number, and the ALS formula becomes a division. Take $\lambda=1$ and initialize all the product factors at $q=(1,1,1,1)$.

**Step 1: the customers.** For customer 1, who rated P1, P2 and P4 (ratings $5,3,1$):
$$p_1=\frac{5\times1+3\times1+1\times1}{(1^2+1^2+1^2)+1}=\frac{9}{4}=2.25.$$
In the same way, $p_2=\dfrac{4+1}{2+1}=1.667$, $p_3=\dfrac{1+1+5}{3+1}=1.75$ and $p_4=\dfrac{1+5+4}{3+1}=2.5$. The $+1$ term in the denominator is the regularization: it pulls each factor towards zero.

**Step 2: the products.** We now fix $p=(2.25;\ 1.667;\ 1.75;\ 2.5)$. For product P1, rated by customers 1, 2 and 3 (ratings $5,4,1$):
$$q_1=\frac{5\times2.25+4\times1.667+1\times1.75}{2.25^2+1.667^2+1.75^2+1}=\frac{19.67}{11.90}\approx1.652.$$
Likewise we find $q_2\approx0.715$, $q_3\approx1.724$ (a single rating, that of customer 4) and $q_4\approx1.249$.

**The objective goes down.** After step 1, the sum of squared errors on the known ratings, plus the penalty, is **59.17**; after step 2, **47.93**. A second pass over the customers gives $p\approx(2.01;\ 1.49;\ 1.48;\ 2.37)$ and an objective of **46.91**. After a hundred or so alternations, it settles at **45.66**.


A single factor is not enough to represent this table (two groups of customers with opposite tastes: customers 1 and 2 rate P4 low, customers 3 and 4 rate it high); what happens with two factors and almost no regularization ($\lambda=0.1$)? The error on the known ratings falls to **0.06**, against 1.42 with a single factor: the model has **copied** the eleven ratings. But one of its predictions for the empty cells is absurd: it predicts **5.87** for customer 3 and product P3, a rating above the maximum possible of 5. This is overfitting in miniature: eleven observations for sixteen parameters. Regularizing (and validating!) is not optional.

### 7.3.5 Implicit feedback: giving the empty cells a low weight

For purchases, the situation is different: the matrix contains only 1s (purchases) and empty cells. If we sum only over the observed purchases, the model learns to predict 1 everywhere and learns nothing. If we treat all the empty cells as 0s with the same weight as the purchases, we teach the model that products not bought are rejected, which is false (7.1.2). The solution of **Hu, Koren and Volinsky** (2008) is a compromise: we keep **all** the cells, but weight each one by the **confidence** we have in the observation.

For each pair $(u,i)$, let $x_{ui}=1$ if the customer bought the product and $0$ otherwise, and give it the confidence
$$c_{ui}=1+\alpha\,R_{ui}.$$
An empty cell has the minimum confidence, 1; a purchase has confidence $1+\alpha$, with $\alpha$ of the order of a few units. The objective becomes
$$\min_{P,Q}\ \sum_{u,i}c_{ui}\bigl(x_{ui}-p_u^\top q_i\bigr)^2+\lambda\Bigl(\sum_u\|p_u\|^2+\sum_i\|q_i\|^2\Bigr),$$
with, for a customer, the ALS solution $p_u=\bigl(Q^\top C_uQ+\lambda I\bigr)^{-1}Q^\top C_ux_u$, where $C_u$ is the diagonal matrix of the confidences of $u$. The calculation looks heavy (it involves all the products), but a trick makes it fast: $Q^\top C_uQ=Q^\top Q+\alpha\,Q_u^\top Q_u$, where $Q^\top Q$ is computed once for all customers and $Q_u$ contains only the products **bought** by $u$.

**Worked by hand.** A single factor ($k=1$), three products whose factors are $q=(1;\ 0.5;\ 2)$, a customer who bought P1 and P3, $\alpha=4$ (confidence 5 on the purchases) and $\lambda=1$. The numerator is $\sum c\,x\,q=5\times1+5\times2=15$; the denominator is $\sum c\,q^2+\lambda=5\times1+1\times0.25+5\times4+1=26.25$. So $p_u=15/26.25\approx0.571$: the empty cells do weigh in the denominator, but only lightly.


### 7.3.6 Truncated SVD as a baseline

There is a simpler version, which serves as a **baseline**: the truncated singular value decomposition (Volume I, section 1.1.4) of the purchase matrix. The **Eckart-Young** theorem states that the best rank-$k$ approximation of $R$ in the least squares sense is obtained by keeping the $k$ largest singular values. It takes one line:

```python
from sklearn.decomposition import TruncatedSVD

svd = TruncatedSVD(n_components=4, random_state=0)
Z = svd.fit_transform(R_train)         # customer factors
scores = Z @ svd.components_           # reconstruction: score of each product for each customer
```

The difference from weighted ALS is instructive: SVD treats **all the empty cells as zeros with the same weight as the purchases**, and does not regularize. So it mostly approximates popularity, and starts to overfit as soon as $k$ grows.

### 7.3.7 Choosing $k$ and $\lambda$, and what the factors are worth

It remains to set the number of factors $k$, the regularization $\lambda$ and the confidence $\alpha$ (fixed at 8 here). As for the neighbors, the choice is made on the **validation set**.


![NDCG@10 on the validation set by number of factors, for implicit ALS with four levels of regularization and for truncated SVD. The dashed line is popularity.](figures/ch07-factorization-tuning.png)

The table and the figure can be read in four points.

- **The best setting is $k=6$ factors and $\lambda=100$**: NDCG@10 of **0.168** (recall@10 of 27.6%), against 0.165 for the best customer neighbors, 0.158 for product neighbors and 0.143 for popularity. The gain over popularity is real, but modest: 2.5 points of NDCG.
- **More factors call for more regularization.** With $\lambda=20$, the NDCG reaches 0.154 for $k=4$, then falls to 0.125 for $k=12$: this is overfitting. With $\lambda=100$, it stays stable at 0.168 from $k=6$ to $k=12$: in practice, the penalty holds the effective complexity of the model steady, whatever $k$ is.
- **Too much regularization crushes everything.** With $\lambda=150$, the NDCG is 0.142 or 0.143 for **all** values of $k$: that of popularity. The personalization factors are shrunk to almost nothing, and only the "popular product" direction remains. The best setting therefore lies **near a cliff**, a reminder that we must explore a grid wide enough to see the other side of the optimum (the scale of $\lambda$ also depends on $\alpha$ and on the size of the data).
- **Truncated SVD does no better than popularity.** Its best NDCG (0.143, with $k=4$) is that of popularity, then it falls to 0.090 for $k=20$: with neither weighting nor regularization, it mostly learns noise.

What are the factors themselves worth? Let us project the product vectors learned by the best model onto their two principal directions (the PCA of Volume II, section 3.1).


![The 150 products projected onto the first two directions of the factor space learned by ALS, colored by category. The model did not know the categories: they partly group together.](figures/ch07-latent-space.png)

The projection shows some structure: the products of category C gather at the top, those of category A at the bottom left, those of category B on the right, while category D is more scattered. Yet the groups **overlap**: the mean spread within a category (0.40) is close to the mean distance between the centers of two categories (0.45). But projecting onto two dimensions **flattens** the information: in the full space of the six factors, **86%** of a product's five nearest neighbors (in the sense of the cosine of their factors) belong to its category, against about 26% if the neighbors were drawn at random. The factors are therefore not categories: they capture tastes that largely, but not exactly, match the way the catalog is organized. (The data were made with six latent factors, partly shared by the products of a same category; the model recovers this trace without knowing either the categories or this truth.)

> ⚠️ **Do not read too much into the axes.** Latent factors are defined only **up to a rotation**: if we replace $P$ by $PA$ and $Q$ by $QA^{-\top}$ for an invertible matrix $A$, the product $PQ^\top$ is unchanged (and so is the penalty, for an orthogonal rotation). A direction of the factor space therefore has no meaning of its own; only the **distances** and the **dot products** count. Naming an axis "a taste for the traditional" is a story we tell ourselves, not a result.

> ✅ **Key takeaways (7.3).**
> - Factorization approximates $R\approx PQ^\top$: each customer and each product gets a vector of $k$ **latent factors**, and the affinity is their dot product. It **generalizes** to products with no buyers in common.
> - We minimize a **regularized** (Ridge) reconstruction error by **SGD** or by **alternating least squares** (each step is a Ridge regression).
> - For purchases, we weight by **confidence**: empty cells get a low weight, purchases a weight of $1+\alpha$.
> - Truncated SVD is a simple baseline, which treats the empty cells as zeros.
> - $k$ and $\lambda$ are tuned on the validation set; too many factors without regularization = overfitting.

> 📒 **Practice.** Workbook, chapter 7: applications 7.3 (implicit ALS written by hand) and 7.4 (factorization of the explicit ratings by SGD), exercises 7.7 to 7.9.


## 7.4 Evaluation and cold start

The three previous sections compared methods on the validation set, with metrics that were announced but not yet defined. This last section does the careful work that, since chapter 1, has been the common thread of the volume: defining precisely what we measure, comparing the methods **honestly** on the test set, asking what these figures do not say, and looking at what happens when the customer or the product is **new**.

### 7.4.1 Evaluating a ranking

For a given customer, a system produces an ordered list of $k$ products (here $k=10$). We have the set of **relevant** products for this customer: those they actually bought and that we had set aside (test set). Five complementary metrics compare the list with this set.

- **Precision@k**: the share of the $k$ recommended products that are relevant. It answers: "how much of my display is useful?".
- **Recall@k**: the share of the relevant products that appear in the list. It answers: "what share of what the customer wanted did I find?".
- **Hit rate@k**: the share of customers for whom **at least one** relevant product appears in the list.
- **MAP@k** (*mean average precision*): for each customer, we average the precision at the ranks where a relevant product appears, then we average over the customers. It rewards **placing the right products high**.
- **NDCG@k** (*normalized discounted cumulative gain*): we give each relevant product a gain of $1/\log_2(\text{rank}+1)$, which decreases with the rank; we add up (DCG), then divide by the maximum possible value (IDCG) to get a number between 0 and 1.

**Worked by hand.** A list of $k=5$ products, the second and fourth of which are relevant; the customer had **3** relevant products in all in the test set (the third was not recommended).

| Rank | 1 | 2 | 3 | 4 | 5 |
|---|:-:|:-:|:-:|:-:|:-:|
| Relevant? | no | **yes** | no | **yes** | no |

- Precision@5 $=2/5=0.4$; recall@5 $=2/3\approx0.667$; hit@5 $=1$.
- Precision at the ranks of the hits: $1/2$ at rank 2, $2/4$ at rank 4. The average precision (AP) is the sum of these precisions divided by the number of relevant products (capped at $k$), that is, $(0.5+0.5)/3\approx0.333$.
- DCG $=\dfrac1{\log_23}+\dfrac1{\log_25}=0.631+0.431=1.062$. The best possible ranking would place the 3 relevant products at ranks 1, 2 and 3: IDCG $=1+0.631+0.5=2.131$. So NDCG@5 $=1.062/2.131\approx0.498$.


> 💡 **Which metric should you choose?** It depends on the use. If we display a long list that the customer scrolls through, **recall** counts. If the display shows only three products, **precision** and position (**NDCG**, **MAP**) count. None of them replaces the final business measure (order value, conversion): they are only offline indicators. In what follows, we use **NDCG@10** as the main metric and **recall@10** as the easy-to-read one.

> ⚠️ **The "false negative" of the evaluation.** A recommended product that the customer did not buy counts as a mistake, even though it may be an excellent choice they had not seen. Evaluating on hidden purchases therefore **underestimates** the real quality of any system, and penalizes more heavily those that recommend little-known products (7.4.4).

### 7.4.2 An honest protocol, and comparisons with uncertainty

Here is the final comparison. It follows the discipline of chapter 1:

1. the hyperparameters were chosen on the **validation set** (sections 7.2 and 7.3);
2. each method is now **retrained on the training and validation sets together** (everything except the test set);
3. it is evaluated **only once** on the test set, which was not used for any choice;
4. each metric comes with a **confidence interval** obtained by bootstrap over the customers (Volume I, section 3.3.5).


```text
            method  recall@10      CI recall  NDCG@10        CI NDCG
            Random      0.070 [0.063, 0.077]    0.044 [0.039, 0.048]
        Popularity      0.244 [0.232, 0.256]    0.174 [0.165, 0.182]
           Content      0.122 [0.113, 0.130]    0.075 [0.069, 0.080]
 Product neighbors      0.270 [0.258, 0.282]    0.199 [0.189, 0.208]
Customer neighbors      0.288 [0.275, 0.300]    0.209 [0.200, 0.218]
     Truncated SVD      0.255 [0.243, 0.267]    0.179 [0.171, 0.188]
      Implicit ALS      0.295 [0.282, 0.307]    0.216 [0.206, 0.225]
```

```text
                       comparison  NDCG@10 gap          95% CI
        Implicit ALS − Popularity       0.0420  [0.036, 0.048]
  Customer neighbors − Popularity       0.0352  [0.030, 0.041]
   Product neighbors − Popularity       0.0250  [0.018, 0.031]
Implicit ALS − Customer neighbors       0.0068  [0.002, 0.011]
 Implicit ALS − Product neighbors       0.0169  [0.011, 0.022]
       Truncated SVD − Popularity       0.0053 [-0.005, 0.015]
customers: ALS better 0.391 | tie 0.446 of which both at zero 0.362 | ALS worse 0.163
```


![Performance of the seven methods on the test set (2,365 customers): NDCG@10 on the left, recall@10 on the right, with the 95% confidence interval obtained by bootstrap over the customers.](figures/ch07-model-comparison.png)

Four things can be read here.

- **All the collaborative methods beat chance and popularity, except truncated SVD**, which only beats chance (NDCG of 0.179 against 0.174 for popularity: the gap is not significant, see below).
- **Implicit ALS is the best**: NDCG@10 of **0.216** (confidence interval [0.206, 0.225]) and recall@10 of **29.5%**. On average, 0.84 of the ten recommended products matches a hidden purchase (precision@10 of 0.084), and almost three hidden purchases out of ten are found. Customer neighbors (0.209) and product neighbors (0.199) follow; popularity reaches 0.174 (recall of 24.4%). The gain of the best method over the baseline is therefore **4 points of NDCG** and **5 points of recall**: real, but not a revolution.
- **Content alone is far behind** (0.075), well above chance (0.044) but below popularity.
- **The levels on the test set cannot be compared with those on the validation set** (0.216 against 0.168 for ALS): the test set hides more purchases per customer (6,523 in all against 3,987), which makes the task easier, and the models are retrained with 23% more purchases. Only comparisons between methods **on the same set** make sense.

The confidence intervals of two methods can overlap even though their **difference** is significant: the two methods are evaluated on the **same customers**, and the comparison is **paired** (chapter 1, section 1.4). So we compute, customer by customer, the difference between their NDCGs, then a confidence interval for the mean of this difference.

The gaps read as follows:

- **ALS clearly beats popularity**: $+0.042$ of NDCG, with an interval of [0.036, 0.048], far from zero.
- **ALS also beats customer neighbors**, narrowly: $+0.0068$, interval [0.002, 0.011]. The interval excludes zero, so on these data factorization is very probably a little better; we must qualify this, however, because the result rests on **a single dataset** and **a single initialization** of ALS. On the validation set, we had not been able to separate the two methods; the test set, which is larger, just about allows it.
- **Truncated SVD cannot be told apart from popularity**: $+0.005$, interval [−0.005, 0.015], which contains zero.
- **The average advantage hides very unequal situations.** ALS does better than popularity for **39.1%** of customers, worse for **16.3%**, and **ties** with it for 44.6%, including 36.2 points where neither finds any purchase. The average gain is the fruit of a clear advantage on a minority of customers.

### 7.4.3 Why a random split can mislead

We evaluated by removing purchases **at random**, customer by customer. In a real project, purchases have dates, and this split raises a problem: the training set contains purchases made **after** some of the purchases in the test set. The model "sees the future": for example, it knows how popular a product will be at the moment we ask it to predict this. Chapter 1 (section 1.1) said so for supervised models; it is even clearer in recommendation, where tastes and catalogs change.

Our data have no dates: we cannot measure the gap. So let us simulate a world where time exists. 2,000 customers and 100 products, two periods; between the two, the popularity of **30 products** changes sharply (some rise, others fall). The goal is to predict the purchases of the **second** period, among the products the customer had not bought in the first. Two protocols:

- **random split**: we mix the two periods, remove 25% of each customer's purchases at random, and train on the rest;
- **time split**: we train on the first period and test on the second.


```text
                   random split  time split
method                                     
Popularity                0.328       0.221
Product neighbors         0.397       0.259
Implicit ALS              0.398       0.260
```

![Recall@10 of three methods in a simulated world where the popularity of 30 products changes between two periods, evaluated with a random split or with a time split.](figures/ch07-random-vs-time.png)

The random split **inflates every performance**: the recall@10 of popularity goes from 0.22 (time split) to 0.33 (random split), that is, **48% more**; that of product neighbors from 0.26 to 0.40 (+53%) and that of ALS from 0.26 to 0.40 (+53%). The model trained on a mixture of the two periods already knows the products that became popular during the second one, which the model "of the past" could not guess. And the random split **also exaggerates the value of personalization**: ALS outdoes popularity by 0.07 of recall in the random evaluation, by only 0.04 in the time-based one. The ranking of the methods stays the same (hyperparameters set without tuning in this simulation, and a single simulation).

> ⚠️ **Practical consequence.** With dated data, **always split in time**: train on the past, validate on the next period, test on the most recent one. It is the same principle as the validation of time series (Volume II, section 4.3). On this dataset without dates, our evaluation by random removal is therefore the best option available, but its figures are **optimistic in absolute terms**; the comparisons between methods are more reliable than the levels.

### 7.4.4 Beyond accuracy: coverage, novelty, popularity bias

A method that always recommends the same ten products can have a good recall and still disappoint the owner: most of the catalog gets no exposure, and customers discover nothing. Three indicators complement accuracy.

- **Coverage**: the share of the 150 products that appear at least once in a list of ten.
- **Novelty**: the average "degree of surprise" of the recommended products, measured by $-\log_2$ of their share of popularity; the higher it is, the more little-known products are recommended.
- The **diversity** of a list: the share of pairs of products in the same list that belong to different categories.


```text
            method  NDCG@10  coverage  novelty (bits)  share of the 10 most popular  diversity
            Random    0.044     1.000           7.695                         0.058      0.748
        Popularity    0.174     0.160           5.711                         0.827      0.801
           Content    0.075     1.000           7.741                         0.048      0.115
 Product neighbors    0.199     0.480           6.016                         0.433      0.614
Customer neighbors    0.209     0.433           5.909                         0.536      0.704
     Truncated SVD    0.179     0.380           6.176                         0.356      0.577
      Implicit ALS    0.216     0.340           5.903                         0.517      0.686
```

These figures call for a few remarks.

- **Popularity covers the catalog least**: only **24 products out of 150** (16%) appear in the lists, **83%** of the slots are taken by the ten best-selling products, and novelty is the lowest (5.7 bits).
- **Among the collaborative methods, coverage is 48%** for product neighbors, 43% for customer neighbors, 38% for SVD and **34% for ALS**. The one with the best accuracy is therefore the one that covers the catalog least in this group: 52% of its slots are taken by the ten most popular products, against 43% for product neighbors.
- **Content covers the whole catalog** (100%) with the highest novelty (7.7 bits, comparable to chance), but its **diversity** is 0.12: its lists come almost entirely from **the same category**, and the customer is locked into what they have already bought. This is the "filter bubble".
- **Chance has perfect coverage and is useless** (NDCG of 0.044): an indicator of variety says nothing about quality when it is read alone.

> 💡 **The accuracy-discovery tradeoff.** These indicators rarely move in the same direction as accuracy. A system that improves coverage and novelty helps the products of the long tail, but takes more risk on each individual recommendation. The right setting depends on a business choice (sell more today, or broaden tomorrow's purchases) that the data alone cannot settle.

### 7.4.5 Cold start

All the previous methods need **history**. What can we do with a customer who has not bought anything yet, or a product that nobody has bought yet? This is the **cold start** problem.

**A new customer.** Let us consider a customer of whom we know only $m$ purchases. We take the customers with at least 11 purchases, set a quarter of them aside as "new", train the models on the others, and reveal only $m$ purchases of each new customer (0, 1, 2, 3, 5 or 8): the goal is to find all the others. For ALS, the factor of a new customer is computed in **a single step** of section 7.3 (*fold-in*), without retraining the model. At $m=0$, no personalized method has anything to work with: they all fall back on popularity.


```text
                 Popularity  Product neighbors  Implicit ALS
known purchases                                             
0                     0.198              0.198         0.198
1                     0.201              0.197         0.210
2                     0.208              0.237         0.240
3                     0.209              0.259         0.248
5                     0.216              0.269         0.274
8                     0.224              0.293         0.294
```

**A new product.** The problem is even harder: a product with no buyer has **no column** that collaborative filtering, or popularity, can use. Only the **content** (category, price) can speak. To measure this, we remove the **26 recent products** (`is_new = 1`) from the training set; for each customer who bought any of them, we rank the 26 recent products from their **other purchases** and look at whether the ones they really bought come out on top. A random list would find on average 5/26 $\approx19.2$% of the purchases among its first five choices.


```text
                    recall@5 among the 26 new  AUC per customer
Random                                  0.195             0.498
Category only                           0.296             0.617
Category and price                      0.290             0.592
```


![Left: recall@10 by number of known purchases of a new customer, for three methods. Right: recall@5 among the 26 recent products, with the line for chance.](figures/ch07-cold-start.png)

**For a new customer**, the curve on the left reads in three stages.

- With no known purchase, **all the methods are level** (recall@10 of 19.8%): by construction, they are popularity recommendations.
- With **a single purchase**, ALS (21.0%) is barely ahead of popularity (20.1%), and product neighbors (19.7%) do slightly worse than it; on 250 new customers, such gaps cannot be measured.
- From **two purchases** on, the gap becomes clear (24.0% for ALS and 23.7% for product neighbors, against 20.8%), and it reaches 7 points at eight purchases (29.4% and 29.3% against 22.4%). Popularity improves a little too, because the products already known are removed from the list, which frees up slots.

In practice, two or three purchases are enough for personalization to take off: hence the value of a welcome process that quickly collects a few preferences.

**For a new product**, content does better than chance: by ranking the 26 recent products by how well their category matches the customer's purchases, we find **29.6%** of their purchases in the first five choices (AUC of 0.62), against 19.5% for a list drawn at random (the expected value is 5/26, that is, 19.2%). Adding the price **brings nothing** (29.0%; AUC of 0.59): in these simulated data, the price is indeed not linked to any taste. The gain is real but modest: a product with no history remains hard to recommend, and this is a reason to **organize its launch** (deliberate promotion, exploration) rather than wait for sales to push it up.

### 7.4.6 Recommendations change the data

The deepest limitation remains. The purchases we learn from did not fall from the sky: they were **influenced by what the site displayed**. A product on display is bought more often *because it is on display*. A model trained on these purchases learns, in part, what the previous model was showing. This is a **feedback loop**.

Let us simulate it. 1,500 customers, 60 products whose real appeal is known (we program it). In each round, the display shows 5 products to each customer; they buy each of them with a probability that depends on their **real taste**; the display of the next round is recomputed from the observed purchases. Four display policies:

1. **the best-selling products** (the popularity ranking of 7.1.5);
2. the best-selling products, with **20% exploration** (one slot in five is drawn at random);
3. ranking by **purchase rate** (purchases divided by exposures, smoothed), with 20% exploration;
4. ranking by purchase rate, without exploration.


```text
                            share of 5 products  products bought (of 60)  correlation with real appeal  best products displayed (of 5)
sales only                                 0.96                    47.25                          0.78                            0.50
sales + 20% random                         0.78                    59.62                          0.82                            0.50
purchase rate + 20% random                 0.83                    59.62                          0.94                            4.62
purchase rate only                         0.80                    45.88                          0.99                            4.88
```

![Feedback loop simulated over 40 rounds (average of 8 simulations) for four display policies: correlation between the observed purchases and the real appeal of the products (left) and number of the five best products on display (right).](figures/ch07-feedback-loop.png)

The table and the curves show a clear result.

- **With ranking by sales alone, the loop closes in on itself**: 96% of the purchases are concentrated on five products, only 47 products out of 60 are bought at least once in the last round, and **the display contains on average only 0.5 of the five truly best products**. Sales measure what we showed, not what customers like.
- **Adding 20% exploration is not enough**: almost all the products are then bought (59.6 out of 60), the correlation with real appeal goes from 0.78 to 0.82, but the display still contains only 0.5 of the five best. The problem is not only to show more products, it is to **read** the sales **correctly**.
- **Ranking by purchase rate** (purchases per exposure) corrects this reading: the correlation rises to 0.94 with exploration and 0.99 without, and the display contains **4.6 to 4.9 of the five best products**.
- **Without explicit exploration, the method still discovers**, but slowly: smoothing gives an optimistic rate to a product that has never been shown, so that unconvincing products leave the display. The blue curve shows about ten rounds during which the display contains almost no good product, before it tips over; and in the last round, only 46 products out of 60 are bought.

> ⚠️ **What this implies in practice.**
> - A recommendation model evaluated **offline** (as here) measures its ability to predict purchases *influenced by the previous system*. Only a **test under real conditions** (A/B test, Volume II, chapter 7) measures the *causal* effect of the recommendations on purchases.
> - We must **set aside some exploration**: from time to time, show products that the model would not have chosen, to learn what we do not know.
> - A recommended product is not always an **extra** product: it may simply have been bought instead of another one (cannibalization). A good indicator is total revenue, not the share of sales that goes through the recommendations.

> ✅ **Key takeaways (7.4).**
> - We evaluate a **ranking**: precision@k, recall@k, hit rate@k, MAP@k, NDCG@k; none replaces the business measure.
> - Protocol: hyperparameters chosen on the validation set, retraining on everything except the test set, a **single** evaluation on the test set, **confidence intervals** and **paired** comparisons.
> - With dated data, **split in time**: a random split lets the model see the future and inflates performance.
> - Coverage, novelty and diversity complement accuracy; popularity is a bias to watch.
> - **Cold start**: with no history, everything falls back on popularity; content is the only recourse for a new product.
> - Recommendations alter future purchases: plan for exploration, and validate with real tests.

> 📒 **Practice.** Workbook, chapter 7: applications 7.5 (metrics and confidence intervals), 7.6 (cold start), 7.7 (random versus time split), 7.8 (feedback loop) and 7.9 (mixing methods and diversity), exercises 7.10 to 7.12.


## Chapter 7 summary

You can now:

- **frame** a recommendation problem as a **ranking** problem (and not as rating prediction), tell **explicit** from **implicit** feedback, and avoid mistaking an empty cell for a refusal;
- work with the **sparse interaction matrix** and **cosine similarity** (for binary purchases, $\cos(i,j)=n_{ij}/\sqrt{n_in_j}$);
- build two **baselines** to beat, **popularity** and **content-based filtering**, and explain why the first is so hard to outdo;
- write a **neighborhood collaborative filter** (customers or products), **center** it when ratings are available, protect it with **shrinkage** and tune its neighborhood on the validation set;
- explain **matrix factorization** $R\approx PQ^\top$, its **regularized** least squares objective, the **SGD** and **ALS** algorithms, the **confidence weighting** of implicit feedback and the place of **truncated SVD** as a baseline;
- **evaluate a ranking** with precision@k, recall@k, hit rate@k, MAP@k and NDCG@k, compare methods with **paired confidence intervals**, and look beyond accuracy (**coverage**, **novelty**, **diversity**);
- recognize the pitfalls specific to recommendation: the **random split**, which inflates the results when the data are dated, the **cold start** (new customer, new product) and the **feedback loop** between recommendations and purchases.

One message to remember: **on this catalog, a very simple method (popularity) already does almost everything, and personalization adds only a few points**, measurable only with a rigorous protocol. Most of the time, the bulk of the work on a recommender system is not the algorithm, but the quality of the evaluation, the handling of cold start, and the exploration that sustains the data it feeds on.

> 📒 **Practice.** Workbook, chapter 7: applications 7.1 to 7.9 and exercises 7.1 to 7.12.

The next chapter of the volume (chapter 8, also optional) turns the problem around: when **labels** are missing or expensive to obtain, how do we learn from few labeled examples, and which ones should we ask for first?


---

# Chapter 8: ➕ Semi-Supervised and Active Learning

> 🧭 **Additional chapter.** This chapter is entirely optional: chapters 1 to 5 can be read and understood without it. It is for anyone who runs into a very common practical problem: **plenty of data, but very few labels**.

> "Data comes in floods; labels are paid for drop by drop."

Throughout this volume, we have assumed that each row of the table came with its **answer**: did this customer leave or not, does this image show a 3 or an 8, is this order a fraud. In real life, that answer often has a **price**:

- to know whether a customer has left, you have to **wait** three months, or call them (a few dollars per call);
- to know whether an image shows a given digit, or a given defect on a product, a **human** has to look at it;
- to know whether an order is fraudulent, you need an **investigation**.

The shop has tens of thousands of rows of *raw* data (customers, images, orders) but only a few dozen *labeled* rows. Two families of methods respond to this situation, with two different questions:

| | **Question asked** | **What to remember** |
|---|---|---|
| **Semi-supervised learning** | "Can the **unlabeled** data I already have help me learn better from few labels?" | make use of what you have **for free** |
| **Active learning** | "If I can only pay for $b$ labels, **which ones** should I ask for?" | choose what you **buy** |

> 💡 **Intuition.** Imagine you are learning to recognize mushrooms. An expert is available for one hour. You can (1) *look at thousands of photos without captions* and tell yourself "these two look alike, so they are probably the same species": that is **semi-supervised** learning; or (2) *choose carefully the ten mushrooms you will show the expert*, bringing the ones that make you hesitate the most: that is **active** learning. The two can be combined.

## The path of this chapter

- **8.1 Why, and under which assumptions**: what unlabeled data *can* bring, the four assumptions that make it possible, the cases where it **hurts**, and the only honest evaluation tool of this chapter, the **learning curve by label budget**.
- **8.2 Self-training and label propagation**: two concrete methods, one that labels the easy cases by itself, the other that lets the labels "flow" along a similarity graph.
- **8.3 Active learning**: the loop "train, choose, ask, start again", the selection criteria (uncertainty, margin, entropy, committee, density), the **sampling bias trap**, the **cold start** and a small cost calculation.

> 📒 **Practice.** The workbook for this chapter contains eight guided applications (learning curves, self-training, propagation, co-training, an active loop written by hand, committee, sampling bias, cost calculation) and twelve solved exercises. Each section of the book points to the ones that extend it.

## The data of the chapter

Two datasets will serve from start to finish, **with nothing to download**:

| Dataset | Nature | Size | Role |
|---|---|---|---|
| **Handwritten digits** (`load_digits` from scikit-learn) | **real**: 8 × 8 pixel images of handwritten digits, 10 classes | 1,797 images; we keep 1,347 of them as a **pool** to be labeled and 450 as a **test set** | well-grouped classes: the case where the methods of this chapter shine |
| **Customers of the shop** (`data/customers_ml.csv`, Volume III) | **simulated**: 12,000 customers, churn at 90 days (14%) | 9,000 in the pool, 3,000 in the test set | mixed features (numbers, categories) and overlapping classes: the case where these methods **disappoint** |

The labels of these two datasets are in fact all known: this is what lets us **simulate** a limited label budget (we "hide" almost all the labels, then measure what the methods can do) and check, at the end, whether they guessed right. The customers are harder: features of different natures and overlapping classes, as in real life.

> ⚠️ **A convention to know.** In scikit-learn, an observation **without a label** is marked by the value `-1` in the label vector. Semi-supervised methods receive the *whole* feature table $X$, and a vector $y$ in which only a few entries are filled in.

```python
y_partial = np.full(len(y), -1)              # -1 = "no label"
y_partial[labeled_indices] = y[labeled_indices]
```


## 8.1 Why, and under which assumptions

Before presenting any method, we need to understand **why** unlabeled data could help, under which **conditions**, and how to **check honestly** that it does. This section sets the framework; the next two use it.

### 8.1.1 The problem of expensive labels

Let us take up the notation of this volume. We have two batches of data:

- a small **labeled** set $\mathcal L=\{(x_i,y_i)\}_{i=1}^{n_\ell}$, where the answer $y_i$ is known;
- a large **unlabeled** set $\mathcal U=\{x_j\}_{j=1}^{n_u}$, where only the features $x_j$ are known.

The typical situation is $n_u\gg n_\ell$: a few dozen labeled examples, thousands of others with no answer. There are three ways to deal with it:

| Paradigm | What is used | What is produced |
|---|---|---|
| **Supervised** | only $\mathcal L$ | a model $f$ that predicts $y$ from $x$ |
| **Unsupervised** | only the $x$ | clusters, axes, a structure (chapter 3) |
| **Semi-supervised** | $\mathcal L$ **and** $\mathcal U$ | a model $f$, learned with the help of the structure of $\mathcal U$ |

Two shades of vocabulary are useful for reading the literature:

- learning is **transductive** when the only goal is to label the points of $\mathcal U$ that we *already* have at hand (typically: the 5,000 customers in the database to be qualified);
- it is **inductive** when we want a model $f$ able to predict on **new** points (tomorrow's customers).

> 💡 **The only measure of success.** A semi-supervised method is worth something only if it does better than the **supervised model trained on the same labels** $\mathcal L$. Comparing it with a model that had *more* labels would make no sense: what matters is precisely what is gained **for the same label budget**.

### 8.1.2 What unlabeled data brings

A point $x_j$ without a label tells us nothing, on its own, about its class. So how could it help? Because **all the** $x_j$ **together** tell us about the distribution of the features, $p(x)$: where the data concentrate, where the gaps are, what shape the clusters have. If this structure is **linked** to the class, the information is valuable.

**A tiny example, entirely by hand.** One feature $x$, two classes A and B. Only two customers are labeled:

- customer A is at $x=-1.4$;
- customer B is at $x=+0.6$.

Trained on these two points, a "nearest center" classifier puts its boundary in the middle: $(-1.4+0.6)/2=-0.4$. But six other customers, **without labels**, have been observed:

$$-2.1,\quad -1.8,\quad -1.2,\qquad +1.3,\quad +1.7,\quad +2.0.$$

They **clearly form two bunches**, one to the left and one to the right of an empty gap around $0$. The boundary at $-0.4$ passes closer to the left bunch than to the right one: it is suspicious. Let us correct it in one step:

1. **Provisionally label** each unlabeled point according to the current boundary ($-0.4$): the three on the left are classified as A, the three on the right as B.
2. **Recompute the centers** with all the points: $\bar x_A=\dfrac{-1.4-2.1-1.8-1.2}{4}=-1.625$ and $\bar x_B=\dfrac{0.6+1.3+1.7+2.0}{4}=1.4$.
3. **Recompute the boundary**: $\dfrac{-1.625+1.4}{2}=-0.1125$.

If the two classes are bells of the same width, placed symmetrically on either side of $0$, the true boundary is at $0$. The boundary has moved from $-0.4$ to $-0.11$: **it has come closer to the middle of the gap**, thanks to the six unlabeled points.


> 📐 **The principle behind the example: the mixed likelihood.** Suppose a generative model $p(x,y\mid\theta)=p(y)\,p(x\mid y,\theta)$ (for example, two normal distributions). For a labeled point, the contribution to the log-likelihood is $\log p(x_i,y_i\mid\theta)$. For an **unlabeled** point, we do not see $y_j$; we **sum** over all its possible values:
> $$\ell(\theta)=\sum_{i\in\mathcal L}\log p(x_i,y_i\mid\theta)\;+\;\sum_{j\in\mathcal U}\log\sum_{c}p(y_j=c)\,p(x_j\mid y_j=c,\theta).$$
> The second term is exactly that of a **mixture of distributions** (we met Gaussian mixtures in section 3.3 of this volume). It is maximized with the **EM** algorithm: the **E** step computes, for each unlabeled point, the probability $r_{jc}=P(y_j=c\mid x_j,\theta)$ ("how much does this point belong to class $c$?"); the **M** step re-estimates $\theta$ by counting each point in proportion to these probabilities, the labeled points counting for 1 in their class. The example above is a **hard** version of EM: the probabilities $r_{jc}$ are 0 or 1.
>
> **What to remember**: unlabeled points act only through the term $\log p(x_j\mid\theta)$, that is, through what they say about **the distribution of the $x$**. They can help **only if** this distribution contains information about the boundary between classes.

### 8.1.3 The four assumptions that make it possible

The theory and practice of semi-supervised learning rest on a few **assumptions about the world**, never verifiable with 100% certainty:

| Assumption | In one sentence | What it allows |
|---|---|---|
| **Smoothness** | two points that are **close** in a **dense** region probably have the same label | passing a label on to the neighbors |
| **Cluster** | the points of the **same cluster** share the same class | labeling a whole cluster from a single one of its points |
| **Low density** | the boundary between classes runs through a **sparsely populated** region | moving the boundary toward the gaps (our example by hand) |
| **Manifold** | the data live near a surface of low dimension, and what counts is distance **along that surface** | using a neighborhood graph rather than the distance "as the crow flies" |

Let us see them at work on two sets of 300 points in two dimensions. At the top, two interleaved "moons": the clusters are sharp, the natural boundary runs through the gap. At the bottom, two clouds that **overlap**: there is no gap, and the structure of $p(x)$ says nothing more than the labels do. In both cases, we give only **three labels per class**.


![At the top, two interleaved moons: with three labels per class, a supervised model draws a straight boundary; propagation, which relies on the shape of the clusters, follows the gap between the moons over most of its length. At the bottom, two overlapping clouds: there is no gap to exploit, and propagation brings nothing. The colored points are the six labeled points, the gray points are the others. Each row shows a representative draw (the one whose gain is closest to the mean gain over 20 draws).](figures/ch08-assumptions-moons.png)

Over 20 different draws of the six labels, the mean accuracy on the moons goes from **0.82** (supervised) to **0.90** (propagation): a clear gain, which comes from the fact that the method has *seen* the shape of the two crescents. On the overlapping clouds, it **does not move** (0.59 for the supervised model, 0.57 for propagation, a difference much smaller than the standard deviation from one draw to the next).

> ⚠️ **Same algorithm, two opposite results.** Nothing in the method warned it of what was going to happen. The **structure of the data** decides. Before turning to semi-supervised learning, always ask yourself: *is it plausible that the shape of $p(x)$ says something about the boundary between classes?*

### 8.1.4 When it helps, when it hurts

There is no "free lunch": unlabeled data is not always a good deal. Here are the situations to watch for.

| Situation | Effect | Why |
|---|---|---|
| **The assumption is true** (sharp clusters, manifold) | a **gain**, often large when labels are very rare | the information in $p(x)$ is useful |
| **The assumption is false** (overlapping classes, heterogeneous features) | **no gain**, or even a **loss** | the method "follows" a structure unrelated to the classes |
| **The available labels are imbalanced or not very representative** | the method **amplifies** the flaw | it extends what it thinks it knows to all the neighbors |
| **The unlabeled data comes from elsewhere** (another period, another population) | a **loss** is likely | $p(x)$ is no longer that of the target problem |
| **A model that is wrongly sure of itself** (self-training) | **drift** | it feeds on its own errors (section 8.2.2) |

Here is a numerical example of the third case, on our handwritten digits. We draw 50 labels, but in an **imbalanced** way: each image of a 0 is six times more likely to be drawn than an image of any other digit. On average, 39% of the labels are then "0"s, against the 10% expected.


With these badly distributed labels, the supervised model reaches an accuracy of **0.70**; propagation (which relies on the neighborhood graph) remains robust, at **0.89**; but **self-training** *drops* to **0.65**, below the supervised model: it takes its own prejudices for certainties. We will look at the mechanism in 8.2.2.

> 💡 **Rule of thumb.** If in doubt, start with the **unsupervised** method of your choice (chapter 3): see whether clusters exist and whether they resemble your classes on the small labeled sample. If so, semi-supervised learning has a good chance of helping; if not, go straight to active learning (section 8.3), which does not make this bet.

### 8.1.5 Evaluating at a fixed label budget: the learning curve

The right way to measure the value of a method of this chapter is to draw a **learning curve by label budget**: we vary the number $n_\ell$ of available labels, and for each value we measure quality on a labeled **test set**, kept apart. The protocol is strict:

1. **A fixed test set**, drawn at random, never used to learn or to choose anything (section 1.1). Here: 450 images, **all** labeled.
2. **A pool** in which almost all the labels are "hidden" (here 1,347 images).
3. For each budget $n_\ell$: draw **several** different sets of labels (here 10, with fixed seeds), because a single draw is misleading when $n_\ell$ is small.
4. **The same labels for all the methods**: the comparison is then **paired**, and the difference is due to the method and not to the luck of the draw.
5. Report **the mean and the standard deviation** (or an interval) over the draws, not a single value.
6. **No fine-tuning** on the test set. And be careful: with 10 labels, no serious cross-validation is possible. If you set labels aside to tune a hyperparameter, **they count in the budget**.

Here is the curve of the **supervised model alone** (a logistic regression) on the digits. It is the baseline to beat.


![Accuracy of a logistic regression on the test set of handwritten digits, by number of labeled images (mean and standard deviation over 10 draws; logarithmic scale on the horizontal axis). The curve rises very fast with the first labels, then flattens toward the value obtained with all the labels.](figures/ch08-supervised-curve.png)

Three ways to read this curve:

- **It is very steep at the start.** With 10 labels, accuracy is **0.43**; with 50, **0.78**; with 100, **0.87**. This is the regime where the methods of this chapter have the most to offer.
- **It then flattens.** With 200 labels, **0.93**; with all 1,347, **0.97**. Past a certain budget, additional labels bring little: active learning (8.3) tries to *reach this plateau sooner*.
- **The spread between draws is huge at small budgets**: **± 0.08** with 10 labels, against ± 0.01 with 100. Over our ten draws of 10 labels, accuracy goes from **0.33** to **0.57**: a single draw could make us believe any value in that range. This is why we **repeat** the draws.

> ✅ **Key takeaways.**
> - Semi-supervised learning uses the **unlabeled** points to learn the shape of $p(x)$; active learning chooses **which points to have labeled**.
> - Unlabeled data helps only if $p(x)$ says something about the classes: the **smoothness**, **cluster**, **low density** and **manifold** assumptions. Same method, same budget: a gain on interleaved moons, nothing on overlapping clouds.
> - A method is only worth what it adds to the **supervised model trained on the same labels**. Badly distributed labels can make a method **lose** what it used to gain.
> - The measuring tool is the **learning curve by label budget**: fixed test set, repeated draws, **same labels** for all the methods, mean and standard deviation.

> 📒 **Practice.** Workbook, chapter 8: application 8.1, exercises 8.1 to 8.3.


## 8.2 Self-training and label propagation

Two concrete families of methods make use of unlabeled points. **Self-training** lets the model label by itself the cases it is sure of, then train on them. **Label propagation**, on the other hand, lets the known labels "flow" along a similarity graph. We build both by hand, then measure them on our two datasets, with the learning curves of section 8.1.5.

### 8.2.1 Self-training

The idea is that of the good student who corrects their own work: train a first model on the few labels, have it **predict** the unlabeled points, keep the predictions it is **very sure** of, add them to the training set as if they were true (these are called **pseudo-labels**), and start again.

> 📐 **Self-training algorithm**, with a confidence threshold $\tau\in(0,1)$:
> 1. Train the model $f$ on $\mathcal L$.
> 2. For each $x_j\in\mathcal U$, compute the predicted class $\hat y_j$ and the confidence $p_j=\max_c P(c\mid x_j)$.
> 3. For each $j$ such that $p_j\ge\tau$: add $(x_j,\hat y_j)$ to $\mathcal L$ and remove $x_j$ from $\mathcal U$.
> 4. Go back to step 1 until no point exceeds the threshold (or a maximum number of rounds is reached).

The base model can be **any** classifier able to give probabilities. In scikit-learn, self-training is a wrapper around this model, and all you need to do is pass the whole table with the partial labels (the `-1` convention, introduction of the chapter):


```python
from sklearn.semi_supervised import SelfTrainingClassifier

base = LogisticRegression(max_iter=2000)
auto = SelfTrainingClassifier(base, threshold=0.9).fit(Xp, y_partial)
alone = LogisticRegression(max_iter=2000).fit(Xp[labeled_indices], yp[labeled_indices])
print("self-training:", round(auto.score(Xt, yt), 3), "| supervised alone:", round(alone.score(Xt, yt), 3))
```
<!--output-->
```text
self-training: 0.831 | supervised alone: 0.831
```

On this draw of 50 labels, self-training does **exactly as well** as the supervised model alone (0.831 on both sides): it brought nothing. A single draw proves nothing, one way or the other. Let us measure over 10 draws, varying the threshold. For each threshold, we also give **how many** pseudo-labels were added and **what share was correct** (we know it, because we hid the true labels without losing them).


| Threshold $\tau$ | Accuracy on the test set | Pseudo-labels added (mean) | Share of pseudo-labels that are correct |
|---:|---:|---:|---:|
| 0.60 | 0.759 | 1,216 | 0.783 |
| 0.80 | 0.593 | 888 | 0.734 |
| 0.90 | 0.706 | 176 | 0.912 |
| 0.95 | 0.781 | 2 | 1.000 |
| 0.99 | 0.782 | 0 | (none) |

The supervised model alone, with the same 50 labels, reaches **0.782**. No threshold does **better**. The two extremes are instructive:

- at $\tau=0.99$ and $\tau=0.95$, the model is never sure enough of itself: almost no pseudo-label is added, and the result is that of the supervised model alone (**0.78**);
- at $\tau=0.6$ or $0.8$, the model adds **hundreds** of pseudo-labels, of which **about a fifth to a quarter are wrong** (0.78 and 0.73 correct): it learns from its own errors.

The intermediate threshold of 0.90 is the most deceptive: 91% of the 176 pseudo-labels are correct, but the wrong ones are **wrong with confidence**, and the final accuracy still drops to 0.71.

### 8.2.2 Why self-training can fool itself

What we have just seen is not an accident of tuning: it is the **confirmation bias** of the method. Three mechanisms add up.

1. **Confidence is not a probability of being right.** Trained on 50 images, our logistic model starts out rather cautious: on the test set, it announces a confidence of 52% on average, and it is right 78% of the time. But once retrained on hundreds of its own predictions, it becomes **too sure of itself**: with $\tau=0.8$, on the images where the final model announces more than 0.9 (0.97 on average), it is wrong one time in four. A threshold of 0.9 on a badly calibrated probability (section 5.2) is not a threshold of 90% success.
2. **The error becomes data.** A wrong pseudo-label enters the training set with the same weight as a true label. In the next round, the model adapts to it, and becomes *more* sure of itself on neighboring points: the error is **reinforced** instead of being corrected.
3. **The class that is already in the majority spreads.** Let us go back to the imbalanced set of labels of 8.1.4 (39% of "0" among the labels, against 10% in the population) and look at the classes of the pseudo-labels that are added.


On average, **88%** of the pseudo-labels added are "0"s (and 85% of these points really are 0s: the model does not make many mistakes on them), whereas "0"s make up only 10% of the images. The points the model considers safe are, by very far, those of the class it has seen the most: it adds them in bulk to its training set, the initial imbalance **gets worse** (this is the most plausible explanation, which we have not isolated with a dedicated experiment), and accuracy falls to 0.65 (section 8.1.4).

> ⚠️ **When self-training can work.** It has its good cases: when the initial model is already **good** (around 90% accuracy) and the clusters are well separated, adding its easy cases widens the base a little without polluting it. But that is exactly the case where you *least* need semi-supervised learning. With very few labels and a mediocre model, it is at its most dangerous.

Some usual safeguards: a **high** threshold; a **calibrated** probability (section 5.2); adding pseudo-labels **class by class**, in proportion to their expected frequency, rather than with a global threshold; never evaluating yourself on the pseudo-labels; and above all **comparing with the supervised model alone on the same labels**.

### 8.2.3 Co-training

**Co-training** is a variant that limits confirmation bias by having **two** models help each other. We assume that each observation has **two "views"** $x=(x^{(1)},x^{(2)})$, that is, two sets of features, and that:

1. **each view is sufficient** to predict the class (each carries enough information for a decent model);
2. the two views are **independent given the class**.

We train one model per view; each one labels the unlabeled points it is most sure of, and **these pseudo-labels are used to train the other**. The idea is that an error of the first model is, by independence, an "ordinary" case for the second, which can correct it.

The classic example is a web page, described by its **text** and by the **links that point to it**. For the shop, we could imagine describing a customer by their **purchasing behavior** on one side and by their **declared profile** (age, city) on the other, if each were enough to predict an attribute.

The conditions are **demanding** and rarely met. On our handwritten digits, we can try taking as views the **top half** and the **bottom half** of the image: neither half is sufficient on its own, and they are strongly dependent (they describe the same pen stroke). The workbook offers this attempt (application 8.4); it ends in an **instructive failure**, much worse than the supervised model alone. This is the lesson to remember: a method whose assumptions do not hold is not "a little less effective", it can be downright harmful.

### 8.2.4 Propagating labels along a graph

Let us change our point of view. Instead of a model that learns from its own predictions, let us build a **similarity graph** between *all* the points (labeled or not) and let the labels **spread** from neighbor to neighbor, like ink in a network of channels.

**The graph.** Each observation is a **node**. We connect two nodes that are close: for example, each point to its $k$ nearest neighbors. We obtain a matrix of **weights** $W$ ($W_{ij}>0$ if $i$ and $j$ are neighbors, 0 otherwise, $W$ symmetric), the **degrees** $d_i=\sum_jW_{ij}$, and the normalized matrix
$$S=D^{-1/2}\,W\,D^{-1/2},\qquad S_{ij}=\frac{W_{ij}}{\sqrt{d_i\,d_j}}.$$

**The spreading.** Let $Y$ be the label matrix ($n\times c$): row $i$ is the indicator vector of the class if $i$ is labeled, and zero otherwise. We start from $F^{(0)}=Y$ and repeat
$$F^{(t+1)}=\alpha\,S\,F^{(t)}+(1-\alpha)\,Y,\qquad \alpha\in(0,1).$$
In each round, each node receives a weighted sum of its neighbors' scores (the term $\alpha SF$), while keeping a share $(1-\alpha)$ of its original label (which prevents the known labels from being diluted). At the end, each node receives the class with the **highest score**: $\hat y_i=\arg\max_c F_{ic}$. This is the **propagation** algorithm (more precisely, *label spreading*) of Zhou et al.

> 📐 **Why it converges, and to what.** The key point is that the eigenvalues of $S$ lie in $[-1,1]$. Indeed, $S=D^{-1/2}WD^{-1/2}$ is **similar** to $P=D^{-1}W$ (since $S=D^{1/2}PD^{-1/2}$), and $P$ is a **stochastic** matrix (its rows are nonnegative and sum to 1), whose eigenvalues have modulus at most 1. The spectral radius of $\alpha S$ is therefore at most $\alpha<1$. Unrolling the recurrence:
> $$F^{(t)}=(\alpha S)^tY+(1-\alpha)\sum_{s=0}^{t-1}(\alpha S)^sY\ \xrightarrow[t\to\infty]{}\ F^*=(1-\alpha)\,(I-\alpha S)^{-1}\,Y,$$
> because $(\alpha S)^t\to0$ and the Neumann series $\sum_s(\alpha S)^s$ converges to $(I-\alpha S)^{-1}$. **So there is no need to iterate**: solving one linear system is enough.
>
> **What is being minimized.** $F^*$ is the unique minimizer of
> $$J(F)=\tfrac12\sum_{i,j}W_{ij}\Bigl\|\tfrac{F_i}{\sqrt{d_i}}-\tfrac{F_j}{\sqrt{d_j}}\Bigr\|^2+\mu\,\|F-Y\|_F^2,\qquad \mu=\tfrac{1-\alpha}{\alpha}.$$
> The first term is a **smoothness** term: it is small when two close nodes have close scores (this is the smoothness assumption of 8.1.3). The second is a **fidelity** term: it asks us not to stray too far from the known labels. Expanding, the first term equals $\operatorname{tr}\bigl(F^\top(I-S)F\bigr)$, and setting the gradient to zero gives $(I-S)F+\mu(F-Y)=0$, that is, $F=\frac{\mu}{1+\mu}\bigl(I-\frac{1}{1+\mu}S\bigr)^{-1}Y$, which is exactly $F^*$ with $\alpha=1/(1+\mu)$.

**Worked by hand: six nodes.** Two triangles connected by a single edge: nodes $1,2,3$ on one side, $4,5,6$ on the other, and the edge $3$–$4$ in the middle. Node 1 is labeled **A**, node 6 is labeled **B**, the other four are not labeled. The degrees are $d=(2,2,3,3,2,2)$. The normalized weights we need are

$$S_{12}=\frac1{\sqrt{2\cdot2}}=0.5,\qquad S_{13}=S_{23}=\frac1{\sqrt{2\cdot3}}\approx0.408,\qquad S_{34}=\frac1{\sqrt{3\cdot3}}=\tfrac13,$$

and symmetrically on the other side ($S_{56}=0.5$, $S_{45}=S_{46}\approx0.408$). Take $\alpha=0.5$. Let us compute the first round for the column of class A, starting from $F^{(0)}_A=(1,0,0,0,0,0)$:

- node 1: $0.5\cdot(S_{12}\cdot0+S_{13}\cdot0)+0.5\cdot1=0.5$;
- node 2: $0.5\cdot S_{21}\cdot1+0=0.5\cdot0.5=0.25$;
- node 3: $0.5\cdot S_{31}\cdot1=0.5\cdot0.408\approx0.204$;
- nodes 4, 5, 6: no neighbor has an A score yet: $0$.

The A score has moved from node 1 to its two neighbors, **weakened** by the distance. In the second round, it reaches node 4 (through the edge $3$–$4$), still very faintly. The two columns are computed together; letting the process converge (or solving directly for $F^*$), we get:


| Node | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|
| A score | 0.577 | 0.177 | 0.159 | 0.030 | 0.008 | 0.008 |
| B score | 0.008 | 0.008 | 0.030 | 0.159 | 0.177 | 0.577 |
| **Class** | A | A | A | B | B | B |

![Label propagation on six nodes: two triangles connected by one edge. Only nodes 1 (class A) and 6 (class B) are labeled. The final scores (A and B) are shown next to each node; the intensity of the color follows the highest score.](figures/ch08-graph-propagation.png)

The class given to each node matches the **shape of the graph**: the three nodes of the left triangle receive A, those on the right receive B. Notice that node 3, a direct neighbor of node 4 and therefore exposed to both classes, still leans (0.159 against 0.030) toward its own triangle: the label spread **inside** the clusters much more than **between** them, because there are many links within each triangle and only one in the middle. This is exactly the cluster assumption of 8.1.3.

### 8.2.5 Propagation on handwritten digits

Now for practice. For the digits, the graph connects each image to its **7 nearest neighbors** (Euclidean distance between the 64 pixels). Here is the call, similar to the one for self-training:

```python
from sklearn.semi_supervised import LabelSpreading

prop = LabelSpreading(kernel="knn", n_neighbors=7, alpha=0.2).fit(Xp, y_partial)
print("propagation:", round(prop.score(Xt, yt), 3), "| self-training:", round(auto.score(Xt, yt), 3), "| supervised alone:", round(alone.score(Xt, yt), 3))
```
<!--output-->
```text
propagation: 0.949 | self-training: 0.831 | supervised alone: 0.831
```

On this same draw of 50 labels, propagation reaches an accuracy of **0.95**, against 0.83 for the supervised model alone and for self-training. A single draw proves nothing: here is the full learning curve, with the **same labels** for the three methods and 10 draws per budget.


![Accuracy on the test set of handwritten digits by number of labels, for the supervised model alone, self-training and label propagation (mean and standard deviation over 10 draws, same labels for the three methods). Propagation clearly dominates at small budgets; self-training does no better than the supervised model.](figures/ch08-semi-curves.png)

| Labels | 10 | 20 | 50 | 100 | 200 |
|---|---:|---:|---:|---:|---:|
| Supervised alone | 0.429 | 0.577 | 0.782 | 0.874 | 0.927 |
| Self-training ($\tau=0.9$) | 0.429 | 0.577 | 0.706 | 0.840 | 0.923 |
| **Propagation** | **0.540** | **0.779** | **0.913** | **0.940** | **0.966** |

Four observations:

- With **20 labels**, propagation gains **20 points** of accuracy over the supervised model (0.78 against 0.58); with 50, **13 points**. This is considerable, and the gain is **largest where the supervised curve is steepest** (8.1.5).
- The gain **shrinks as the budget grows**: with 200 labels, 4 points. When labels are plentiful, the structure of the graph no longer teaches much that is new.
- Propagation does better than the supervised model in **all 10 draws, at each of the five budgets**.
- Self-training **never does better** than the supervised model: it ties at small budgets (the model is almost never sure of itself), then does worse.

**Transductive or inductive?** With 50 labels, the accuracy of propagation on the unlabeled points *of the pool* (the **transductive** use) and on the test set (the **inductive** use, through `predict`) are very close: 0.90 and 0.91 on average, respectively. For a model meant to predict new customers tomorrow, you have to plan **to propagate again** (or to replace propagation with a classifier trained on its labels): the graph exists only on the points it contains.


**The settings matter, above all the number of neighbors.** With 20 labels, here is the accuracy by $k$ (number of neighbors) and $\alpha$:

```text
             α = 0.2  α = 0.9
neighbors k                  
3              0.290    0.309
7              0.779    0.780
15             0.785    0.780
30             0.775    0.754
60             0.739    0.685
```


- **$k=3$ is catastrophic** (0.29). The scikit-learn graph is **directed**: each image looks only at its own $k$ neighbors (and it counts itself among them, so $k=3$ leaves two real neighbors), and a label can reach an image only if one of those neighbors has already been reached. With $k=3$ and 20 labels, **86%** of the unlabeled images receive **no score at all** (13% with $k=7$, 0.5% with $k=15$): the method has nothing left to say. (A **symmetrized** graph, where two images are connected as soon as one is a neighbor of the other, does not suffer from this defect: see application 8.3 of the workbook.)
- **From $k=7$ to $k=30$**, the result is stable and good (between 0.75 and 0.79). This is the zone where the labels reach almost all the images without mixing the classes.
- **At $k=60$**, the neighbors become too distant: links cross the boundaries between digits and accuracy falls (0.74 for $\alpha=0.2$, 0.69 for $\alpha=0.9$).
- The parameter $\alpha$ matters little as long as $k$ is reasonable.

> ⚠️ **The cost.** A graph with a Gaussian kernel on $n$ points is a dense $n\times n$ matrix: for $n=100{,}000$, that is $10^{10}$ numbers, out of reach. The **$k$-nearest-neighbor** kernel (used here) is **sparse** and scales up. As for the choice of $k$, it cannot be tuned by validation on 20 labels: we choose it on principle (a connected graph, $k$ around 7 to 15) and check it with the diagnostic of the next section.

### 8.2.6 When the graph says nothing: the customers of the shop

Propagation shines on the digits. What about the **customers of the shop**, where we want to predict churn at 90 days with very few labels? Same protocol: labels drawn in their proportions (14% churn; at least 2 positives), quality measured by the **area under the ROC curve** (AUC, section 5.1) since the classes are imbalanced.


| Labels | Supervised (AUC, test) | Self-training (AUC, test) | Supervised (AUC, points reached) | **Propagation** (AUC, points reached) | Share of the pool reached |
|---:|---:|---:|---:|---:|---:|
| 30 | 0.719 | 0.718 | 0.705 | **0.510** | 74% |
| 100 | 0.734 | 0.731 | 0.727 | **0.527** | 96% |
| 300 | 0.791 | 0.792 | 0.787 | **0.577** | 100% |

(Propagation is evaluated on the unlabeled customers that the labels have reached, with the supervised model evaluated on these same customers for comparison: its result there is roughly the same as on the test set.)

The verdict is clear: self-training **changes nothing**, and propagation is **barely better than chance** (AUC from 0.51 to 0.58, against 0.5 for a coin toss) where the supervised model reaches 0.71 to 0.79. Why? Because the assumption of 8.1.3 is false here. A simple diagnostic shows it: **to what extent do the neighbors of a point share its label?**


| | Neighbors with the same label | Share expected by chance |
|---|---:|---:|
| **Digits** (7 neighbors) | **96.9%** | 10.0% |
| **Customers** (7 neighbors) | 80.5% | 75.9% |

On the digits, **97%** of the 7 nearest neighbors of an image show the same digit: the graph is almost perfectly "clean". On the customers, only **80.5%**, barely more than the **75.9%** we would get by choosing neighbors at random (since 86% of the customers do not churn). Among the customers who churn, only 27% of their neighbors also churn (for a base rate of 14%): the link exists, but it is weak. The distance between two customers, computed on 49 features (including 34 dummy columns for cities, channels, devices and categories) of very different natures, **does not reflect what makes customers leave**: a threshold on recency, an interaction between support tickets and returns, that is, thresholds and interactions that the trees of chapter 2 can capture, but a distance cannot. The graph connects customers who look alike *on the surface*, not customers who are alike *in their risk*.

> 💡 **A test to run before propagating.** Even with few labels, you can estimate this rate of **homophily**: among the *labeled* points that are neighbors of each other, what share has the same label? Compare it with the share expected by chance. If the two are close, do not count on propagation. Another avenue is to **first** learn a suitable representation (for example a supervised model on the available labels, then a graph built on its outputs), but this is beyond the scope of this chapter.

> ✅ **Key takeaways.**
> - **Self-training** adds the pseudo-labels the model is sure of. With few labels and a mediocre model, it confirms its own errors and **does not beat** the supervised model alone (digits, 50 labels: never better than 0.78).
> - Errors **reinforce themselves** (confirmation bias); a class already in the majority spreads. Safeguards: a high threshold, calibrated probabilities, a systematic comparison with the supervised model on the same labels.
> - **Co-training** requires two sufficient and independent views: a condition rarely met.
> - **Label propagation** spreads the labels over a similarity graph; it has a closed form, $F^*=(1-\alpha)(I-\alpha S)^{-1}Y$, and minimizes smoothness + fidelity. On the digits, **+20 points** with 20 labels; the choice of $k$ is critical (with $k=3$, most images are never reached).
> - It assumes that **neighbors are alike in their class**: on the customers (80.5% of neighbors with the same label against 75.9% by chance), it fails. **Measure homophily before propagating.**

> 📒 **Practice.** Workbook, chapter 8: applications 8.2 to 8.5, exercises 8.4 to 8.6.


## 8.3 Active learning

Semi-supervised learning makes use of what we already have. **Active learning** asks the other question: *since each label has to be paid for, which ones should we buy?* Instead of having examples drawn at random labeled, we let the **model choose** the ones it has the most to learn from.

### 8.3.1 The idea and the loop

Imagine a student preparing for an exam with a teacher who is available for one hour. A passive student listens to what the teacher chooses to say. An **active** student asks questions about what they do not understand yet. In the same time, they learn faster. Active learning applies this idea to a model: it asks for the labels of the points that, it believes, will teach it the most.

There are three settings; we will work in the first, the most common:

| Setting | Principle | Example |
|---|---|---|
| **Pool-based** | we have a large unlabeled set; in each round, we choose from this set what to have labeled | the 9,000 customers whose future behavior is unknown |
| **Stream-based** | the points arrive one by one; we decide on the fly whether or not to ask for their label | transactions going by |
| **Query synthesis** | the model *invents* the point whose label it wants | rarely possible: a human must be able to label a point that does not exist |

> 📐 **The active learning loop** (pool-based, in batches of $b$ points):
> 1. Choose a small **initial set** and have it labeled; train a model $f$.
> 2. For each unlabeled point $x$, compute a **usefulness score** $u(x)$ (we will see several in 8.3.2 to 8.3.4).
> 3. Have the $b$ points with the **highest scores** labeled; add them to the labeled set.
> 4. Retrain $f$. If the budget is not spent, go back to step 2.

The whole art lies in the choice of the score $u$. For the margin strategy (8.3.2), step 2 comes down to a few lines:

```python
P = model.predict_proba(X_free)                     # model probabilities on the unlabeled points
s = np.sort(P, axis=1)
margin = s[:, -1] - s[:, -2]                        # gap between the two most probable classes
to_ask = free[np.argsort(margin)[:10]]              # the 10 points on which the model hesitates the most
```

> ⚠️ **Two precautions from the start.** A model learned on *chosen* points is no longer learned on a representative sample: this has consequences for the measurement of its quality and for its probabilities (8.3.6). And at the beginning, a model that knows almost nothing does not know what would inform it: this is the cold start problem (8.3.7).

### 8.3.2 Measuring uncertainty

The most natural criterion: ask for the points on which the model **hesitates**. For a point $x$, the model gives probabilities $P(c\mid x)$ for each class $c$. There are three ways to measure hesitation:

| Criterion | Formula (large = more uncertain) | Idea |
|---|---|---|
| **Least confidence** | $1-\max_cP(c\mid x)$ | is the best class improbable? |
| **Margin** | $-\bigl(P(c_1\mid x)-P(c_2\mid x)\bigr)$, where $c_1,c_2$ are the two most probable classes | does the model hesitate **between two** classes? |
| **Entropy** | $-\sum_cP(c\mid x)\ln P(c\mid x)$ | are the probabilities **spread out** over all the classes? |

For two classes, the three criteria are **equivalent**: they rank the points in the same order (the most uncertain is the one whose probability is closest to $1/2$). With three classes or more, they can **diverge**. Here are three candidates for labeling, in a problem with three classes:

| Candidate | Probabilities | $1-\max$ | Gap between the two best | Entropy |
|---|---|---:|---:|---:|
| **a** | $(0.50,\ 0.45,\ 0.05)$ | 0.50 | **0.05** | 0.856 |
| **b** | $(0.40,\ 0.30,\ 0.30)$ | **0.60** | 0.10 | **1.089** |
| **c** | $(0.60,\ 0.20,\ 0.20)$ | 0.40 | 0.40 | 0.950 |

(For example, for candidate a: $-\bigl(0.5\ln0.5+0.45\ln0.45+0.05\ln0.05\bigr)=0.347+0.359+0.150=0.856$.) The three criteria give **three different rankings**:

- **least confidence** puts b first (its best class only has 0.40), then a, then c;
- the **margin** puts **a** first (for the model it is almost a coin toss between two classes: 0.50 against 0.45), then b, then c;
- **entropy** puts b first (probabilities very spread out), then c, then a: it judges candidate a *less* uncertain than c, because the third class is almost ruled out.


Which one should you choose? The **margin** aims precisely at the **decision boundary**: a point with two classes tied is exactly a point that would move the boundary if we knew its true class. When there are many classes (10 digits), entropy, on the other hand, can be high simply because small probabilities are scattered over many unlikely classes, even if the model barely hesitates about the best one: part of the label we "buy" is wasted on irrelevant classes. We will compare the criteria in 8.3.5.

### 8.3.3 The committee of models

Another way to spot a useful point: **ask several models for their opinion** and see whether they disagree. This is the **committee** strategy (*query by committee*).

We build a committee of $M$ models (here $M=5$), all trained on the **current labeled set**, but made different: each one is learned on a **resample with replacement** of the labeled set (bootstrap, Volume I, section 3.3.5). Each model **votes** for a class. The **disagreement** is measured by the **vote entropy**: if $v_c$ is the share of the models that vote for class $c$, the score is $-\sum_cv_c\ln v_c$.

For a committee of five models and two classes:

| Split of the votes | Share of the votes | Vote entropy |
|---|---|---:|
| 5 to 0 | $(1,\ 0)$ | 0 |
| 4 to 1 | $(0.8,\ 0.2)$ | 0.500 |
| 3 to 2 | $(0.6,\ 0.4)$ | 0.673 |

Unanimity gives a score of zero; the most even split gives the highest. So we ask for the labels of the cases that **decide between** the models still plausible: since it reduces the number of models compatible with the data, each label is useful.

The committee has an **advantage** over the margin: it measures the uncertainty *of the model* (what it does not know, for lack of data) and not only the uncertainty *of the data* (a point that is intrinsically ambiguous, where no label will reduce the doubt). Its **cost**: $M$ trainings per round instead of one.

### 8.3.4 Density and representativeness

Uncertainty criteria have a known flaw: they can point to **outliers**. A very atypical point, far from all the other data, puzzles the model; but labeling it teaches almost nothing about the common cases, which make up most of what we want to predict.

To limit this risk, we weight uncertainty by **density**: the value of a point is its uncertainty *multiplied* by its mean similarity to the rest of the pool. A point that is both **uncertain** and **typical** is the best candidate:
$$u(x)=\underbrace{H(x)}_{\text{uncertainty}}\times\Bigl(\underbrace{\tfrac1n\sum_{x'}\operatorname{sim}(x,x')}_{\text{density}}\Bigr)^{\beta}.$$
Here, similarity is the cosine of the angle between two vectors, and $\beta=1$. Another family of criteria, which we will not compute, aims to **estimate directly the reduction in error** that each label would bring (*expected error reduction*): very expensive, because it requires retraining the model for each candidate point and each possible label.

> 💡 **Representative or informative?** **Uncertainty** looks for *informative* points (those that would move the boundary); **density** looks for *representative* points (those that resemble the bulk of the data). Neither is enough on its own. In practice we combine them, or alternate: every other round, a few points drawn at random to stay in touch with the real distribution.

### 8.3.5 Comparing the strategies

Let us compare six strategies on the **handwritten digits**, with the protocol of 8.1.5: the same initial set of 10 images drawn at random for all the strategies, 10 different draws, batches of 10 images, up to 150 labels, accuracy measured on the test set of 450 images. The model is logistic regression.


![Accuracy on the test set of handwritten digits by number of labels asked for, for six selection strategies (mean over 10 draws; bands: standard deviation for random drawing and for the margin). The margin clearly dominates; entropy and entropy weighted by density do worse than random drawing.](figures/ch08-active-digits.png)

| Strategy | 30 labels | 60 | 100 | 150 | First budget where mean accuracy reaches 0.90 |
|---|---:|---:|---:|---:|---:|
| Random | 0.673 | 0.815 | 0.890 | 0.919 | 130 |
| Least confidence | 0.607 | 0.808 | 0.901 | 0.938 | 100 |
| **Margin** | **0.744** | **0.886** | **0.928** | **0.950** | **80** |
| Entropy | 0.576 | 0.755 | 0.864 | 0.917 | 140 |
| Committee | 0.655 | 0.833 | 0.898 | 0.931 | 110 |
| Entropy × density | 0.527 | 0.718 | 0.842 | 0.901 | 150 |

What do we read?

- **The margin is the big winner.** With 60 labels, it beats random drawing by **7 points** (0.886 against 0.815), and it does so in **all 10 draws**. It reaches an accuracy of 0.90 with **80 labels**, against **130** for random drawing: **38% fewer labels**. It is also more **consistent**: the standard deviation from one draw to the next with 60 labels is 0.014, against 0.048 for random drawing.
- **Several strategies are worse than random at the start.** With 30 labels, least confidence (0.607), entropy (0.576) and entropy weighted by density (0.527) are **below** random drawing (0.673), and so is the committee, by a little (0.655). Least confidence overtakes random at the checkpoints of 100 and 150 labels (0.901 against 0.890, then 0.938 against 0.919); entropy never overtakes it in this window (0.917 against 0.919 with 150).
- **The committee then settles in between**: a little better than random with 60 labels (0.833 against 0.815), but far from the margin, at the price of five trainings per round.
- **Density does not help here.** Entropy weighted by density is the **worst** of all. Handwritten digits have almost no outliers: the safeguard costs more than it brings. On noisy data, the verdict could be reversed.

> ⚠️ **Why can a reasonable criterion lose to random?** At the start, the model has seen only a few images of a few digits. Its "uncertainties" are those of an ignorant model: entropy over ten classes, for example, is high for *almost* any image that is not close to a known example, that is, for many very different images, without saying which would be the most instructive. This is a plausible explanation, which these experiments do not prove; what is established is the ranking, measured on the same draws. Above all, remember that **you have to measure**: no strategy is guaranteed to beat random.

### 8.3.6 The sampling bias trap

Let us move on to the **customers of the shop**, where we try to predict churn at 90 days. We start with 40 labels (drawn in proportion to the churn rate, with at least 2 churners), in batches of 20 up to 400. The model is a logistic regression; quality is measured by the AUC on a test set of 3,000 customers drawn at random.


![Left: AUC on the test set by number of labels, for four strategies on the customers of the shop (mean of 10 draws). Right: share of churners among the labeled customers; random drawing stays at the true rate of 14%, the active strategies move far away from it.](figures/ch08-active-customers.png)

Two lessons.

**1. Active learning helps, modestly.** With 400 labels, the AUC is **0.845** for least confidence and **0.843** for the committee, against **0.827** for random. To reach an AUC of 0.80, it takes **200** random labels but **140** with either of these active strategies (30% fewer). Density, here again, hardly helps (180 labels, and only 0.821 with 400).

**2. But the labeled set is no longer representative, and neither are its probabilities.** The graph on the right shows it: among the 400 customers labeled by the least confidence strategy, **38%** are churners, whereas the true rate is **14%**. This is to be expected: by asking for the "borderline" customers, we ended up with many intermediate cases. Random drawing stays faithful (14.5%). A concrete consequence for the **predicted probabilities**: the mean churn probability predicted on the test set is **0.078** for the active model, whereas the truth is **0.14**: the model **underestimates** the risk by 44%. The one trained at random gives 0.142. The ordering of the customers (the AUC) is better; the **levels** of probability are wrong.

> ⚠️ **Three rules of hygiene.**
> 1. **The test set must be drawn at random** and must *never* have been used to choose points. Evaluating an active model on actively chosen points would be doubly misleading.
> 2. **You cannot estimate a rate (of churn, of fraud, etc.) on the labeled set.** It was **chosen** to be atypical.
> 3. **If you need reliable probabilities**, you must **recalibrate** them (section 5.2) on a small labeled sample **drawn at random**.

Let us try rule 3: we have **300 more customers labeled, at random**, and we readjust the probabilities of the model with a one-variable logistic regression ("Platt scaling", section 5.2). After recalibration, the mean probability of the active model goes from **0.078 to 0.141** (the true rate is 0.14), and its **Brier score** (the mean squared error of the probabilities, section 5.1) from **0.1040 to 0.0920**. The model trained at random goes from 0.1014 to 0.0959: once recalibrated, the active model is the better of the two. But these 300 labels have a **cost**: we come back to it in 8.3.8.

### 8.3.7 The cold start

There remains the question of the **first batch**. A model without data does not know what it does not know. Two phenomena combine.

**Classes are missing.** On the digits, 10 images drawn at random cover on average only **6.5 digits out of 10**; the model simply cannot predict classes it has never seen, and its initial accuracy is only **0.37**. On the customers, the probability that a draw of 10 customers contains **no churner** is $0.86^{10}\approx0.22$: training would fail one time in five.

**A simple remedy: medoids.** We first cluster the unlabeled data with k-means (Volume II, section 3.3), then, for each cluster, we have the image **closest to its center** labeled (the *medoid*). With 10 clusters on the digits, the 10 medoids cover on average **9.2 digits** and give a starting accuracy of **0.71**, against 0.37 for 10 random labels.


But what follows is more nuanced. If we then continue with the margin strategy, the advantage of the medoids **melts away quickly**:

| Labels | 10 | 30 | 60 | 100 |
|---|---:|---:|---:|---:|
| Margin, random start | 0.374 | 0.744 | 0.886 | 0.928 |
| Margin, medoid start | 0.713 | 0.781 | 0.887 | 0.926 |

With 60 labels, the two starts are **tied**: the active strategy corrects a bad start by itself in a few rounds. The cold start therefore matters mostly when the budget is **very** small, or when a **rare class** is missing (such as the churners) that the strategy is unlikely to discover by itself: we then guarantee its presence by including, for example, a few customers already known to have left.

### 8.3.8 How much does it bring in?

Active learning is not free: it takes a system able to **retrain** and to **serve** questions to annotators who are waiting, and each round is a trip back and forth. To know whether it is worth it, we reason in **dollars**.

**Assumptions for the calculation** (invented for illustration, to be replaced with your real costs): having one digit image labeled costs **\$0.40**; having one customer labeled (by a phone call) costs **\$4**.


| | Labels to reach the goal | Labeling cost |
|---|---:|---:|
| **Digits**, accuracy $\ge0.90$: random drawing | 130 | \$52 |
| **Digits**, accuracy $\ge0.90$: margin | 80 | \$32 |
| **Customers**, AUC $\ge0.80$: random drawing | 200 | \$800 |
| **Customers**, AUC $\ge0.80$: least confidence | 140 | \$560 |

The savings: **\$20** (38%) on the digits, **\$240** (30%) on the customers. But let us look at the trap of 8.3.6: if you need **calibrated probabilities**, the active model requires 300 additional random labels, that is, **\$1,200**, far more than the \$240 saved. The model trained at random is already right on average (a mean probability of 0.142). The conclusion therefore depends on the **use**:

- if you only want to **rank** the customers (call the 10% most at risk), the AUC is enough, and active learning **saves money**;
- if you want to **put a number** on the risk (compute an expected loss in dollars), the cost of recalibration can **cancel out** the gain.

**When should you stop?** The accuracy gain per label decreases: the further you go, the less an additional label brings. On the digits, here is the gain per batch of 10 labels:

| Batch | 60 → 70 | 100 → 110 | 140 → 150 |
|---|---:|---:|---:|
| Random drawing | +2.6 points | +0.7 point | +0.5 point |
| Margin | +1.2 points | +0.6 point | +0.2 point |

(The gain of the margin is smaller in absolute value because it already starts from higher up.) A simple rule: **continue as long as the expected gain is worth more than the cost**. Suppose that one more point of accuracy is worth **\$5** (an assumption): ten labels cost \$4, so we need a gain of **at least 0.8 point** per 10 labels. With the margin, at 60 labels the gain (1.2 points, or \$5.90) exceeds the cost (\$4): we continue; at 100 labels (0.6 point, or \$2.80), it does not: we stop, somewhere around **80 to 100 labels**.

> ✅ **Key takeaways.**
> - **Active learning** has the most useful points labeled: a loop of *train, score, ask, start again*. It aims for the same level with **fewer labels**.
> - **Criteria**: least confidence, **margin** (hesitation between two classes), entropy, **committee** (disagreement between models), weighting by **density** (to avoid outliers). The criteria differ as soon as there are three classes; on the digits, the **margin** clearly wins (80 labels to reach 0.90 instead of 130), while entropy and density do **worse than random**.
> - The labeled set is not a representative sample: a **random** test set, no estimation of rates on the labeled set, **recalibration** on a small random sample (mean probability 0.078 before, 0.141 after).
> - **Cold start**: 10 random labels cover 6.5 classes out of 10; **medoids** (9.2 classes) help mostly at very small budgets.
> - Reason in **dollars**: the savings on labels can be canceled out by the cost of recalibration; stop when the expected gain no longer covers the cost.

> 📒 **Practice.** Workbook, chapter 8: applications 8.6 to 8.8, exercises 8.7 to 8.12.


## Chapter 8 summary

You can now:

- **place** the two families of methods that respond to the problem of **expensive labels**: **semi-supervised** learning, which makes use of data already available but unlabeled, and **active learning**, which chooses which labels to buy;
- **state** the assumptions that allow unlabeled points to help (smoothness, cluster, low density, manifold), see on an example worked by hand how they move a boundary, and **recognize the cases where they hurt** (overlapping classes, imbalanced labels, heterogeneous features);
- **evaluate honestly** a method with a **learning curve by label budget**: a random and fixed test set, repeated draws, **the same labels** for all the methods, a comparison with the supervised model alone;
- **explain** **self-training** and its confirmation bias, **co-training** and its conditions, and **label propagation** (spreading over a graph, the closed form $F^*=(1-\alpha)(I-\alpha S)^{-1}Y$, the minimization of a criterion of smoothness and fidelity), and compute it **by hand** on six nodes;
- **diagnose** with **homophily** (the share of neighbors with the same label) whether a graph is likely to help: yes on the digits (97%), no on the customers of the shop (80.5% against 75.9% by chance);
- **write** the active learning loop, **compute** the uncertainty criteria (least confidence, **margin**, entropy), the **committee** and the weighting by **density**, and measure which one is best *on your problem* (digits: the margin, 80 labels to reach 0.90 instead of 130);
- **avoid** the traps of active learning: an unrepresentative labeled set and distorted probabilities (0.078 predicted for a true 0.14), a test set that must be drawn at random, the **cold start**;
- **reason in terms of cost**: savings on labels against the cost of recalibration, and the stopping rule "continue as long as the expected gain is worth more than the cost".

Two messages to keep. **Semi-supervised and active learning are not magic wands**: each rests on an assumption about the data, and the only way to know whether it holds is to **measure** at an equal label budget. And **data are not labels**: all the work of this chapter comes down to what you know how to *do* with what you have (the structure) and what you *decide to buy* (the labels).

> 📒 **Practice.** Workbook, chapter 8: applications 8.1 to 8.8 and exercises 8.1 to 8.12.

Chapter 9, also optional, changes the scene: instead of learning from labeled examples, an agent learns to **decide** by interacting with an environment. This is reinforcement learning. Multi-armed bandits bring back an idea from this chapter: choosing *what to try* in order to learn as fast as possible.


---

# Chapter 9: ➕ Foundations of Reinforcement Learning

> "Nobody learns to ride a bike by reading a manual: you fall, you adjust, you start again."

> 🧭 **Supplementary chapter.** This chapter is entirely optional: you can read the volume without it. It assumes chapter 1 (how to evaluate a model) and relies on three results from the earlier volumes: Markov chains (Volume I, section 2.6.2), the A/B test (Volume I, section 3.4.5), and the Bayesian update of a probability (Volume II, section 6.1). It does not depend on chapters 2 to 8.

So far in this volume, a model received a **ready-made table of data** and learned to predict one column. Nobody asked *how* those data had been produced. Yet in the life of a shop, many questions are of a different kind:

- **Which banner should we show** on the home page, when we do not know in advance which one converts best, and every display "wasted" on a bad banner costs sales?
- **When should we order, and how much,** to avoid running out of stock without tying up goods that will not sell?
- **Which offer should we send** to which customer, and at what point in the life cycle, so that they become loyal?

In each case we **act**, the world **responds** (a sale, a stockout, a customer who gives up), and the response depends on what we did. The data we will collect tomorrow depend on the decisions we make today. This is the territory of **reinforcement learning** (RL): learning, by trial and error, **a way of acting** that maximizes a cumulative reward.

## The path through this chapter

- **9.1 Markov decision processes**: the vocabulary (agent, state, action, reward), the notion of **discounted return**, the **Bellman equations** with their proof, and a first algorithm, **value iteration**, computed by hand on an example with three states.
- **9.2 Multi-armed bandits**: the simplest case, with no state, where the only issue is the **explore or exploit** dilemma. We compare the A/B test, ε-greedy, UCB, and Thompson sampling on four banners.
- **9.3 Q-learning**: learning without knowing the rules of the game. We derive the update rule, contrast **Q-learning and SARSA**, and learn to manage a small inventory.
- **9.4 From Q-learning to deep learning**: why the table is no longer enough, what neural networks change, and the precautions to take (badly specified rewards, safety, ethics). A section to read, with nothing to run.

## What changes compared with supervised learning

| | Supervised learning (chapters 1 to 5) | Reinforcement learning |
|---|---|---|
| **What we receive** | labeled examples: the input **and** the right answer | a **reward** after the action, often delayed and partial |
| **Where the data come from** | they already exist (the table is given) | they depend on the **decisions made**: the agent influences what it observes |
| **What we learn** | a function that predicts | a **policy**: which action to take in which state |
| **Its own difficulty** | overfitting | **credit assignment** (which past action explains this gain?) and **exploration** |
| **Evaluation** | a test set kept aside | the cumulative reward obtained **by acting** |

The starting point is the same (data, an objective), but two new difficulties appear: **feedback is delayed** (the order placed today only shows its effect three days from now), and **the data are biased by our own choices** (we do not observe what would have happened with the other banner).

## Three small worlds for the whole chapter

The earlier chapters worked on tables of customers. Here, reinforcement learning needs an **environment** to interact with. No dedicated library is required: we write three simple environments by hand. They are **simulated** (fixed seeds, stated each time), so we know the true parameters, and this lets us check what the algorithm learns.

| Environment | Section | Question | Seed(s) |
|---|---|---|---|
| **Four banners** | 9.2 | which one should we show, when the conversion rates (4.0, 5.2, 5.8, and 7.0%) are unknown? | 900 (200 repetitions), 4, 1, and 77 |
| **The life cycle of a customer** (3 states) and **the inventory** (5 states) | 9.1, 9.3 | which action in which state? | 1 (evaluation), 5 and 100 to 109 (learning) |
| **A warehouse corridor** (4 × 10 grid) | 9.1, 9.3 | how can we cross it without stepping into the danger zone? | 0 to 9, and 3 |

> 📦 **No data to load.** This chapter uses no file: everything is simulated in the text and in the computation blocks. The same environments, with their full code, are rebuilt step by step in the workbook.

> ⚠️ **An introductory chapter, not an engineering manual.** Reinforcement learning "for real" (robotics, games, large-scale online recommendation) requires simulators, a lot of computation, and great caution. Our aim here is to understand **the ideas** and their limits, on problems small enough to be solved **exactly**, so that we can compare the exact solution with what learning finds.


## 9.1 Markov decision processes

This section sets up the language of the whole chapter. We start from a very simple loop (the agent acts, the world responds), we define what the agent tries to maximize, and then we prove the two equations that let us compute it: the **Bellman** equations. They are the thread that leads us all the way to Q-learning.

### 9.1.1 Learning by acting: the agent-environment loop

A reinforcement learning problem is described by two actors and a repeated exchange:

- the **agent** (the one who decides: the owner, or the program that assists her);
- the **environment** (everything else: customers, suppliers, chance).

At each time $t = 0, 1, 2, \dots$:

1. the agent observes the **state** $S_t$ of the situation (the stock level, the type of customer);
2. it chooses an **action** $A_t$ (order 3 units, send an offer);
3. the environment responds with a **reward** $R_{t+1}$ (the day's gain, in \$) and a **new state** $S_{t+1}$.

This gives a trajectory $S_0, A_0, R_1, S_1, A_1, R_2, S_2, \dots$. The agent's goal is not to maximize the next reward: it is to maximize **the total of future rewards**. Ordering a lot today is expensive right away and only pays off over the following days; a good policy accepts this tradeoff.

> 💡 **Intuition.** A chess player does not only look at the pawn that can be taken now: they sometimes sacrifice a piece for a winning position ten moves later. Reinforcement learning formalizes exactly this idea: **a small immediate reward can be better than an immediate gain that leads to a dead end**.

### 9.1.2 Reward, return, and discounting

To compare sequences of decisions, we sum up the future in a single number, the **return** from time $t$ on:

$$G_t \;=\; R_{t+1} + \gamma\,R_{t+2} + \gamma^2 R_{t+3} + \cdots \;=\; \sum_{k=0}^{\infty} \gamma^{k}\,R_{t+k+1}, \qquad 0\le\gamma<1.$$

The **discount factor** $\gamma$ weights the future: a dollar received one step later is worth only $\gamma$ dollars, and $k$ steps later only $\gamma^k$ dollars. It plays two roles:

- an **economic** role: a dollar now is worth more than a dollar in a year (we met this idea, as a discount rate, in the project of Volume II);
- a **mathematical** role: it guarantees that the infinite sum is finite, as long as the rewards stay bounded.

If the reward always equals $r$, the series is geometric, and

$$G_t = r\,(1+\gamma+\gamma^2+\cdots) = \frac{r}{1-\gamma}.$$

This formula gives the **effective horizon**: with $\gamma=0.9$ we "see" about $1/(1-\gamma)=10$ steps ahead; with $\gamma=0.95$, about 20. At the end of this horizon, the weight of a reward has been divided by almost three (the exact values, computed below, are $0.9^{10}\approx0.35$ and $0.95^{20}\approx0.36$).

> ⚠️ **Choosing $\gamma$ is not neutral.** A $\gamma$ close to 0 produces a **myopic** agent (it only looks at the current day and will never order for tomorrow); a $\gamma$ close to 1 produces a **patient** agent, but one that learns more slowly and less stably. In practice, $\gamma$ expresses the value the business gives to the future: it is not a technical setting.

### 9.1.3 States, actions, transitions: the Markov decision process

To compute anything, we need a precise framework. A **Markov decision process** (MDP) consists of:

- a set of **states** $\mathcal S$ and a set of **actions** $\mathcal A$;
- **transition probabilities** $P(s'\mid s,a)$: the probability of landing in $s'$ when we take action $a$ in state $s$;
- a **reward** $r(s,a)$ (or its expected value);
- a discount factor $\gamma$.

The word "Markov" carries the essential assumption: **the future depends on the past only through the present state**. This is the property of the Markov chains of Volume I (section 2.6.2), to which we have simply added decisions: a different Markov chain for each action. This assumption is a modeling choice: if the state "stock = 2" does not contain the information "a public holiday is coming", the property is violated, and the state must be enriched.

Our first MDP is deliberately tiny, so that every calculation can be done by hand. It represents the **life cycle of a customer**:

- three **states**: *occasional*, *regular*, *loyal* customer;
- two **actions** in each period: *wait*, or *send an offer*;
- the transitions are **deterministic**: an offer moves a customer from occasional to regular (at the cost of a \$1 discount), then from regular to loyal; waiting leaves the state unchanged; a loyal customer stays loyal;
- the rewards (net margin per period) are \$0 (occasional, waiting), +\$1 (regular, waiting), +\$4 (loyal, waiting); the offer costs \$1 with an occasional customer (reward −\$1), brings in \$0 with a regular one, and loses \$1 of margin with a loyal one (+\$3 instead of +\$4);
- the discount factor is $\gamma=0.9$.

The figure below sums up this MDP; it also shows, on the right, the result of the algorithm we are about to run.

### 9.1.4 Policies and value functions

A **policy** $\pi$ is a decision rule: $\pi(a\mid s)$ is the probability of choosing action $a$ in state $s$ (a **deterministic** policy assigns one action to each state). To judge a policy, we define two functions.

The **value of a state** under policy $\pi$ is the expected return when we start from $s$ and follow $\pi$:
$$V^{\pi}(s) \;=\; \mathbb E_\pi\!\left[\,G_t \mid S_t=s\,\right].$$

The **value of an action** (the $Q$ function) is the expected return when we start from $s$, take action $a$ **first**, and then follow $\pi$:
$$Q^{\pi}(s,a) \;=\; \mathbb E_\pi\!\left[\,G_t \mid S_t=s,\,A_t=a\,\right].$$

$V^\pi(s)$ answers the question "how much is situation $s$ worth if I carry on like this?"; $Q^\pi(s,a)$ answers "how much would it be worth if I did $a$ first?". The objective is to find the **best** policy: the one whose value is highest in every state.

### 9.1.5 The Bellman equations: a proof

The return obeys an obvious **recursive** relation: today's return is the next reward, plus tomorrow's return, discounted,
$$G_t = R_{t+1} + \gamma\,(R_{t+2}+\gamma R_{t+3}+\cdots) = R_{t+1} + \gamma\,G_{t+1}.$$

> 📐 **Bellman expectation equation.** For every policy $\pi$ and every state $s$,
> $$V^\pi(s)=\sum_{a}\pi(a\mid s)\Big[r(s,a)+\gamma\sum_{s'}P(s'\mid s,a)\,V^\pi(s')\Big].$$
>
> *Proof.* We start from the definition and apply the recursive relation:
> $$V^\pi(s)=\mathbb E_\pi[G_t\mid S_t=s]=\mathbb E_\pi[R_{t+1}+\gamma G_{t+1}\mid S_t=s]=\mathbb E_\pi[R_{t+1}\mid S_t=s]+\gamma\,\mathbb E_\pi[G_{t+1}\mid S_t=s].$$
> The first term equals $\sum_a\pi(a\mid s)\,r(s,a)$. For the second, we condition on the next state (law of total expectation):
> $$\mathbb E_\pi[G_{t+1}\mid S_t=s]=\sum_a\pi(a\mid s)\sum_{s'}P(s'\mid s,a)\;\mathbb E_\pi[G_{t+1}\mid S_{t+1}=s'].$$
> Now, by the **Markov property**, the expected value of $G_{t+1}$ given $S_{t+1}=s'$ does not depend on what happened before: it is exactly $V^\pi(s')$. Collecting the terms gives the equation. $\blacksquare$

In words: *the value of a state is the average immediate reward, plus the discounted value of the state where we land.* If we know tomorrow's value, we know today's. For a fixed policy, this is a **linear system** (one equation per state): we can solve it directly or by iteration.

### 9.1.6 The optimality equation

Among all policies, there exists (for a finite MDP with $\gamma<1$) an **optimal** policy $\pi^*$ whose value $V^*(s)=\max_\pi V^\pi(s)$ is at least as good as that of any other, **in all states at once**. Its value obeys the "max" version of the Bellman equation:

$$V^*(s)=\max_{a}\Big[r(s,a)+\gamma\sum_{s'}P(s'\mid s,a)\,V^*(s')\Big],$$

$$Q^*(s,a)=r(s,a)+\gamma\sum_{s'}P(s'\mid s,a)\,\max_{a'}Q^*(s',a').$$

The argument is Bellman's **principle of optimality**: from any given state, an optimal policy must choose the action that maximizes "immediate reward + optimal value of what follows"; it cannot do better by spoiling what follows. And once we know $Q^*$, the optimal policy is immediate: **in each state, choose the action with the highest $Q^*$**,
$$\pi^*(s)=\arg\max_a Q^*(s,a).$$

This is what makes the $Q$ function so convenient: we read the decision straight from it, without needing to know the transition probabilities.

### 9.1.7 Value iteration: an example worked by hand

The optimality equation is a **fixed point** equation: $V^*$ is the function that no longer changes when we apply the right-hand side to it. The simplest idea for finding it is to start from any value (for example $V_0=0$) and apply the equation **again and again**,
$$V_{k+1}(s)=\max_a\Big[r(s,a)+\gamma\sum_{s'}P(s'\mid s,a)\,V_k(s')\Big].$$
This is **value iteration**. Let us do it by hand on the customer life cycle. In this deterministic MDP, the sum over $s'$ reduces to a single term, so $V_{k+1}(s)=\max_a[r(s,a)+0.9\,V_k(\text{next state})]$.

**Iteration 1** (from $V_0=(0,0,0)$ for occasional, regular, loyal).
- Loyal: waiting gives $4+0.9\times0=4$; the offer gives $3$. The max is **4**.
- Regular: waiting $1+0=1$; offer $0+0=0$. The max is **1**.
- Occasional: waiting $0$; offer $-1$. The max is **0**.

**Iteration 2** (from $V_1=(0,1,4)$).
- Loyal: waiting $4+0.9\times4=7.6$. Regular: waiting $1+0.9\times1=1.9$; **offer** $0+0.9\times4=3.6$: the max is **3.6**. Occasional: waiting $0+0.9\times0=0$; offer $-1+0.9\times1=-0.1$: the max is **0**.

**Iteration 3** (from $V_2=(0,\,3.6,\,7.6)$).
- Loyal: $4+0.9\times7.6=10.84$. Regular: offer $0+0.9\times7.6=6.84$ (against $1+0.9\times3.6=4.24$ when waiting). Occasional: **offer** $-1+0.9\times3.6=2.24$, which finally beats waiting ($0$).

Here are the first iterations, with the policy that is **greedy with respect to $V_k$**: the one that, in each state, picks the action with the best result according to $V_k$ (it is precisely the one used to compute $V_{k+1}$):

| iteration $k$ | $V_k$(occasional) | $V_k$(regular) | $V_k$(loyal) | greedy policy (occasional, regular, loyal) |
|---:|---:|---:|---:|---|
| 0 | 0 | 0 | 0 | wait, wait, wait |
| 1 | 0 | 1 | 4 | wait, offer, wait |
| 2 | 0 | 3.6 | 7.6 | offer, offer, wait |
| 3 | 2.24 | 6.84 | 10.84 | offer, offer, wait |
| 4 | 5.156 | 9.756 | 13.756 | offer, offer, wait |


Two lessons, confirmed by the figure. **First**, the greedy policy is correct from $V_2$ on: the choice "offer, offer, wait" does not change afterwards, although the values are still very far from their limit. **Second**, the values climb steadily toward a ceiling, which we can compute exactly. A loyal customer who is left alone brings in \$4 per period forever, so $V^*(\text{loyal})=4/(1-0.9)=40$. A regular customer who is sent the offer brings in \$0, then becomes loyal: $V^*(\text{regular})=0+0.9\times40=36$ (better than waiting forever, which would bring $1/(1-0.9)=10$). An occasional customer who is sent the offer: $V^*(\text{occasional})=-1+0.9\times36=31.4$. The optimal value is therefore $(31.4,\;36,\;40)$, which is what the algorithm finds.

![Left: the MDP of the customer life cycle (three states, two actions). Right: value iteration, climbing toward the optimal values 31.4, 36, and 40.](figures/ch09-three-state-mdp.png)

> 💡 **The value of a state is its future.** A "loyal" customer is worth \$40, an "occasional" one \$31.40, even though the latter brings in nothing right now: their value comes from what they can become. The offer, which costs \$1 today, is an **investment** that the algorithm knows how to justify. This is the customer value calculation of the Volume II project, seen as a decision problem.

### 9.1.8 Why the iteration converges: a contraction argument

Value iteration does not converge by luck. Let $T$ be the operator that turns a value function $V$ into the function $TV$ given by the right-hand side of the optimality equation. We measure the distance between two value functions by their largest gap $\|V-W\|_\infty=\max_s|V(s)-W(s)|$.

> 📐 **Theorem.** For all $V,W$: $\;\|TV-TW\|_\infty\le\gamma\,\|V-W\|_\infty$. We say that $T$ is a **contraction** with ratio $\gamma$.
>
> *Proof.* We use the inequality $\big|\max_a x_a-\max_a y_a\big|\le\max_a|x_a-y_a|$ (if the maximum of $x$ is reached at $a_0$, then $\max y\ge y_{a_0}\ge x_{a_0}-\max|x-y|$, and symmetrically). For each state $s$,
> $$|(TV)(s)-(TW)(s)|\le\max_a\Big|\gamma\sum_{s'}P(s'\mid s,a)\big(V(s')-W(s')\big)\Big|\le\gamma\,\|V-W\|_\infty,$$
> because a weighted average of numbers whose absolute value is at most $\|V-W\|_\infty$ cannot exceed that maximum. $\blacksquare$

The **Banach fixed point theorem** follows: $T$ has a unique fixed point, it is $V^*$, and the iteration converges to it **whatever the starting value**, with the guarantee
$$\|V_k-V^*\|_\infty\le\gamma^{\,k}\,\|V_0-V^*\|_\infty.$$
In our example, the error is dominated by the loyal state, whose starting value is 0 for a limit of 40, that is, $40\times0.9^k$: 36 after 1 iteration, 32.4 after 2, 29.16 after 3, about 23.6 after 5, 13.9 after 10, and 4.9 after 20. Convergence is **geometric**, but **slow when $\gamma$ is close to 1**: that is the price of patience.

> 📒 **Practice.** Workbook, chapter 9: application 9.1, exercises 9.1 to 9.4.

### 9.1.9 The inventory problem

Let us move on to a more realistic problem, which we will meet again in 9.3. Every morning, the owner looks at the **stock** of one item, between 0 and 4 units (the shelf holds 4 at most), and decides **how many to order** (from 0 up to the space left); delivery is immediate. During the day, **demand** is random: 0, 1, 2, or 3 customers want the item, with probabilities 0.2, 0.4, 0.3, and 0.1 (that is, 1.3 customers per day on average). The day's reward is made up of:

- +\$3 per item sold;
- −\$1 per item ordered (its purchase price);
- −\$4 of **fixed delivery fee**, as soon as an order is placed, whatever the quantity;
- −\$0.50 per item unsold at the end of the day (holding cost);
- −\$1 per customer who finds the shelf empty (a disappointed customer costs some loyalty).

The state is the morning stock (5 values), the action is the quantity ordered, and we take $\gamma=0.95$. The transitions are random (because of demand), but **known** here, so we can solve the problem exactly by value iteration. For comparison, we also evaluate three simple rules by simulating them over 100,000 days (seed 1).


The optimal values are \$2.05, \$4.14, \$6.73, \$8.62, and \$10.05 for a stock of 0, 1, 2, 3, or 4 at the start of the day; 372 iterations are enough for two successive iterations to differ by less than a billionth of a dollar. The optimal policy is:

> **Wait until the shelf is empty, then fill it completely** (order 4 if the stock is 0, nothing otherwise).

This rule may come as a surprise: it accepts stockouts. The explanation is the **fixed delivery fee**: by ordering rarely but in large quantities, we spread it over many items. Let us see what the four policies earn on average per day:

| Policy | Mean gain per day |
|---|---:|
| Never order | −\$1.30 |
| Refill the shelf every day | −\$1.95 |
| If the stock is 0 or 1, go back up to 3 | −\$0.33 |
| **Optimal policy** (wait for the stockout, refill to 4) | **+\$0.27** |

The first figure can be checked by hand: if we never order, we sell nothing and pay the shortage penalty for every customer, that is, $1.3\times1=1.3$ dollars lost per day. The second shows that "refill every day" is ruinous: we pay the fixed fee almost every day (four days out of five, whenever at least one item was sold the day before). The common-sense rule on the third line ("as soon as it gets low, go back up to 3") still loses money: the exact calculation finds something better.

![Left: optimal value according to the starting stock. Right: mean gain per day of four policies (100,000 simulated days).](figures/ch09-inventory-values-rules.png)

> ⚠️ **Discounted value and mean gain are not the same thing.** The bars on the left are **discounted** values (with $\gamma=0.95$); those on the right are mean gains **per day**, without discounting. Nothing guarantees that the two measures rank two policies in the same order: too small a $\gamma$ could even make us prefer a myopic policy. When you evaluate a policy, always say **which** measure you use.

### 9.1.10 A warehouse corridor: value as distance to the goal

One last example, on a grid, makes the notion of value very visual. An order picker crosses a corridor of $4\times10$ cells, from the starting point **S** (bottom left corner) to the shipping dock **G** (bottom right corner). The bottom row, between the two, is a **cart loading area**: stepping into it costs \$100 (an accident narrowly avoided) and sends the picker back to the start. Each step costs \$1, there is no discounting, and the moves are deterministic (up, right, down, left).

Value iteration gives the optimal value of each cell: it is simply **minus the number of steps** of the best path to G. From the start, 11 steps are needed (one cell up, 9 cells along, one cell down), so $V^*(\text{S})=-11$. The figure shows the values as colors and the optimal policy as arrows: **skirting the danger zone**, as closely as possible, is optimal because the moves involve no chance.


![The warehouse corridor: optimal value of each cell (the darker the cell, the farther it is from dock G) and optimal policy (arrows). The black area is the dangerous loading area.](figures/ch09-corridor-values.png)

In 9.3, we will use this corridor again for a precise reason: when the agent has to **learn** its route, making mistakes along the way, walking along the edge of the cliff is no longer so innocent.

> ✅ **Key takeaways**
> - An **MDP** is made of states, actions, transitions, and rewards, with the Markov property; the objective is to maximize the **discounted return** $G_t=\sum_k\gamma^kR_{t+k+1}$.
> - The **value** $V^\pi(s)$ and the action value $Q^\pi(s,a)$ sum up the future; the **Bellman equations** link them to the value of the next state.
> - The **optimal policy** chooses $\arg\max_aQ^*(s,a)$; **value iteration** converges to $V^*$ at rate $\gamma^k$ because the Bellman operator is a contraction.
> - When the MDP is **known** and small, we solve it exactly. The rest of the chapter answers the next question: *what do we do when we do not know the transition probabilities?*

> 📒 **Practice.** Workbook, chapter 9: application 9.1 (solve the inventory problem and measure the effect of the fixed fee), exercises 9.1 to 9.4.


## 9.2 Multi-armed bandits

This section isolates the most famous difficulty of reinforcement learning: the **dilemma between exploring and exploiting**. To see it in its pure form, we remove everything else: no state, no future that depends on the action, just a repeated decision and an immediate result. This is called a **multi-armed bandit** problem, after the slot machines nicknamed "one-armed bandits".

Our testing ground: the shop's home page can show **four banners** (A, B, C, D). Each visitor sees one banner and converts (buys) or not. The true conversion rates, **which the algorithm does not know**, are:

| Banner | A | B | C | D |
|---|---:|---:|---:|---:|
| Conversion rate | 4.0% | 5.2% | 5.8% | 7.0% |

The best banner is D. Over 10,000 visitors, knowing this in advance would bring in $0.07\times10{,}000=700$ conversions on average. But the owner does not know it: she has to find out **by showing** the banners, and every display of a bad banner is probably a lost conversion.


### 9.2.1 The exploration-exploitation dilemma

With every visitor, two temptations compete:

- **exploit**: show the banner that has worked best so far, to earn now;
- **explore**: show another banner, to find out whether it might be better, at the risk of losing now.

Neither attitude works in its pure form. An agent that never exploits wastes its visitors on trials. An agent that never explores can lock itself onto a bad banner: if, by bad luck, D converts poorly on its first ten displays, a pure exploiter will never give it another chance. The whole theory of bandits is about **dosing** exploration, and making it fade as we learn more.

### 9.2.2 Measuring the cost of ignorance: regret

To compare strategies, we define the **regret**: what we lose, on average, compared with someone who knows the best banner. If $\mu^*$ is the rate of the best banner and $\mu_{a_t}$ that of the banner shown to the $t$-th visitor, the **cumulative regret** after $T$ visitors is

$$R_T \;=\; \sum_{t=1}^{T}\big(\mu^*-\mu_{a_t}\big) \;=\; T\mu^*-\sum_{t=1}^T\mu_{a_t}.$$

It is a number of **lost conversions** (in expected value). A strategy that learns nothing (random display) has a regret that grows **linearly**: each visitor costs on average $0.07-0.055=0.015$ conversions, that is, 150 conversions lost over 10,000 visitors. A good strategy has a regret that grows **more and more slowly**, because it ends up showing the right banner almost all the time. It can even be proved that no strategy can do better, in general, than a regret that grows like $\ln T$ (a result of Lai and Robbins, 1985).

Regret can only be measured in a simulation (it requires knowing $\mu^*$). We therefore compute it over **200 repetitions** of 10,000 visitors (seed 900), for each strategy.

### 9.2.3 The A/B test, seen as a strategy

The classic method is the **A/B test** (Volume I, section 3.4.5): split the visitors **equally** between the banners during a test period, then adopt the winner. How many visitors do we need? To tell D (7.0%) from C (5.8%) with a 5% risk and 80% power, the formula of Volume I gives about **6,530 visitors per banner**, so **26,121 visitors in total** for the four. That is more than twice our budget of 10,000 visitors: a rigorous test with four banners **is not possible** in this setting, and we would have paid dearly for exploration, since three visitors out of four would have seen an inferior banner.

We can still turn the A/B test into a strategy, with a smaller exploration budget: **test 2,000 visitors** (500 per banner), then **commit** to the banner that converted best (this is called *explore-then-commit*). The mean regret is then about 64 conversions, but the outcome is very uneven: the test itself costs 30 conversions, and in 31.5% of the repetitions **the wrong banner is chosen**, which brings the regret to at least 126. The test is too short to tell apart banners that are this close.

> ⚠️ **The A/B test is not "bad", it answers another question.** It is designed to **conclude** ("D is better than C, with this level of confidence"), not to **earn while learning**. If the goal is a final decision backed by evidence, it is the right tool; if the goal is to maximize sales while we search, bandits are more efficient. The two objectives are not fully compatible, as we will see in 9.2.9.

### 9.2.4 The ε-greedy strategy

The simplest rule for mixing exploration and exploitation: with probability $\varepsilon$ (here $0.1$), show a banner **at random**; otherwise, show the one with the best observed rate. The idea is appealing, but it has two flaws. First, the exploration is **constant**: even when D is obviously the best, 10% of visitors see a banner drawn at random, which costs, per visitor, $0.1\times0.015=0.0015$ conversions, that is, 15 conversions lost per 10,000 visitors, **forever**. Second, it is **blind**: it explores the banners that look bad just as much as the promising ones.

The result: a mean regret of about 65 conversions, with a large spread (standard deviation 51), and in 28% of the repetitions the banner shown most often **is not** D: the greedy rule locked itself onto a bad banner after an unlucky start.

### 9.2.5 UCB: optimism in the face of uncertainty

The idea of **UCB** (*upper confidence bound*) is to choose **the banner that could be the best**, giving it the benefit of the doubt in proportion to our uncertainty. For each visitor $t$, we compute an **index** for each banner:

$$\text{index}_a \;=\; \underbrace{\hat\mu_a}_{\text{observed rate}} \;+\; \underbrace{\sqrt{\frac{2\ln t}{n_a}}}_{\text{uncertainty bonus}},$$

where $n_a$ is the number of times $a$ has been shown. We show the banner with the highest index. A banner that has rarely been shown has a large bonus and will therefore be tried; as we get to know it better, the bonus shrinks and only the observed rate counts. Exploration **regulates itself**, banner by banner.

> 📐 **Where does the bonus come from?** From **Hoeffding's** inequality: for a rate observed over $n$ trials, $P(\mu\ge\hat\mu+\varepsilon)\le e^{-2n\varepsilon^2}$ (valid for outcomes between 0 and 1). The bonus is the value of $\varepsilon$ for which this error probability equals $t^{-4}$, that is, $e^{-2n\varepsilon^2}=t^{-4}$, which gives $\varepsilon=\sqrt{2\ln t/n}$. The index is therefore a **plausible upper bound** on the true rate: the probability that it falls below that rate is tiny. Auer, Cesa-Bianchi, and Fischer (2002) proved that this strategy, called UCB1, has a regret that grows like $\ln T$, with the bound
> $$\sum_{a\neq a^*}\Big(\frac{8\ln T}{\Delta_a}+\Big(1+\frac{\pi^2}{3}\Big)\Delta_a\Big),$$
> where $\Delta_a=\mu^*-\mu_a$ is the gap to the best banner.

**Worked by hand.** At visitor number $t=1{,}000$, banner A has been shown 400 times for 20 conversions (5.0%), and banner B 100 times for 6 conversions (6.0%). The bonuses are
$$\sqrt{\tfrac{2\ln1000}{400}}\approx0.186\quad(\text{A}),\qquad\sqrt{\tfrac{2\ln1000}{100}}\approx0.372\quad(\text{B}),$$
so the indices are $0.050+0.186=0.236$ for A and $0.060+0.372=0.432$ for B. We show **B**: little known, it gets a large benefit of the doubt.

But notice the **order of magnitude**: the bonus (0.19 to 0.37) is **several times larger** than the rates themselves (5 to 6%). The formula allows for outcomes spread over the whole interval $[0,1]$, whereas our conversions are rare. The result is **too much exploration**: UCB1 shows D only 35% of the time, and its mean regret (**123 conversions**) is the **worst** of all the strategies, although it is very consistent (standard deviation 5). The theoretical bound of 12,690 is true, but very pessimistic.

The classic remedy is to **reduce the bonus**: replace the 2 with a constant $c$ to be tuned. The mean regret is 123.4 for $c=2$, 99.2 for $c=0.5$, **56.6 for $c=0.1$**, and 38.8 for $c=0.05$. In the table that follows, we keep $c=0.1$. Be careful, though: choosing $c$ by looking at the regret on *the same simulation* is a form of cheating (we already know that D wins). In practice, $c$ is a **hyperparameter**, to be tuned with the rigor of chapter 1 (section 1.5).

### 9.2.6 Thompson sampling

The other great idea is Bayesian, and it is more elegant. For each banner, we maintain a **belief** about its conversion rate, in the form of a probability distribution. With a uniform prior and "conversion / no conversion" outcomes, this belief is a **Beta distribution** (Volume II, section 6.1.3): after $s$ conversions in $n$ displays, the rate follows a $\mathrm{Beta}(1+s,\,1+n-s)$ distribution. **Thompson sampling** (1933) then proceeds as follows, for each visitor:

1. for each banner, **draw a rate at random** from its Beta distribution;
2. show the banner whose drawn rate is the highest;
3. observe the result and update the distribution of that banner.

```python
# One round of Thompson (successes and trials: arrays of size 4; true_rates: unknown to the algorithm)
theta = rng.beta(1 + successes, 1 + trials - successes)   # one rate drawn from each Beta distribution
a = int(np.argmax(theta))                                 # show the banner with the highest drawn rate
x = rng.random() < true_rates[a]                          # does the visitor convert?
trials[a] += 1                                            # update: one more conversion, or not
successes[a] += x
```

The trick is that **the probability of showing a banner equals the probability that it is the best**, according to our beliefs (this is called *probability matching*). **Worked by hand**: at $t=1{,}000$, A (20 conversions out of 400) follows a $\mathrm{Beta}(21,\,381)$ distribution and B (6 out of 100) a $\mathrm{Beta}(7,\,95)$ distribution. Drawing many pairs of rates, we find that B's rate exceeds A's in **71% of cases**: if the choice were between these two banners only, B would be shown 71% of the time, and A 29%. Unlike UCB, the decision is **random**, and exploration naturally concentrates on the banners that are still plausible.

The figure shows how the beliefs evolve in one repetition (seed 4). After 100 visitors, everything is blurry; after 1,000, D emerges; after 10,000, the belief about D is narrow (8,816 displays) while those about the other three are wide: we **stopped looking at them**, and that is perfectly reasonable, since we understood that they were not as good.

![Beliefs of the Thompson algorithm about the rate of each banner, after 100, 1,000, and 10,000 visitors (a single repetition). The vertical dotted lines mark the true rates, unknown to the algorithm.](figures/ch09-thompson-beliefs.png)

### 9.2.7 Comparing the strategies

Here are the five strategies on the same 200 repetitions (seed 900):

| Strategy | Mean regret | Standard deviation | 90th percentile | Share of displays on D | Repetitions where the banner shown most is not D |
|---|---:|---:|---:|---:|---:|
| A/B test (2,000 visitors, then the best) | 63.8 | 51.2 | 126.0 | 59.8% | 31.5% |
| ε-greedy ($\varepsilon=0.1$) | 64.6 | 50.9 | 138.6 | 61.8% | 28.0% |
| UCB1 (classic bonus) | 123.4 | 5.3 | 130.3 | 34.7% | 1.0% |
| UCB with reduced bonus ($c=0.1$) | 56.6 | 14.6 | 74.9 | 66.6% | 1.0% |
| **Thompson** | **46.2** | 23.2 | **74.1** | 71.5% | 7.0% |

![Mean cumulative regret (lost conversions) of five display strategies over 10,000 visitors, averaged over 200 repetitions.](figures/ch09-bandit-regret.png)

What to read in this table:

- **Thompson** has the best mean regret (46.2), ahead of reduced UCB (56.6) and of the A/B test (63.8). On the total number of conversions, the gap remains modest: 636 for the A/B test against 654 for Thompson, out of the 700 that perfect knowledge would have brought.
- The difference is sharper in the **tail of the distribution**: the A/B test has a 31.5% chance of picking the wrong banner and a 90th percentile of regret of 126, against 7% and 74 for Thompson. The first is a **gamble**; the second is **robust**.
- **UCB1** is very consistent (standard deviation 5) but expensive: its exploration is too cautious for rates this small. With a reduced bonus, it becomes competitive.
- **ε-greedy** is dominated by Thompson and reduced UCB: higher mean regret, larger spread, and 28% of repetitions locked onto a bad banner. It combines constant exploration *and* the risk of getting stuck, and does no better than the A/B test.

> 🧪 **Do not generalize this ranking.** It depends on the gap between the banners, on their number, on the number of visitors, and on the value of $c$. In this particular experiment (few visitors, low rates), Thompson loses about 18 fewer conversions than the A/B test; with 100,000 visitors, the advantage of adaptive methods would be much clearer, because a bad commitment is paid for with every visitor that follows. The message is not "Thompson wins", but **"an adaptive strategy reduces the cost and the variance of exploration"**.

### 9.2.8 When the best choice depends on the context

So far, the same banner was the best for all visitors. In reality, the best choice often depends on **who the visitor is**. A **contextual bandit** observes a **context** before choosing (the arrival channel, the device, the city) and learns one policy per context. Imagine that three arrival channels (Shop, Website, Social; 30, 40, and 30% of visitors) prefer different banners:

| Arrival channel | A | B | C | D | Best |
|---|---:|---:|---:|---:|:---:|
| Shop | 6.0% | 4.0% | 3.0% | 4.5% | A |
| Website | 4.0% | 4.5% | 7.0% | 5.0% | C |
| Social | 3.5% | 4.0% | 4.5% | 7.5% | D |

If we ignore the channel, the best **single** banner is D, with a mean rate of 5.6%; by choosing the right banner **for each channel**, we would reach 6.85%. Simulating Thompson (seed 77, 200 repetitions of 10,000 visitors), the algorithm that is **blind to the context** accumulates a mean regret of 164.5 conversions (compared with the ideal policy per channel), while the algorithm that maintains **one belief per channel** accumulates only 80.1. Knowing whom we are talking to halves the regret.

The full version of contextual bandits replaces the table "one channel = one row" with a **model** (logistic regression, a tree) that predicts the conversion probability from many variables; the best-known methods (LinUCB, Thompson with regression) derive from it. They are not run here.

### 9.2.9 Precautions

Bandits are powerful, and dangerous when we forget their assumptions.

- **Rates change.** A conversion rate varies with the season, promotions, the weather (Volume II, chapter 4). A bandit that has "finished exploring" no longer adapts; we must forget the past (sliding window, forgetting factor) or keep some residual exploration.
- **Results arrive late.** If we only find out after 10 days that an order has been returned, the bandit learns from incomplete signals.
- **We optimize what we measure.** If the reward is the click, the "clickbait" banner will win, even if it disappoints the customer afterwards.
- **Adaptive allocation biases the estimates.** A banner that is rarely shown is often one that **got off to a bad start**: its observed rate is therefore, on average, **underestimated**. In our 200 repetitions of Thompson, the mean estimated rates of banners A, B, C, and D are 3.43%, 4.64%, 5.31%, and 6.92%, against true rates of 4.0, 5.2, 5.8, and 7.0%. The three abandoned banners are all **underestimated**.
- **Randomization becomes an algorithmic choice.** A randomized A/B test gives a clean **causal** comparison (Volume II, chapter 7, section 7.1). The probabilities of a bandit change over time, which complicates inference: we can restore it by recording the display probabilities and weighting by them (Volume II, section 7.2), but it is no longer a simple calculation of means.

| | **A/B test** | **Bandit** |
|---|---|---|
| Objective | **conclude** with confidence | **earn** while learning |
| Allocation | fixed, equal | adaptive |
| Cost of exploration | high and known in advance | low, but variable |
| Quality of inference | excellent | degraded (estimation bias) |
| Use it when | the decision is final and must be justified | the context changes fast and every display counts |

> ✅ **Key takeaways**
> - A **bandit** is the simplest decision problem: no state, an immediate result, and an **explore / exploit** dilemma.
> - **Regret** measures the conversions lost compared with perfect knowledge; a good strategy has a regret that grows slowly (like $\ln T$).
> - **ε-greedy** explores at a constant rate; **UCB** explores where uncertainty is large (watch the constants); **Thompson** draws at random according to its Bayesian beliefs. The last two explore in a **directed** way.
> - **Context** reduces regret when the best choice depends on the visitor; an **A/B test** is still preferable when you need to **conclude**.

> 📒 **Practice.** Workbook, chapter 9: applications 9.2 and 9.3, exercises 9.5 to 9.8.


## 9.3 Q-learning: learning without knowing the rules

In 9.1, we **solved** the inventory problem because we knew the demand probabilities. In a real shop, nobody knows them: we only observe what happens when we act. This section shows how to learn a good policy **from experience alone**, that is, from sequences $(s,a,r,s')$: "I was in state $s$, I did $a$, I earned $r$, and I ended up in $s'$".

### 9.3.1 Learning without a model

There are two families of methods:

- **model-based** methods first estimate the transitions and the rewards from experience, then solve the estimated MDP (as in 9.1). They need many observations to estimate the whole model well;
- **model-free** methods learn the value of the actions directly, without ever writing down the model. This is the case of Q-learning.

A first model-free idea would be to play whole episodes, compute the return of each one, then **average** the returns observed from each state (the Monte Carlo method). It is correct, but slow: we have to wait for the end of the episode, and the variance of the returns is large. **Temporal difference** learning does better, by relying on the Bellman equation.

### 9.3.2 Temporal difference

The Bellman equation (9.1.5) says that $V^\pi(s)=\mathbb E\big[R_{t+1}+\gamma V^\pi(S_{t+1})\mid S_t=s\big]$. At each observed transition, the quantity $R_{t+1}+\gamma V^\pi(S_{t+1})$ is therefore **a random draw whose expected value is the right value**. We do not know $V^\pi$, so we replace it with our current estimate $V$, and we move $V(S_t)$ toward this draw by a small step $\alpha$:

$$V(S_t)\;\leftarrow\;V(S_t)+\alpha\,\underbrace{\big[R_{t+1}+\gamma V(S_{t+1})-V(S_t)\big]}_{\delta_t\ :\ \text{temporal difference error}}.$$

The **temporal difference error** $\delta_t$ is the **surprise**: the difference between what we have just observed (the reward, plus the value of what follows *as we estimate it*) and what we thought (the value of $S_t$). If $\delta_t>0$, the state was better than expected: we raise its value. The method is said to **bootstrap**: it corrects one estimate using another estimate, without waiting for the end of the story.

> 💡 **Why it works.** It is a **moving average**: if we replaced $\alpha$ with $1/n$ and the target with an independent draw, we would get exactly the arithmetic mean of the draws. The target $R+\gamma V(S')$ is not quite an independent draw (it contains our estimate $V$), but the Bellman contraction (9.1.8) guarantees that this feedback loop improves instead of running away.

### 9.3.3 Q-learning

To *choose* an action, we need the value of the **actions**, not only of the states. **Q-learning** (Watkins, 1989) applies temporal difference to the **optimality** equation (9.1.6): after observing $(s,a,r,s')$,

$$Q(s,a)\;\leftarrow\;Q(s,a)+\alpha\Big[\,r+\gamma\max_{a'}Q(s',a')-Q(s,a)\Big].$$

It is the same idea, with a max: the target is "the observed reward, plus the value of the **best** action available in the next state". Since the target is a draw whose expected value is $(TQ)(s,a)$, where $T$ is the Bellman optimality operator, and since $Q^*$ is its fixed point, the rule pushes $Q$ toward $Q^*$.

```python
# One Q-learning update after observing (s, a, r, s2)
target = r + gamma * Q[s2].max()          # what we now think this action is worth, given what follows
Q[s, a] += alpha * (target - Q[s, a])     # move the estimate toward the target, by a step alpha
```

**Worked by hand.** In the inventory problem, suppose we are in $s=0$ (empty shelf), we order 4 items, and the day's demand is 2 customers. The reward is $2\times3$ (sales) $-4\times1$ (purchases) $-4$ (fixed fee) $-0.5\times2$ (two unsold items) $-0=-3$ dollars, and the next stock is $4-2=2$. Assume the current estimate is $Q(0,4)=3.0$ and the best known value in $s'=2$ is $\max_{a'}Q(2,a')=6.0$ (values chosen for illustration). With $\gamma=0.95$ and $\alpha=0.1$:

$$\text{target}=-3+0.95\times6.0=2.7,\qquad\delta=2.7-3.0=-0.3,$$

$$Q(0,4)\leftarrow3.0+0.1\times(-0.3)=2.97.$$

The surprise is slightly negative (the day went a little worse than expected), and the estimate drops by a tenth of that gap.

> 💡 **Q-learning is "off-policy".** It learns the value of the **greedy** policy (because of the max), while the actions *played* during learning are chosen by another policy, one that explores. This separation is precious: we can learn the optimal policy while behaving differently, or even from data collected by someone else.

### 9.3.4 SARSA, or learning while allowing for your own mistakes

A variant replaces the max with **the action actually chosen** next, $a'$:

$$Q(s,a)\leftarrow Q(s,a)+\alpha\big[r+\gamma\,Q(s',a')-Q(s,a)\big].$$

The name comes from the sequence $(S,A,R,S',A')$ it uses. SARSA is **on-policy**: it evaluates the policy it really follows, **exploration included**. The difference looks tiny, but it has visible consequences in the warehouse corridor of 9.1.10. This time, **the agent does not know the map**: it learns it by trial and error, with $\alpha=0.5$ and exploration $\varepsilon=0.1$ (10% of the steps are drawn at random), over 500 episodes. We repeat the experiment for 10 seeds.


Two observations:

- **During learning**, SARSA obtains a mean return of $-26.6$ per episode (over the last 100), against $-39.5$ for Q-learning: Q-learning falls into the danger zone more often.
- **The paths learned**, if we then follow the greedy policy, are different: Q-learning finds the **shortest** path, which runs along the danger zone (11 steps, one row above it); SARSA finds a **longer but safer** path, which goes through the top row (15 steps).

![Left: return per episode during learning (mean of 10 seeds, smoothed over 10 episodes). Right: greedy paths learned by SARSA and by Q-learning; the black area is dangerous.](figures/ch09-sarsa-q-corridor.png)

The explanation lies in what each one **estimates**. Q-learning assumes that, from the next cell on, it will play as well as possible: the edge of the cliff therefore looks harmless. But **during learning**, it plays with $\varepsilon=0.1$: on the edge, one step in ten is drawn at random and may throw it over. SARSA learns the value of the policy **actually followed**, slips included; it concludes that the edge is risky, and moves away from it. When $\varepsilon$ tends to zero, the two methods converge to the same optimal path.

> ⚠️ **On-policy or off-policy: a question of safety.** If exploration mistakes are **costly or irreversible** (a robot near a staircase, a promotion that upsets a customer for good), SARSA's caution is desirable: the agent learns while allowing for the fact that it will make mistakes. If we learn in a **simulator** where mistakes cost nothing, Q-learning, which aims directly at the optimal policy, is preferable.

### 9.3.5 Exploring while learning

We already met the dilemma in 9.2; it comes back here, state by state. In our experiments, exploration is **ε-greedy with decay**: with probability $\varepsilon_t$, the agent picks a legal action at random; otherwise it picks the action with the largest $Q$. For the inventory, $\varepsilon$ decreases linearly from 1 to 0.05 during the first half of learning, then stays at 0.05. At the beginning, the agent therefore explores almost all the time; at the end, it exploits almost all the time.

Other techniques exist: **optimistic initialization** (we start from very high $Q$ values, so that every action tried "disappoints" and the others look more attractive); **exploration bonuses** inspired by UCB (9.2.5), which favor rarely visited pairs $(s,a)$; and exploration by adding **noise** to the parameters, in deep methods (9.4).

### 9.3.6 When Q-learning converges

Q-learning does not always converge. A theorem by **Watkins and Dayan (1992)** gives sufficient conditions: if every pair $(s,a)$ is visited **infinitely often**, and if the learning rate $\alpha_n$ used at the $n$-th update of that pair satisfies the **Robbins-Monro** conditions,
$$\sum_{n}\alpha_n=\infty\qquad\text{and}\qquad\sum_n\alpha_n^2<\infty,$$
then $Q$ converges to $Q^*$ with probability 1. The first condition guarantees that we can **go as far** as necessary; the second, that the **noise eventually dies out**. A step $\alpha_n=1/n$ satisfies them (the harmonic series diverges, the series of squares converges); a **constant** step does not satisfy the second: the table keeps moving at the whim of chance and never settles.

Let us measure this on the inventory problem (seed 5, 300,000 days), comparing a constant step $\alpha=0.1$ with a decreasing step $\alpha=1/(1+N/50)$, where $N$ is the number of times the pair has been visited. The maximum error between the learned table and the true function $Q^*$ (computed in 9.1), after 10,000, 50,000, 150,000, and 300,000 days, is:

| Learning rate | 10,000 | 50,000 | 150,000 | 300,000 |
|---|---:|---:|---:|---:|
| Constant ($\alpha=0.1$) | \$0.55 | \$0.71 | \$1.22 | \$0.79 |
| Decreasing | \$1.02 | \$0.24 | \$0.16 | \$0.25 |

The constant step **no longer improves anything**: the error oscillates around \$1. The decreasing step, slow at first, then **drops** by a factor of about 4. Over 10 seeds, the decreasing step finds the optimal policy **10 times out of 10** with an average maximum error of \$0.20, against **8 times out of 10** and \$1.22 for the constant step.

![Maximum error between the learned Q table and the true function Q* as learning proceeds, for a constant step and a decreasing step (logarithmic scale).](figures/ch09-q-learning-inventory.png)

> ⚠️ **In practice, a constant step is often used.** It adapts if the world changes (a decreasing step "falls asleep"). It is the right choice when the data evolve, at the price of a table that stays noisy: as always, the setting depends on the situation.

### 9.3.7 On the inventory problem

Without knowing the demand probabilities, Q-learning finds the optimal policy here: **wait for the stockout, then refill** (order 4 if the stock is 0, nothing otherwise). Its simulated mean gain is \$0.27 per day, identical to that of the exact solution, whereas the common-sense rule of 9.1.9 ("go back up to 3 if the stock is 0 or 1") loses \$0.33 per day. Learning has therefore discovered, **from experience alone**, that stockouts had to be accepted in order to spread the delivery fee, which no intuitive rule would have suggested.

### 9.3.8 The limits of the table

This success is misleading, for three reasons.

- **Experience is expensive.** Our 300,000 simulated days represent about **822 years** in the life of the shop. Learning only works in a **simulator** (or with huge volumes of historical data): we cannot let a real shop make 300,000 trials.
- **The table is tiny**: 15 pairs $(s,a)$ here. As soon as the state contains several variables (the stock of ten products, the day of the week, the weather), the number of states explodes: this is the subject of the next section.
- **Q-learning is unstable outside the table.** The convergence guarantees above assume an exact table; they disappear when we approximate $Q$ with a function (9.4).

> ✅ **Key takeaways**
> - **Temporal difference** learning corrects one estimate using another: $\delta=r+\gamma V(s')-V(s)$ measures the surprise.
> - **Q-learning** aims at $Q^*$ with the target $r+\gamma\max_{a'}Q(s',a')$; it is **off-policy**. **SARSA** uses the action actually played; it is **on-policy**, and more cautious when exploration is risky.
> - It converges if all pairs are visited infinitely often and if the step satisfies $\sum\alpha=\infty$, $\sum\alpha^2<\infty$; a constant step leaves residual noise.
> - On a small problem, it recovers the exact solution, but at the price of **a lot of experience**: this is why simulators exist.

> 📒 **Practice.** Workbook, chapter 9: applications 9.4 and 9.5, exercises 9.9 to 9.12.


## 9.4 From Q-learning to deep learning

This section is for **reading**: it explains what changes when we leave the table behind, without running anything (neither PyTorch nor TensorFlow is installed for this book). The methods described here are those behind the great media successes (video games, Go, robots); they are also the ones that call for the most caution, and we take the opportunity to discuss the precautions to take.

### 9.4.1 When the table explodes

Q-learning stores one value per (state, action) pair. For the stock of a single item, that means 15 values. Now imagine that the owner manages **ten items**, each with a stock of 0 to 20 units: the state is the list of the ten stocks, and there are $21^{10}=16{,}679{,}880{,}978{,}201$ states, that is, nearly **17 trillion**. Add the day of the week (7 values): a number of the order of $10^{14}$. No table fits in memory, and above all **no agent can visit every state**: most situations will never occur twice.


We have to **generalize**: estimate the value of a situation never seen before from similar situations already seen. This is exactly what supervised learning does (chapters 1 and 2). So we replace the table with a **parameterized function** $Q_\theta(s,a)$ (a regression, a tree, a neural network), which we fit so that it respects the Bellman equation.

### 9.4.2 Approximating the value function: the principle of DQN

The idea of **DQN** (*deep Q-network*, Mnih et al., 2015) is to train a neural network $Q_\theta$ with the same target as Q-learning. After a transition $(s,a,r,s')$, we try to reduce the error
$$L(\theta)=\Big(r+\gamma\max_{a'}Q_{\theta^-}(s',a')-Q_\theta(s,a)\Big)^2.$$
Two ingredients make the training workable:

- the **replay buffer**: we store past transitions and train on **mini-batches drawn at random** from this buffer. Without it, successive examples are highly correlated (day $t+1$ looks like day $t$), which violates the "independent examples" assumption of supervised learning (chapter 1);
- the **target network** $\theta^-$: a *frozen* copy of the network, rarely updated, used to compute the target. Without it, the target moves at every step, since it depends on the very parameters we are changing.

```python
# Not run: PyTorch is not installed in this book's environment.
q_net, q_target = QNetwork(), QNetwork()                      # two networks with the same architecture
for step in range(n_steps):
    a = epsilon_greedy(q_net, s)                               # explore from time to time
    s2, r, done = env.step(a)                                  # the environment responds
    buffer.add((s, a, r, s2, done))                            # keep the transition in memory
    s_b, a_b, r_b, s2_b, done_b = buffer.sample(64)            # mini-batch drawn at random
    target = r_b + gamma * (1 - done_b) * q_target(s2_b).max(dim=1).values
    loss = ((q_net(s_b).gather(1, a_b) - target.detach()) ** 2).mean()
    optimizer.zero_grad(); loss.backward(); optimizer.step()
    if step % 1000 == 0: q_target.load_state_dict(q_net.state_dict())   # periodic copy
```

### 9.4.3 Optimizing the policy directly

Another family does not go through $Q$: it **parameterizes the policy** $\pi_\theta(a\mid s)$ itself (for example, a network that returns action probabilities) and climbs along the gradient of the expected reward $J(\theta)$. The **policy gradient theorem** gives the expression of this gradient:
$$\nabla_\theta J(\theta)=\mathbb E_{\pi_\theta}\!\Big[\nabla_\theta\ln\pi_\theta(a\mid s)\;Q^{\pi_\theta}(s,a)\Big].$$
The intuition is simple: **raise the probability of the actions that led to a good return, lower that of the others**. The **REINFORCE** algorithm estimates this expected value from observed returns, at the price of a high variance; we reduce it by subtracting a **baseline** from $Q$. When this baseline is itself a learned value function, we get **actor-critic** methods: an "actor" (the policy) and a "critic" (the value) learn together. The most widely used modern algorithms (PPO, SAC) are variants of this idea.

### 9.4.4 Why learning becomes unstable

With a table, the convergence of Q-learning is guaranteed (9.3.6). With an approximate function, it no longer is. Sutton and Barto speak of the **deadly triad**: three ingredients whose **combination** can make learning diverge, although each one on its own is harmless.

1. **function approximation** (the network), which means that updating one state changes the value of neighboring states;
2. **bootstrapping**: the target depends on the estimate itself;
3. **off-policy** learning: we learn from data produced by another policy.

DQN's replay buffer and target network are **patches** meant to contain this risk, not guarantees. In practice, deep reinforcement learning is known to be **sensitive**: small changes in hyperparameters, or in the seed, produce very different results, and comparing algorithms requires many repetitions (the experimental rigor of section 1.4 applies here with particular force).

### 9.4.5 Learning from data already collected

A shop has **years of history**: which offers were sent to which customers, with what results. Can we learn a policy from this log, **without** experimenting on real customers? This is **offline reinforcement learning** (*offline RL*). It is attractive and difficult, for a fundamental reason: the log contains only the decisions that **were made**. For an action never tried in a given state, no data tell us what would have happened, and a naive algorithm will tend to **overestimate** precisely these unknown actions (and so pick ideas that only look good).

There are two kinds of remedies: **stay close to the historical policy** (so-called conservative methods), and **evaluate first, deploy later**: we estimate the value of a new policy from the data of the old one by **inverse probability weighting** (Volume II, section 7.2), provided that we recorded the probabilities with which the actions were chosen. This is the same problem as causal inference from observational data (Volume II, chapter 7): we want to know the effect of an action that was not always taken.

### 9.4.6 The reward, or what we are really asking for

The agent does not maximize what we **want**, but what we **measure**. If the reward is badly specified, the agent will find the loophole. This is a well-documented phenomenon, under various names (*reward hacking*, or Goodhart's law: "when a measure becomes a target, it ceases to be a good measure").

In our small world, it would be enough for the reward of the inventory problem to count only **the number of items sold**, forgetting the costs: the agent would learn to **restock almost every day** so as never to miss a sale, whatever the price, and the shop would lose money (\$1.45 per day instead of earning \$0.27). The workbook checks this by calculation (application 9.6). A few real situations of the same kind:

- a recommender rewarded by the **click** learns to produce clickbait headlines;
- a discount policy rewarded by **revenue** gives the margins away;
- an agent rewarded by **reported satisfaction** learns to survey only satisfied customers.

### 9.4.7 Safety, ethics, and responsibility

An agent that **learns by acting** acts on real people while it learns. Three points to keep in mind:

- **Exploring has a human cost.** Testing a bad offer on a customer has a real cost, sometimes an irreversible one (a lost customer). Exploration must be bounded, supervised, and limited to actions whose worst consequences are acceptable. It is the same caution as SARSA's in 9.3.4.
- **Fairness does not come for free.** An agent that maximizes profit may offer prices or deals that **differ between groups** of customers, without anyone having asked for it. The auditing tools of section 5.4 also apply to learned policies.
- **Manipulation.** A policy optimized for attention or impulse purchases can exploit customers' cognitive biases. The fact that an algorithm manages to do so does not mean we should allow it.

### 9.4.8 When should you use reinforcement learning?

Most problems in a shop **do not need** reinforcement learning. Here is a decision guide:

| Your situation | Suitable tool |
|---|---|
| Predict an outcome from data already collected (churn, spend) | **supervised learning** (chapters 1 to 5) |
| Choose among a few options **without** long-term effects (a banner, the subject line of an email) | **bandit** (9.2) or A/B test |
| The same, with **contexts** (visitor profile) | **contextual bandit** |
| A chain of decisions whose **effects last** (inventory, life cycle, dynamic pricing), with a reliable **simulator** or model | **reinforcement learning** (9.1 to 9.3; deep if the state is rich) |
| The same decisions, **without a simulator**, with only a log | **offline RL**: with extreme caution (9.4.5) |
| A small problem with a known model | exact **dynamic programming** (9.1), often enough |

> ✅ **Key takeaways**
> - When the state space explodes, we replace the table with an **approximate function** (a neural network): this is the idea of **DQN**, which adds a replay buffer and a target network. **Policy gradients** and **actor-critic** methods optimize the policy directly.
> - Approximate function + bootstrapping + off-policy = possible **instability**; deep reinforcement learning is sensitive to hyperparameters and seeds.
> - **Offline learning** learns from a log, but cannot judge actions that were never tried.
> - **The reward is the specification**: a badly specified reward is exploited to the letter; learning by acting carries a **responsibility** toward the people concerned.

> 📒 **Practice.** Workbook, chapter 9: application 9.6 (a badly specified reward).


## Chapter 9 summary

You can now:

- **formulate** a sequential decision problem as a **Markov decision process** (states, actions, transitions, rewards, discount factor), and explain why the Markov property is a modeling choice;
- **prove** the **Bellman equations** (expectation and optimality), compute a few steps of **value iteration** by hand, and justify its convergence with a **contraction** argument;
- read an **optimal policy** from $Q^*$, and compare a learned or computed policy with simple rules using a **simulated mean gain**;
- distinguish the **A/B test**, which serves to **conclude**, from **bandits**, which serve to **earn while learning**, and measure a **regret**; implement **ε-greedy**, **UCB** (and understand why its constants matter), and **Thompson sampling** (linked to the Bayesian inference of Volume II);
- recognize the value of a **context** (contextual bandit) and the **biases** created by adaptive allocation;
- write the update rules of **Q-learning** and **SARSA**, explain the difference between **off-policy** and **on-policy**, and state the **Robbins-Monro** convergence conditions;
- explain why the table is no longer enough, what **DQN** and **policy gradients** change, and why deep reinforcement learning is **fragile**;
- ask the right questions before deploying an agent: **does the reward measure what we want? Who pays the cost of exploration? Is there a simulator?**

Three ideas to take away. **First, acting and learning cannot be separated**: the data depend on the decisions, so evaluation must take place under real decision conditions (the test set kept aside in chapter 1 no longer exists). **Second, exploring has a price**: this is what the regret and the gaps between strategies measure. **Third, the reward is the specification**: the algorithm optimizes what we ask for, to the letter.

> 📒 **Practice.** Workbook, chapter 9: applications 9.1 to 9.6 and exercises 9.1 to 9.12.

This chapter was the last of the supplementary chapters. The **volume project**, in the workbook, brings chapters 1 to 5 together in a complete pipeline on a real dataset, from the baseline model to interpretation.


---

# Key points

> "A model is worth what the way it was evaluated is worth."

This short chapter sets down the essentials of the volume, chapter by chapter, then the ideas that connect them. The **volume project** (a complete pipeline on a real dataset) and a **self-assessment** of forty questions are in the workbook.

> 📒 **Practice.** Workbook, volume project and self-assessment: eleven steps, from framing to the report, then forty questions with their answers.

## The key points, chapter by chapter

| Chapter | What you should take away |
|---|---|
| **1. The machine learning workflow** | A learning problem is framed by the **row of the table**, the **prediction date** and the **target**. We separate **training, validation and test**; we avoid **data leakage** (a variable known only after the prediction, a preprocessing step outside the pipeline). **Cross-validation** estimates the performance, but the standard deviation across folds is not an error bar. The error splits into **noise, bias² and variance**; we compare with a **baseline**, using **paired differences**, and we open the test set only **once**. ➕ Tuning the hyperparameters calls for a **nested** cross-validation. |
| **2. Supervised learning** | A model = a **family of functions**, a **loss**, an **algorithm**. A **tree** writes thresholds and interactions, but it is unstable; a **forest** averages decorrelated trees (variance $\rho\sigma^2+\frac{1-\rho}B\sigma^2$); **gradient boosting** is a gradient descent in the space of functions. On our data, the tree-based models beat logistic regression because the problem contains thresholds and interactions: **not because they are more sophisticated**. |
| **3. Unsupervised learning** | An unsupervised method **always returns a result**. We validate it with **several tests** (internal criteria, a reference without structure, stability, external truth if there is one). The scale and the choice of the variables decide the clusters. **Reducing is not neutral**: the reconstruction error is measured. ➕ t-SNE and UMAP preserve neighborhoods, not global distances. |
| **4. Features and imbalance** | **Whatever learns, learns on the training set, and on nothing else**: target encoding, imputation, scaling, selection and resampling live in a `Pipeline`. A simple model with good features can match a flexible model. When classes are imbalanced, **weights and resampling shift the probabilities without improving the ranking**; the **threshold is chosen from the costs**. |
| **5. Evaluation, calibration, interpretability** | A metric is worth only as much as the **decision** it serves: AUC to rank, **average precision** when the class is rare, **Brier** for probabilities, **costs** to decide. We **check the calibration** and repair it on a separate set. We **explain** (permutation, PDP/ICE, LIME, SHAP) without confusing the description of the model with causation. ➕ Fairness follows criteria that cannot all be met; conformal prediction gives a coverage guarantee. |
| **➕ 6. Anomalies** | Under extreme imbalance, **accuracy means nothing**; we evaluate with the average precision and an alert budget. Distances, densities, isolation forests and autoencoders detect different frauds; a supervised detector remains the best when labels exist. |
| **➕ 7. Recommendation** | We **rank** more than we predict ratings. **Popularity** is a formidable baseline; personalization (neighbors, factorization) adds a few points. The evaluation protocol, cold start and feedback loops matter more than the algorithm. |
| **➕ 8. Semi-supervised and active learning** | Neither one is a magic wand: each method rests on an **assumption about the data** that must be **measured** with the same label budget. A dataset labeled by active learning **is not representative**. |
| **➕ 9. Reinforcement learning** | Acting and learning cannot be separated: the data depend on the decisions. **Exploring has a price** (the regret); the **reward is the agent's specification**. |
| **Project (workbook)** | Frame → audit → split and set baselines → features → compare with uncertainty → tune → decide from the costs → calibrate → evaluate **once** → explain and audit fairness → report the limits. |

## Six ideas that run through the whole volume

> 💡 **The six ideas.**
> 1. **The training error is optimistic.** Only the error on data that the model has never seen says anything about the future.
> 2. **The test set is sacred.** Each time it influences a decision, it becomes a validation set.
> 3. **Data leakage is the most frequent and the most expensive mistake.** It is detected with one question: "*when is this value known?*"
> 4. **We beat a simple baseline first.** A richer model must justify its extra complexity with a gain that is *measured, with its uncertainty*.
> 5. **The metric must match the decision.** The AUC, the accuracy and the 0.5 threshold answer three different questions; the right one is often in dollars.
> 6. **Interpretability and fairness are part of the evaluation.** A model that we cannot explain, or that treats some groups badly, is not finished.

## And now?

You now know how to **build, evaluate and explain** a predictive model rigorously. **Volume IV: Advanced and Modern Topics** extends this work to deep neural networks, natural language processing and language models, and distributed computing on large volumes of data. These methods change the scale and the raw material, not the standards: everything you have learned here about **validation**, **data leakage**, **calibration** and **interpretability** remains essential there, and is often harder to apply.

> ✅ **Key takeaway, quite simply.** The model is only one step. What makes a machine learning project good is the rigor with which we asked the question, split the data, measured the error and said honestly what we do not know.
