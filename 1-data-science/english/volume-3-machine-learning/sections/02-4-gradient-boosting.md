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

```python hide
from sklearn.ensemble import GradientBoostingRegressor
xb = np.arange(1, 7).reshape(-1, 1); yb = np.array([3, 5, 4, 12, 20, 13.0])
gb2 = GradientBoostingRegressor(n_estimators=2, learning_rate=0.5, max_depth=1, random_state=0).fit(xb, yb)
F = [np.full(6, yb.mean())] + [p for p in gb2.staged_predict(xb)]
tab = pd.DataFrame({"x": xb[:, 0], "y": yb, "F0": F[0], "residual 1": yb - F[0], "F1": F[1], "residual 2": yb - F[1], "F2": F[2]})
NUM("F0", F[0][0]); NUM("F1_left", F[1][0]); NUM("F1_right", F[1][5]); NUM("F2_1", F[2][0]); NUM("F2_4", F[2][3]); NUM("F2_5", F[2][4])
NUM("sse_F0", ((yb - F[0]) ** 2).sum()); NUM("sse_F1", ((yb - F[1]) ** 2).sum()); NUM("sse_F2", ((yb - F[2]) ** 2).sum())
NUM("threshold_s1", gb2.estimators_[0, 0].tree_.threshold[0]); NUM("threshold_s2", gb2.estimators_[1, 0].tree_.threshold[0])
gb_long = GradientBoostingRegressor(n_estimators=100, learning_rate=0.5, max_depth=1, random_state=0).fit(xb, yb)
fig, axs = plt.subplots(1, 4, figsize=(11.2, 3.0), sharey=True)
for ax, k in zip(axs, (0, 1, 2, 100)):
    pred = F[0] if k == 0 else (F[k] if k <= 2 else gb_long.predict(xb))
    xs = np.linspace(0.6, 6.4, 300).reshape(-1, 1)
    yl = np.full(300, yb.mean()) if k == 0 else (gb2.predict(xs) if k == 2 else (gb_long.predict(xs) if k == 100 else None))
    if k == 1:
        s0 = gb2.estimators_[0, 0].predict(xs)
        yl = yb.mean() + 0.5 * s0
    ax.scatter(xb[:, 0], yb, color=ORANGE, s=34, zorder=3); ax.step(xs[:, 0], yl, color=BLUE, lw=2.0, where="mid")
    ax.set_title(f"after {k} round{'' if k == 1 else 's'}", fontsize=10); ax.set_xlabel("$x$")
axs[0].set_ylabel("spend $y$ (\\$)")
style.save(fig, "ch02-boosting-by-hand.png")
```
<!--output-->
```text
NUM F0 9.5
NUM F1_left 6.75
NUM F1_right 12.25
NUM F2_1 5.6875
NUM F2_4 11.1875
NUM F2_5 14.375
NUM sse_F0 221.5
NUM sse_F1 85.375
NUM sse_F2 44.734375
NUM threshold_s1 3.5
NUM threshold_s2 4.5
figure: ch02-boosting-by-hand.png
```

```python hide-code
print(tab.round(3).to_string(index=False))
```
<!--output-->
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

```python hide
g = np.array([-0.5, 0.5, -0.5, -0.5]); hh = np.full(4, 0.25); lam = 1.0
G, Hh = g.sum(), hh.sum()
NUM("w_leaf", -G / (Hh + lam)); NUM("w_newton_no_reg", -G / Hh)
GL, HL, GR, HR = g[:2].sum(), hh[:2].sum(), g[2:].sum(), hh[2:].sum()
NUM("split_gain", 0.5 * (GL ** 2 / (HL + lam) + GR ** 2 / (HR + lam) - (GL + GR) ** 2 / (HL + HR + lam)))
```
<!--output-->
```text
NUM w_leaf 0.5
NUM w_newton_no_reg 1.0
NUM split_gain 0.08333333333333331
```

The code confirms the calculation: the leaf value is 0.50 (1.00 without regularization) and the gain of the split is 0.083. The regularizer $\lambda$ **shrinks** the leaf values, especially for leaves that rest on few customers (small $H_j$): it is a protection against overfitting, built into the algorithm.

Third contribution: XGBoost is **fast**. It groups the values of the features into **histograms** (at most 256 bins): instead of trying every threshold, it tries only 255, so the cost of the search for the best threshold no longer depends on $n$ (filling the histograms still takes one quick pass over the data).

### 2.4.4 LightGBM and the choice of a growth strategy

