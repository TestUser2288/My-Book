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
