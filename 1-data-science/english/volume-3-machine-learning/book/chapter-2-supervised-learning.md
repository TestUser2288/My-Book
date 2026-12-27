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