**LightGBM** (Ke et al., 2017) goes further in speed. It uses histograms too, and adds two ideas: **leaf-wise growth** and saving computation on the data. XGBoost (by default) grows the tree **level by level**: all the leaves of the current level are split, then those of the next level. LightGBM splits at each step **the leaf with the largest gain**, wherever it is: the tree becomes asymmetric, sometimes with one long deep branch, and reduces the error faster for the same number of leaves. The main setting is therefore no longer the depth but the **number of leaves** (`num_leaves`), with a safeguard on the minimum leaf size (`min_child_samples`). The `scikit-learn` version, `HistGradientBoostingClassifier`, follows the same philosophy and requires no extra installation.

Three common precautions: (1) boosting **overfits if left running**, hence **early stopping** (next section); (2) it is **sensitive to label noise** (it insists on the badly predicted customers, even when it is just chance); (3) it **does not extrapolate**: like any tree-based model, it predicts a constant value outside the range of the training data.

### 2.4.5 Tuning boosting: learning rate, number of trees and early stopping

The learning rate $\nu$ and the number of trees $M$ are linked: halving $\nu$ means roughly doubling $M$ to reach a comparable level of performance. Rather than choosing $M$ by hand, we take a small $\nu$ and **stop when the validation loss stops falling**: this is **early stopping**. For this we set aside part of the training set (here 20%) as a **validation set**, distinct from the test set.

```python hide
import lightgbm as lgb
import xgboost as xgb

Xa, Xv, ya, yv = train_test_split(Xtr_c, ytr, test_size=0.2, stratify=ytr, random_state=1)
curves = {}
for lr in (0.3, 0.1, 0.03):
    m = lgb.LGBMClassifier(n_estimators=700, learning_rate=lr, num_leaves=15, subsample=0.8, subsample_freq=1, colsample_bytree=0.8,
                           n_jobs=1, random_state=0, verbose=-1)
    m.fit(Xa, ya, eval_set=[(Xv, yv)], eval_metric="binary_logloss")
    curves[lr] = np.array(m.evals_result_["valid_0"]["binary_logloss"])
fig, ax = plt.subplots(figsize=(7.2, 3.9))
for lr, col in ((0.3, RED), (0.1, ORANGE), (0.03, BLUE)):
    c = curves[lr]; k = int(c.argmin())
    ax.plot(np.arange(1, len(c) + 1), c, color=col, lw=2.0, label=f"learning rate {lr}: minimum at {k + 1} trees")
    ax.plot(k + 1, c[k], "o", color=col, ms=6)
    NUM(f"best_iter_{str(lr).replace('.', '')}", k + 1); NUM(f"best_loss_{str(lr).replace('.', '')}", c[k])
ax.set_xlabel("number of trees"); ax.set_ylabel("logistic loss on the validation set"); ax.set_ylim(0.24, 0.40); ax.legend(frameon=False, loc="upper right", fontsize=8.5, handlelength=1.2)
ax.set_title("A smaller learning rate needs more trees, and we stop at the minimum")
style.save(fig, "ch02-boosting-rate-trees.png")
```
<!--output-->
```text
NUM best_iter_03 16
NUM best_loss_03 0.2612117256916711
NUM best_iter_01 57
NUM best_loss_01 0.24895201681593074
NUM best_iter_003 246
NUM best_loss_003 0.250046488502416
figure: ch02-boosting-rate-trees.png
```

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

```python hide
xg = xgb.XGBClassifier(n_estimators=1000, learning_rate=0.05, max_depth=4, subsample=0.8, colsample_bytree=0.8, enable_categorical=True,
                       early_stopping_rounds=30, eval_metric="logloss", n_jobs=1, random_state=0).fit(Xa, ya, eval_set=[(Xv, yv)], verbose=False)
lg = lgb.LGBMClassifier(n_estimators=1000, learning_rate=0.05, num_leaves=15, subsample=0.8, subsample_freq=1, colsample_bytree=0.8, n_jobs=1,
                        random_state=0, verbose=-1).fit(Xa, ya, eval_set=[(Xv, yv)], callbacks=[lgb.early_stopping(30, verbose=False)])
p_xg, p_lg = xg.predict_proba(Xte_c)[:, 1], lg.predict_proba(Xte_c)[:, 1]
NUM("diff_xl", abs(roc_auc_score(yte, p_lg) - roc_auc_score(yte, p_xg))); NUM("iter_xgb", xg.best_iteration); NUM("auc_xgb", roc_auc_score(yte, p_xg)); NUM("iter_lgb", lg.best_iteration_); NUM("auc_lgb", roc_auc_score(yte, p_lg))
```
<!--output-->
```text
NUM diff_xl 0.004420870561515078
NUM iter_xgb 227
NUM auc_xgb 0.898176298791905
NUM iter_lgb 198
NUM auc_lgb 0.90259716935342
```

