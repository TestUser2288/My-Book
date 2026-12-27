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

```python hide
import optuna
optuna.logging.set_verbosity(optuna.logging.WARNING)
from scipy.stats import loguniform, randint
X5 = X_tr.sample(5000, random_state=0); y5 = y_tr.loc[X5.index]
```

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

```python hide
grid_scores = np.sort(gs.cv_results_["mean_test_score"])
dist = {"learning_rate": loguniform(0.01, 0.5), "max_leaf_nodes": randint(4, 128), "l2_regularization": loguniform(1e-3, 10), "min_samples_leaf": randint(5, 100)}
best_ones = []
for s in range(5):
    best_ones.append(RandomizedSearchCV(hgb_model(), dist, n_iter=9, cv=cv, scoring="roc_auc", random_state=s).fit(X5, y5).best_score_)
print("grid: best", gs.best_params_, round(gs.best_score_, 4), "| the 9 scores", grid_scores.round(4))
print("random search (9 trials, 5 seeds): best scores", np.round(best_ones, 4), "| mean", np.mean(best_ones).round(4))
print("probability of hitting a 5% zone: n=9:", round(1 - 0.95 ** 9, 3), "| n for 95%:", int(np.ceil(np.log(0.05) / np.log(0.95))))
```
<!--output-->
```text
grid: best {'learning_rate': 0.03, 'max_leaf_nodes': 8} 0.8975 | the 9 scores [0.8744 0.8759 0.885  0.8854 0.8862 0.8868 0.8913 0.8966 0.8975]
random search (9 trials, 5 seeds): best scores [0.8941 0.8966 0.8918 0.8951 0.8974] | mean 0.895
probability of hitting a 5% zone: n=9: 0.37 | n for 95%: 59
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

```python hide
random_study = optuna.create_study(direction="maximize", sampler=optuna.samplers.RandomSampler(seed=0))
random_study.optimize(objective, n_trials=30)
vt = [t.value for t in study.trials]; va = [t.value for t in random_study.trials]
print("TPE: best", round(max(vt), 4), "at trial", int(np.argmax(vt)) + 1, "| random: best", round(max(va), 4), "at trial", int(np.argmax(va)) + 1)
print("TPE: best parameters", {k: round(v, 3) for k, v in study.best_params.items()})
print("mean of the first 10 trials: TPE", np.mean(vt[:10]).round(4), "random", np.mean(va[:10]).round(4), "| mean of the last 10: TPE", np.mean(vt[-10:]).round(4), "random", np.mean(va[-10:]).round(4))
fig, ax = plt.subplots(figsize=(7.2, 3.5))
ax.plot(range(1, 31), np.maximum.accumulate(vt), color=BLUE, lw=2, drawstyle="steps-post", label="TPE (Optuna)")
ax.plot(range(1, 31), np.maximum.accumulate(va), color=ORANGE, lw=2, drawstyle="steps-post", label="random search")
ax.scatter(range(1, 31), vt, color=BLUE, s=14, alpha=0.5); ax.scatter(range(1, 31), va, color=ORANGE, s=14, alpha=0.5)
ax.set_xlabel("trial number"); ax.set_ylabel("cross-validated AUC"); ax.legend(frameon=False, loc="lower right"); ax.set_ylim(0.84, 0.905)
ax.set_title("Best score reached after each trial (lines) and score of each trial (dots)", fontsize=9.5)
plt.tight_layout(); plt.savefig("figures/ch01-search.png", dpi=200, bbox_inches="tight"); plt.close()
```
<!--output-->
```text
TPE: best 0.8951 at trial 29 | random: best 0.8984 at trial 25
TPE: best parameters {'learning_rate': 0.038, 'max_leaf_nodes': 121, 'l2_regularization': 0.261, 'min_samples_leaf': 95}
mean of the first 10 trials: TPE 0.8862 random 0.8862 | mean of the last 10: TPE 0.8926 random 0.888
```

![Optimization of 4 hyperparameters of a gradient boosting model in 30 trials: best score reached after each trial (lines) and score of each trial (dots), for Optuna's TPE (blue) and for random search (orange).](figures/ch01-search.png)

(The TPE starts with 10 **random** trials, identical here to those of random search since the seed is the same: this is why the first ten dots of the figure coincide.) Both methods end at the same level: **0.895** for the TPE, **0.898** for random search, a difference of 0.003, within the noise of the measurement (section 1.4.3). In this experiment, **the TPE did no better than chance**; the first ten trials of the two methods have the same mean (0.886), but the **last ten** of the TPE have a mean of 0.893, against 0.888 for random search: it did learn to focus on the good regions, though that was not enough, here, to beat the best lucky draw. This result is a good example of **experimental honesty**: we cannot conclude that a "smarter" method always wins, especially with a budget of 30 trials for 4 hyperparameters. Bayesian optimization mostly keeps its promises when **each trial is very expensive** (neural networks, large datasets) and the budget is of the order of a few dozen trials.

### 1.5.4 Early stopping

For models built **iteration after iteration** (boosting, neural networks), the **number of iterations** is itself a hyperparameter, and a very effective regularizer: with too few, the model underfits; with too many, it overfits. **Early stopping** saves us from having to guess it: we set aside a small part of the data (15% here), follow the loss on this part at each iteration, and **stop when it no longer goes down** for a fixed number of iterations (the "patience", here 10).

```python hide
m = HistGradientBoostingClassifier(categorical_features="from_dtype", early_stopping=True, validation_fraction=0.15, n_iter_no_change=10, max_iter=500, learning_rate=0.1, random_state=0).fit(X_tr, y_tr)
loss_tr, loss_va = -m.train_score_[1:], -m.validation_score_[1:]; best_it = int(np.argmin(loss_va)) + 1
print("stopped after", m.n_iter_, "iterations out of a maximum of 500 | best iteration", best_it, "| minimum validation loss", loss_va.min().round(4), "| training loss at the stop", loss_tr[-1].round(4))
fig, ax = plt.subplots(figsize=(7.2, 3.4))
ax.plot(range(1, len(loss_tr) + 1), loss_tr, color=BLUE, lw=2, label="training"); ax.plot(range(1, len(loss_va) + 1), loss_va, color=ORANGE, lw=2, label="internal validation")
ax.axvline(best_it, color=MUTED, ls="--", lw=1); ax.text(best_it + 1, loss_va.max() * 0.93, f"best iteration: {best_it}", fontsize=9, color=INK2)
ax.set_xlabel("iteration (number of trees)"); ax.set_ylabel("log loss"); ax.legend(frameon=False)
plt.tight_layout(); plt.savefig("figures/ch01-early-stopping.png", dpi=200, bbox_inches="tight"); plt.close()
```
<!--output-->
```text
stopped after 55 iterations out of a maximum of 500 | best iteration 45 | minimum validation loss 0.2709 | training loss at the stop 0.1485
```

![Log loss of a gradient boosting model on the training data (blue) and on the internal validation part (orange) according to the number of iterations; early stopping interrupts training shortly after the validation minimum.](figures/ch01-early-stopping.png)

The training loss keeps going down, while that of the internal validation reaches its minimum at iteration 45 and then stops improving; the algorithm stops at iteration 55 (45 plus the patience of 10), well before the maximum of 500. **We did not have to choose the number of trees by hand.** Be careful, though: the internal validation part is drawn **at random**, which makes the number of iterations depend on the seed (this is the phenomenon of section 1.4.3).

### 1.5.5 The tuning trap and nested validation

Here is the central trap of this section. Each time we try a combination and read its validation score, we **learn something about the validation set**. After hundreds of trials, the best score is that of a combination **selected because it did well on this validation**, partly by luck: it is the optimism bias of the proof in 1.1.2, applied to the selection of a setting.

Let us measure it in a case where we know the truth: **there is nothing to learn**. We take 150 customers, replace their labels with coin flips, and tune a decision tree (depth, leaf size, number of features considered) with 300 random trials evaluated by 5-fold cross-validation. We then evaluate the selected setting on 1,000 "fresh" customers, also with random labels.

```python hide
rng = np.random.default_rng(0); n_learn = 150
Xb = X_tr[NUM].fillna(X_tr[NUM].median()).sample(n_learn + 1000, random_state=1).values; yb_ = rng.integers(0, 2, n_learn + 1000)
Xa, Xh, ya_, yh = Xb[:n_learn], Xb[n_learn:], yb_[:n_learn], yb_[n_learn:]
from sklearn.tree import DecisionTreeClassifier
tree_dist = {"max_depth": randint(1, 12), "min_samples_leaf": randint(1, 20), "max_features": randint(1, len(NUM))}
r = RandomizedSearchCV(DecisionTreeClassifier(random_state=0), tree_dist, n_iter=300, cv=5, scoring="roc_auc", random_state=0).fit(Xa, ya_)
print("pure noise: best cross-validated AUC", round(r.best_score_, 3), "| AUC of the same setting on 1000 fresh customers", round(roc_auc_score(yh, r.predict_proba(Xh)[:, 1]), 3))
```
<!--output-->
```text
pure noise: best cross-validated AUC 0.661 | AUC of the same setting on 1000 fresh customers 0.533
```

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
