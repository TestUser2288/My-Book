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

```python hide
from sklearn.metrics import log_loss, accuracy_score, brier_score_loss
yy = np.array([0, 0, 0, 1, 0, 1, 1, 1]); pp = np.array([0.05, 0.10, 0.20, 0.30, 0.40, 0.60, 0.80, 0.90])
print("accuracy", accuracy_score(yy, pp > 0.5), "| log-loss", round(log_loss(yy, pp), 4), "| Brier", round(brier_score_loss(yy, pp), 4), "| AUC", roc_auc_score(yy, pp))
terms = -np.log(np.where(yy == 1, pp, 1 - pp)); print("terms", terms.round(3), "sum", terms.sum().round(3), "share of D", (terms[3] / terms.sum()).round(3))
```
<!--output-->
```text
accuracy 0.875 | log-loss 0.3667 | Brier 0.1141 | AUC 0.9375
terms [0.051 0.105 0.223 1.204 0.511 0.511 0.223 0.105] sum 2.934 share of D 0.41
```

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

```python hide
fig, ax = plt.subplots(figsize=(10, 3.0))
ax.set_xlim(0, 10); ax.set_ylim(0, 3.2); ax.axis("off")
ax.annotate("", xy=(9.8, 0.75), xytext=(0.2, 0.75), arrowprops=dict(arrowstyle="->", color=INK2, lw=1.6))
ax.plot([5, 5], [0.55, 2.15], color=RED, lw=2.4)
ax.text(5, 2.5, "prediction date $t_0$ (December 31)", ha="center", color=RED, fontsize=10)
ax.add_patch(plt.Rectangle((0.4, 1.0), 4.5, 0.95, color=BLUE, alpha=0.18))
ax.text(2.65, 1.48, "past: input features\n(history, tickets, satisfaction…)", ha="center", va="center", color=BLUE, fontsize=10)
ax.add_patch(plt.Rectangle((5.1, 1.0), 3.3, 0.95, color=ORANGE, alpha=0.22))
ax.text(6.75, 1.48, "90 days: we observe the target\n(did the customer order again?)", ha="center", va="center", color=ORANGE, fontsize=10)
ax.plot([8.4, 8.4], [0.6, 1.95], color=INK2, lw=1.2, ls="--")
ax.text(8.5, 0.2, "March 31: the target is known", ha="center", color=INK2, fontsize=9.5)
ax.text(9.6, 0.95, "time", color=MUTED, fontsize=9)
plt.savefig("figures/ch01-timeline.png", dpi=200, bbox_inches="tight"); plt.close()
```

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

```python hide
Xl = X_tr.copy(); Xl["orders_after_target"] = df.loc[X_tr.index, "orders_after_target"]
without = cross_val_score(hgb_model(), X_tr, y_tr, cv=5, scoring="roc_auc")
with_ = cross_val_score(hgb_model(), Xl, y_tr, cv=5, scoring="roc_auc")
print("cross-validated AUC: without", without.mean().round(4), "| with", with_.mean().round(4), "| gap", (with_.mean() - without.mean()).round(4))
auc_uni = {c: roc_auc_score(y_tr, df.loc[X_tr.index, c].fillna(df[c].median())) for c in NUM + ["orders_after_target"]}
auc_uni = pd.Series({k: max(v, 1 - v) for k, v in auc_uni.items()}).sort_values(ascending=False)
print("univariate AUC of the trap column:", auc_uni["orders_after_target"].round(3), "| rank", list(auc_uni.index).index("orders_after_target") + 1, "of", len(auc_uni), "| best honest feature:", auc_uni.drop("orders_after_target").index[0], auc_uni.drop("orders_after_target").iloc[0].round(3))
from sklearn.inspection import permutation_importance
a, b, ya, yb = train_test_split(Xl, y_tr, test_size=0.3, stratify=y_tr, random_state=1)
m1 = hgb_model().fit(a, ya)
pi = permutation_importance(m1, b, yb, scoring="roc_auc", n_repeats=3, random_state=0)
ranking = pd.Series(pi.importances_mean, index=b.columns).sort_values(ascending=False)
print("permutation importance (loss of AUC):", ranking.head(4).round(3).to_dict(), "| rank of the trap column:", list(ranking.index).index("orders_after_target") + 1)
fig, ax = plt.subplots(1, 2, figsize=(10.5, 3.6), gridspec_kw={"width_ratios": [0.8, 1.2]})
ax[0].bar(["without the\ntrap column", "with the\ntrap column"], [without.mean(), with_.mean()], color=[BLUE, RED], width=0.55)
for i, v in enumerate([without.mean(), with_.mean()]): ax[0].text(i, v + 0.004, f"{v:.3f}", ha="center", color=INK2)
ax[0].set_ylim(0.8, 0.95); ax[0].set_ylabel("cross-validated AUC"); ax[0].set_title('The "gain" is a mirage'); ax[0].grid(axis="x", visible=False)
top = ranking.head(6)[::-1]
ax[1].barh([n.replace("_", " ") for n in top.index], top.values, color=[RED if n == "orders_after_target" else BLUE for n in top.index])
ax[1].set_xlabel("loss of AUC when the feature is shuffled"); ax[1].set_title("Permutation importance"); ax[1].grid(axis="y", visible=False)
plt.tight_layout(); plt.savefig("figures/ch01-leakage.png", dpi=200, bbox_inches="tight"); plt.close()
```
<!--output-->
```text
cross-validated AUC: without 0.8895 | with 0.9221 | gap 0.0325
univariate AUC of the trap column: 0.759 | rank 2 of 16 | best honest feature: spend_12m 0.774
permutation importance (loss of AUC): {'orders_after_target': 0.156, 'age': 0.047, 'recency_days': 0.034, 'average_satisfaction': 0.024} | rank of the trap column: 1
```