The two libraries keep 228 trees (XGBoost, which numbers its rounds from 0: round 227 is the 228th) and 198 trees (LightGBM), and get test AUCs of 0.898 and 0.903 respectively: similar values (the difference of 0.004 comes from implementation details: level-wise or leaf-wise growth, histograms, treatment of categories), because the underlying algorithm is the same. The other usual settings, with their orders of magnitude: depth 3 to 8 (XGBoost) or 15 to 63 leaves (LightGBM); minimum leaf size; `subsample` and `colsample_bytree` from 0.5 to 1; regularization $\lambda$ from 0 to 10. Chapter 1 (section 1.5, ➕) presents the methods for searching them systematically.

### 2.4.6 Missing values and categories: no tricks needed

Modern tree-based models handle **natively** two difficulties that keep a linear model busy: missing values and categories with many levels.

- **Missing values.** At each split, XGBoost, LightGBM and `HistGradientBoostingClassifier` **learn** which side to send the customers whose value is missing, by choosing the direction that reduces the loss the most. No imputation: and the **fact of being missing**, often informative (here satisfaction is missing more often when it is low), is used directly.
- **Categories.** A feature like `city` (20 levels) would give 20 columns with dummy encoding. LightGBM and `HistGradientBoostingClassifier` search directly, for a categorical feature, for **the best division of the levels into two sets**.

```python hide
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer

def hgb(): return HistGradientBoostingClassifier(learning_rate=0.05, max_iter=300, early_stopping=True, validation_fraction=0.15, n_iter_no_change=20, random_state=0)
auc = lambda m, A, B: roc_auc_score(yte, m.fit(A, ytr).predict_proba(B)[:, 1])
a_native = auc(hgb().set_params(categorical_features="from_dtype"), Xtr_c, Xte_c)
imp = SimpleImputer(strategy="median"); numeric_cols = num
Xtr_i, Xte_i = Xtr_o.copy(), Xte_o.copy()
Xtr_i[numeric_cols] = imp.fit_transform(Xtr_o[numeric_cols]); Xte_i[numeric_cols] = imp.transform(Xte_o[numeric_cols])
a_imputed = auc(hgb(), Xtr_i, Xte_i)
a_onehot = auc(hgb(), Xtr_o, Xte_o)
Xtr_k, Xte_k = Xtr.copy(), Xte.copy()
for c_ in cat:
    codes = {v: k for k, v in enumerate(sorted(Xtr[c_].dropna().unique()))}
    Xtr_k[c_], Xte_k[c_] = Xtr[c_].map(codes), Xte[c_].map(codes)
a_ordinal = auc(hgb(), Xtr_k, Xte_k)
for k, v in (("native", a_native), ("imputed", a_imputed), ("onehot", a_onehot), ("ordinal", a_ordinal)): NUM(f"auc_miss_{k}", v)
NUM("gap_miss", max(a_native, a_imputed, a_onehot, a_ordinal) - min(a_native, a_imputed, a_onehot, a_ordinal))
```
<!--output-->
```text
NUM auc_miss_native 0.9025142780303917
NUM auc_miss_imputed 0.9018824619459752
NUM auc_miss_onehot 0.9017949655494452
NUM auc_miss_ordinal 0.9012506458615586
NUM gap_miss 0.0012636321688331842
```

```python hide-code
print(pd.DataFrame({"treatment": ["native (NaN kept, native categories)", "NaN kept, categories as dummies", "NaN kept, categories as integer codes", "median in place of NaN, categories as dummies"],
                    "test AUC": [a_native, a_onehot, a_ordinal, a_imputed]}).round(4).to_string(index=False))
```
<!--output-->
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

