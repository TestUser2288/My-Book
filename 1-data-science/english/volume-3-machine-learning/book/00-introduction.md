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