![Left: the cross-validated AUC goes from 0.89 to 0.92 when we add the column of future orders. Right: this column becomes the most "important" feature of the model.](figures/ch01-leakage.png)

The AUC goes from 0.890 to 0.922: a gain of three points, which would delight any team. And the trap column becomes the most important feature of the model (right-hand figure). **It is a mirage.** The number of orders in the following three months is precisely what we are trying to predict: a customer who no longer orders has, by definition, zero orders afterwards. On December 31, this column **does not exist yet**. The "with" model therefore cannot be used: in production, it would receive missing or made-up values, and its real performance would collapse to that of the "without" model, or even lower (it has leaned on information that never arrives).

> ⚠️ **An imperfect leak detector.** You often hear that a feature that is "too good to be true" gives the leak away. Here, it is discreet: taken alone, the trap column has an AUC of 0.76, in **second place** out of 16 features, just behind the amount spent (0.77); nothing outlandish, and ranking the features by their individual predictive power would not have flagged it. What gives it away is (1) **the calendar audit** ("when is this value known?") and (2) the **jump** in performance when we add it, combined with its outsized importance. Target leakage is a mistake of **reasoning**, rarely visible in the numbers alone.

**A second case: contamination through feature selection.** Here is a classic experiment. We generate 100 fictitious customers with 2,000 features of **pure noise** and a target drawn by coin flip: there is nothing to find. We keep the 10 features most correlated with the target, then estimate the performance by cross-validation.

```python hide
from sklearn.feature_selection import SelectKBest, f_classif
rng = np.random.default_rng(0); Xn = rng.normal(size=(100, 2000)); yn = rng.integers(0, 2, 100)
cvn = StratifiedKFold(5, shuffle=True, random_state=0)
wrong = cross_val_score(LogisticRegression(max_iter=1000), SelectKBest(f_classif, k=10).fit_transform(Xn, yn), yn, cv=cvn, scoring="roc_auc").mean()
right = cross_val_score(make_pipeline(SelectKBest(f_classif, k=10), LogisticRegression(max_iter=1000)), Xn, yn, cv=cvn, scoring="roc_auc").mean()
print("selection BEFORE cross-validation:", round(wrong, 3), "| selection INSIDE the pipeline:", round(right, 3))
```
<!--output-->
```text
selection BEFORE cross-validation: 0.879 | selection INSIDE the pipeline: 0.602
```

By selecting the features **on all the data before** validating, we get an AUC of **0.88** on a dataset that contains nothing but noise. By redoing the selection **inside each fold** (in a *pipeline*), we drop to 0.60, which, with 100 observations, is the normal scatter around chance (0.5). The difference between 0.88 and 0.60 measures the contamination: the validation data had "voted" in the choice of features.

> ✅ **Key takeaways.**
> - A model is judged on data **it has not seen**, because the training error is on average **optimistic** (proof in 1.1.2).
> - One row = one unit of analysis at a **prediction date**; every feature must be **known on that date**. The calendar audit is the best defense against leakage.
> - Three roles: **training** (fit), **validation** (choose, often), **test** (evaluate, **only once**).
> - Any processing step that *learns* from the data (imputation, scaling, selection, target encoding) is part of the model: it must be **fitted on the training set only**, inside a pipeline.
> - The loss guides the algorithm, the **metric** guides the decision; accuracy alone is misleading on imbalanced classes.