```python hide
from sklearn.model_selection import cross_val_score

models = {
    "logistic regression": (make_pipeline(pre_lin, LogisticRegression(C=0.3, max_iter=1000)), Xtr, Xte),
    "tree (tuned depth)": (DecisionTreeClassifier(max_depth=d_opt, min_samples_leaf=5, random_state=0), Xtr_o, Xte_o),
    "random forest": (RandomForestClassifier(n_estimators=150, min_samples_leaf=5, max_features="sqrt", n_jobs=1, random_state=0), Xtr_o, Xte_o),
    "gradient boosting": (HistGradientBoostingClassifier(learning_rate=0.05, max_iter=300, early_stopping=True, validation_fraction=0.15, n_iter_no_change=20,
                                                          categorical_features="from_dtype", random_state=0), Xtr_c, Xte_c),
}
cv_scores, test_p = {}, {}
for name, (m, A, B) in models.items():
    cv_scores[name] = cross_val_score(m, A, ytr, cv=cv5, scoring="roc_auc")
    test_p[name] = m.fit(A, ytr).predict_proba(B)[:, 1]
resu = pd.DataFrame({"model": list(models), "cross-validated AUC (mean)": [cv_scores[k].mean() for k in models],
                     "std across folds": [cv_scores[k].std() for k in models], "test AUC": [roc_auc_score(yte, test_p[k]) for k in models],
                     "test logistic loss": [log_loss(yte, np.clip(test_p[k], 1e-4, 1 - 1e-4)) for k in models]})
for k, name in zip(("lr", "tree", "forest", "boost"), models):
    NUM(f"cmp_cv_{k}", cv_scores[name].mean()); NUM(f"cmp_sd_{k}", cv_scores[name].std()); NUM(f"cmp_test_{k}", roc_auc_score(yte, test_p[name])); NUM(f"cmp_ll_{k}", resu.loc[resu['model'] == name, 'test logistic loss'].iloc[0])
fold_diff = cv_scores["gradient boosting"] - cv_scores["logistic regression"]
NUM("fold_diff_mean", fold_diff.mean()); NUM("fold_diff_min", fold_diff.min()); NUM("fold_diff_max", fold_diff.max())
# paired bootstrap on the test set: we resample the SAME customers for both models
rng = np.random.default_rng(42); n_t = len(yte); yv_ = yte.to_numpy()
def boot_diff(a, b, B=400):
    d = []
    for _ in range(B):
        i = rng.integers(0, n_t, n_t); d.append(roc_auc_score(yv_[i], test_p[a][i]) - roc_auc_score(yv_[i], test_p[b][i]))
    return np.percentile(d, [2.5, 97.5]), float(np.mean(d))
(ci_bl, m_bl) = boot_diff("gradient boosting", "logistic regression"); (ci_bf, m_bf) = boot_diff("gradient boosting", "random forest"); (ci_fl, m_fl) = boot_diff("random forest", "logistic regression")
NUM("bl_lo", ci_bl[0]); NUM("bl_hi", ci_bl[1]); NUM("bl_m", m_bl); NUM("bf_lo", ci_bf[0]); NUM("bf_hi", ci_bf[1]); NUM("bf_m", m_bf); NUM("fl_lo", ci_fl[0]); NUM("fl_hi", ci_fl[1]); NUM("fl_m", m_fl)
fig, ax = plt.subplots(figsize=(7.4, 3.8))
names = list(models)[::-1]
for i, name in enumerate(names):
    ax.errorbar(cv_scores[name].mean(), i, xerr=cv_scores[name].std(), fmt="o", color=BLUE, capsize=4, ms=7, lw=1.8)
    ax.plot(roc_auc_score(yte, test_p[name]), i, "D", color=ORANGE, ms=7)
ax.set_yticks(range(len(names))); ax.set_yticklabels(names); ax.set_xlabel("AUC")
ax.set_title("Four families, same data: cross-validation (± 1 standard deviation) and test")
ax.plot([], [], "o", color=BLUE, label="cross-validation (5 folds)"); ax.plot([], [], "D", color=ORANGE, label="test set"); ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.45, -0.17), ncol=2, fontsize=9)
style.save(fig, "ch02-model-comparison.png")
```
<!--output-->
```text
NUM cmp_cv_lr 0.8604952187606483
NUM cmp_sd_lr 0.00976691303196902
NUM cmp_test_lr 0.8659260480456529
NUM cmp_ll_lr 0.281619361166037
NUM cmp_cv_tree 0.8630064145279306
NUM cmp_sd_tree 0.0065562797967407115
NUM cmp_test_tree 0.8846884990131328
NUM cmp_ll_tree 0.2584057980041127
NUM cmp_cv_forest 0.8856381691177188
NUM cmp_sd_forest 0.008547343755860241
NUM cmp_test_forest 0.896308480979665
NUM cmp_ll_forest 0.26076026403624336
NUM cmp_cv_boost 0.890040519139282
NUM cmp_sd_boost 0.007714006266178971
NUM cmp_test_boost 0.9025142780303917
NUM cmp_ll_boost 0.24373326413122975
NUM fold_diff_mean 0.029545300378633742
NUM fold_diff_min 0.0204961279130077
NUM fold_diff_max 0.03459200645901439
NUM bl_lo 0.024526955942610226
NUM bl_hi 0.04874745812343218
NUM bl_m 0.036596826728586745
NUM bf_lo -0.0008815001168591376
NUM bf_hi 0.013776925431040175
NUM bf_m 0.006168714765503391
NUM fl_lo 0.02137125880847495
NUM fl_hi 0.041793330933795454
NUM fl_m 0.03044933357355249
figure: ch02-model-comparison.png
```

```python hide-code
print(resu.round(4).to_string(index=False))
```
<!--output-->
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
