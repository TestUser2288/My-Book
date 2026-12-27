# Introduction: statistics or machine learning?

> "A good model is not the one that explains the past best, but the one that is least wrong about what it has not seen yet."

## Where Volume II left us

Volume II taught you to **build and interpret models**: a regression line, a logistic model, a survival model, a forecast. The central question was: *what do the data say about the mechanism that produced them?* A coefficient had a meaning, a confidence interval had another, and the assumptions of the model were checked with diagnostics.

This volume shifts the question slightly. The owner of a shop does not only want to know *why* some customers leave; she wants to **spot, this month, the ones who are about to leave**, so that she can write to them before it is too late. She is not asking for a coefficient: she is asking for a list, and a reason to trust it.

> 💡 **Intuition.** To explain is to look **backward**: to understand what happened. To predict is to look **forward**: to announce what has not taken place yet. The first is judged by the quality of the understanding, the second by the quality of the announcements, *checked on cases that the model has never seen*. The two approaches use the same mathematics; they do not set the same requirement.

## Explain or predict?

### Two questions about the same data

Take the shop's twelve thousand customers (introduced in the next section) and one question: *will the customer leave within 90 days?* There are two ways to answer it.

```python hide
import numpy as np, pandas as pd, warnings
warnings.filterwarnings("ignore")
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score

c = pd.read_csv("data/customers_ml.csv")
y = c["churn_90d"]
X = c.drop(columns=["customer_id", "churn_90d", "spend_6m", "true_segment", "orders_after_target"])
X = pd.get_dummies(X, columns=["city", "acquisition_channel", "device", "preferred_category"], dummy_na=True, dtype=float)
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, random_state=0, stratify=y)
imp = Xtr.median()
sc = StandardScaler().fit(Xtr.fillna(imp))
lr = LogisticRegression(max_iter=3000).fit(sc.transform(Xtr.fillna(imp)), ytr)
p_lr = lr.predict_proba(sc.transform(Xte.fillna(imp)))[:, 1]
gb = HistGradientBoostingClassifier(random_state=0).fit(Xtr, ytr)
p_gb = gb.predict_proba(Xte)[:, 1]
j = list(X.columns).index("recency_days")
sd_rec = Xtr["recency_days"].std()
print("train / test:", len(Xtr), "/", len(Xte))
print("share of churners: train", round(ytr.mean(), 3), "; test", round(yte.mean(), 3))
print("standardized coefficient of recency_days:", round(lr.coef_[0][j], 3), "; odds ratio per +1 standard deviation:", round(float(np.exp(lr.coef_[0][j])), 2),
      "(standard deviation =", round(sd_rec, 1), "days)")
print("odds ratio per +30 days:", round(float(np.exp(lr.coef_[0][j] * 30 / sd_rec)), 2))
print("test AUC, logistic:", round(roc_auc_score(yte, p_lr), 3), "; boosting:", round(roc_auc_score(yte, p_gb), 3))
print("training AUC, logistic:", round(roc_auc_score(ytr, lr.predict_proba(sc.transform(Xtr.fillna(imp)))[:, 1]), 3),
      "; boosting:", round(roc_auc_score(ytr, gb.predict_proba(Xtr)[:, 1]), 3))
```
<!--output-->
```text
train / test: 9000 / 3000
share of churners: train 0.14 ; test 0.14
standardized coefficient of recency_days: 0.663 ; odds ratio per +1 standard deviation: 1.94 (standard deviation = 124.0 days)
odds ratio per +30 days: 1.17
test AUC, logistic: 0.866 ; boosting: 0.898
training AUC, logistic: 0.866 ; boosting: 0.991
```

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
