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

```python hide
margins = np.linspace(-2.5, 2.5, 501)
losses = {
    "0-1": (margins <= 0).astype(float),
    "hinge": np.maximum(0, 1 - margins),
    "logistic": np.log1p(np.exp(-margins)),
    "squared": (1 - margins) ** 2,
}
fig, ax = plt.subplots(figsize=(7.2, 4.0))
colors = {"0-1": "#898781", "hinge": ORANGE, "logistic": BLUE, "squared": VIOLET}
for name, v in losses.items():
    ax.plot(margins, np.minimum(v, 4.2), color=colors[name], lw=2.2 if name != "0-1" else 1.6, label=name)
ax.set_xlabel("margin  m = y·f(x)   (negative: error; positive: correctly classified)")
ax.set_ylabel("cost")
ax.set_ylim(-0.1, 4.3)
ax.set_title("Four ways to pay for a classification error")
ax.legend(frameon=False, loc="upper right")
style.save(fig, "ch02-losses.png")
```
<!--output-->
```text
figure: ch02-losses.png
```

![Four loss functions as a function of the margin. The 0-1 loss is a staircase; the other three are convex, and can therefore be minimized by gradient descent.](figures/ch02-losses.png)

```python hide-code
m = np.array([-2.0, -1.0, 0.0, 1.0, 2.0])
tab = pd.DataFrame({"margin": m, "0-1": (m <= 0).astype(int), "hinge": np.maximum(0, 1 - m),
                    "logistic": np.log1p(np.exp(-m)), "squared": (1 - m) ** 2})
print(tab.round(3).to_string(index=False))
```
<!--output-->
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

```python hide
x4 = np.array([-2.0, -1.0, 1.0, 3.0]); y4 = np.array([0, 0, 1, 1])
def loss4(w, b):
    p = 1 / (1 + np.exp(-(w * x4 + b)))
    return float(-np.mean(y4 * np.log(p) + (1 - y4) * np.log(1 - p)))
w1 = 0.5 * 0.875
NUM("grad_w_0", np.mean((0.5 - y4) * x4))
NUM("w_after_step", w1)
NUM("loss_before_step", loss4(0.0, 0.0))
NUM("loss_after_step", loss4(w1, 0.0))
```
<!--output-->
```text
NUM grad_w_0 -0.875
NUM w_after_step 0.4375
NUM loss_before_step 0.6931471805599453
NUM loss_after_step 0.39576454603606187
```

The loss goes from 0.693 to 0.396: a single step has already clearly improved the model. Repeated hundreds of times, these steps bring the loss ever closer to its minimum. (Here, a threshold on $x$ separates the two classes perfectly: the loss tends to 0 and $w$ grows without limit, unless the penalty of section 2.1.5 holds it back.) In **stochastic gradient descent** (SGD), we do not compute the gradient on all the customers but on a small batch drawn at random (a *mini-batch*): each step is noisy, but it is $n/\text{batch size}$ times cheaper, which makes learning possible on millions of rows. This is how almost all large-scale models are trained, from linear models to neural networks.

### 2.1.4 Why features must be scaled

In our data, **recency** is expressed in days (from 0 to 365), the **number of orders** is usually a few units, the email open rate is between 0 and 1. Gradient descent on raw features like these is a nightmare: the gradient is dominated by the feature with large values, and the step $\eta$ that avoids an explosion for that one is ridiculously small for the others.

Formally, the speed of convergence depends on the **condition number** $\kappa$, the ratio between the largest and the smallest eigenvalue of the Hessian of the loss near the minimum: for a quadratic loss, the error is multiplied by $\frac{\kappa-1}{\kappa+1}$ at each step at best. The larger $\kappa$, the more the descent zigzags.

```python hide
from sklearn.linear_model import LogisticRegression

pair = ["recency_days", "orders_12m"]
A = Xtr[pair].to_numpy(float)
A_std = (A - A.mean(0)) / A.std(0)
yy = ytr.to_numpy(float)

def descent(M, step, n_iter=400):
    M1 = np.column_stack([np.ones(len(M)), M])
    th = np.zeros(M1.shape[1]); hist = []
    for _ in range(n_iter):
        p = 1 / (1 + np.exp(-M1 @ th))
        hist.append(float(-np.mean(yy * np.log(p + 1e-12) + (1 - yy) * np.log(1 - p + 1e-12))))
        th = th - step * M1.T @ (p - yy) / len(yy)
    return np.array(hist)

def hess_cond(M):
    M1 = np.column_stack([np.ones(len(M)), M])
    lr_ = LogisticRegression(C=1e6, max_iter=5000).fit(M, yy)
    p = lr_.predict_proba(M)[:, 1]
    H = M1.T @ (M1 * (p * (1 - p))[:, None]) / len(M)
    v = np.linalg.eigvalsh(H)
    return float(v.max() / v.min())

# largest step of the grid for which the loss decreases at every iteration (otherwise the descent oscillates or explodes)
monotone = lambda h: bool(np.all(np.diff(h) <= 1e-12))
step_raw = next(g for g in [1e-1, 3e-2, 1e-2, 3e-3, 1e-3, 3e-4, 1e-4, 3e-5, 1e-5, 3e-6, 1e-6]
                if np.isfinite(descent(A, g)[-1]) and monotone(descent(A, g)))
h_raw, h_std = descent(A, step_raw), descent(A_std, 0.5)
opt = LogisticRegression(C=1e6, max_iter=5000).fit(A, yy)
loss_opt = log_loss(yy, opt.predict_proba(A)[:, 1])
NUM("step_raw", step_raw)
NUM("loss_raw_400", h_raw[-1])
NUM("loss_std_400", h_std[-1])
NUM("optimal_loss", loss_opt)
NUM("kappa_raw", hess_cond(A))
NUM("kappa_std", hess_cond(A_std))

fig, ax = plt.subplots(figsize=(7.2, 3.9))
ax.plot(np.arange(1, 401), h_raw - loss_opt, color=ORANGE, lw=2.2)
ax.plot(np.arange(1, 401), h_std - loss_opt, color=BLUE, lw=2.2)
ax.set_yscale("log")
ax.set_xlabel("iteration of gradient descent")
ax.set_ylabel("gap to the minimal loss (log scale)")
ax.text(260, (h_raw - loss_opt)[260] * 0.12, "raw features\n(largest stable step)", color=ORANGE, fontsize=9, ha="left")
ax.text(120, (h_std - loss_opt)[120] * 3.0, "standardized features", color=BLUE, fontsize=9, ha="left")
ax.set_title("The same gradient descent, with and without scaling")
style.save(fig, "ch02-gradient-scaling.png")
```
<!--output-->
```text
NUM step_raw 0.0003
NUM loss_raw_400 0.5013224176347075
NUM loss_std_400 0.34231381827021456
NUM optimal_loss 0.3423125804263067
NUM kappa_raw 377485.95008772163
NUM kappa_std 13.579850952663138
figure: ch02-gradient-scaling.png
```

On a model with only two features (recency and the number of orders), the condition number of the Hessian is about 377,486 with raw features, and 13.6 once the features are **standardized** (mean 0, standard deviation 1). The chart shows the consequence: with the largest step of the grid for which the loss decreases without oscillating (0.0003), the loss is still 0.50 after 400 iterations (the minimum is 0.342), while the descent on standardized features reaches 0.342, the minimum to within about a millionth.

![Gap to the minimal loss over the iterations, for the same gradient descent. Orange: raw features (the step must stay tiny). Blue: standardized features.](figures/ch02-gradient-scaling.png)

> ⚠️ **Standardizing is not optional… for some models.** Models trained by gradient descent (linear, logistic, neural networks), with a penalty (Ridge, Lasso) or based on **distances** (k-nearest neighbors, SVM) require features on comparable scales. **Trees** and their descendants (forests, boosting) do not need it: they only compare a feature with thresholds, and an increasing transformation (changing the unit, taking the logarithm) changes neither the order nor, therefore, the splits. Chapter 4 will return to these rules in detail (section 4.1).

### 2.1.5 The penalty: a constraint in disguise

When features are numerous or correlated, the coefficients of logistic regression can become large and unstable, and the model overfits. We add a **penalty** to the loss:

$$\min_{w,b}\ L(w,b)+\lambda\,\Omega(w),\qquad \Omega(w)=\|w\|_2^2\ \text{(Ridge)}\quad\text{or}\quad\|w\|_1=\sum_j|w_j|\ \text{(Lasso)}.$$

> 📐 **Penalty and constraint, two faces of the same problem.** By the theory of Lagrange multipliers (Volume I, section 1.3.5), minimizing $L+\lambda\Omega$ amounts to minimizing $L$ **under the constraint** $\Omega(w)\le t$, with $t$ decreasing as $\lambda$ increases. Choosing a larger $\lambda$ means restricting ourselves to a **smaller region** of possible coefficients: the model is less rich, so less prone to overfitting. The region $\|w\|_2\le t$ is a **disk**; the region $\|w\|_1\le t$ is a **diamond** whose corners lie on the axes. The solution is the point where the contour lines of the loss touch the region. On a disk, this point is "anywhere"; on a diamond, it is very often **at a corner**, that is, with **a coefficient exactly equal to zero**. Hence the property of the Lasso: it **selects** features.

```python hide
from scipy.optimize import minimize

w0 = np.array([1.6, 0.9]); Q = np.array([[1.0, 0.55], [0.55, 0.35]])    # quadratic loss centered at w0
loss_q = lambda w: (w - w0) @ Q @ (w - w0)
def sol(constraint):
    r = minimize(loss_q, x0=[0.1, 0.1], constraints=[{"type": "ineq", "fun": constraint}], method="SLSQP")
    return r.x
t = 1.0
w_l2 = sol(lambda w: t ** 2 - w @ w)
w_l1 = sol(lambda w: t - np.abs(w).sum())
NUM("w_l1_1", w_l1[0]); NUM("w_l1_2", w_l1[1]); NUM("w_l2_1", w_l2[0]); NUM("w_l2_2", w_l2[1])

g1, g2 = np.meshgrid(np.linspace(-1.5, 2.4, 300), np.linspace(-1.2, 1.9, 300))
Z = np.einsum("...i,ij,...j->...", np.stack([g1 - w0[0], g2 - w0[1]], -1), Q, np.stack([g1 - w0[0], g2 - w0[1]], -1))
fig, axs = plt.subplots(1, 2, figsize=(9.6, 4.3), sharey=True)
th = np.linspace(0, 2 * np.pi, 200)
for ax, title, w_s in ((axs[0], "$\\ell_2$ penalty (Ridge): a disk", w_l2), (axs[1], "$\\ell_1$ penalty (Lasso): a diamond", w_l1)):
    ax.contour(g1, g2, Z, levels=[0.1, 0.35, 0.8, 1.5], colors=[BLUE], linewidths=1.1)
    ax.plot(*w0, "o", color=BLUE, ms=6); ax.annotate("unconstrained optimum", w0, (0.55, 1.62), color=BLUE, fontsize=8.5, bbox=dict(facecolor="#fcfcfb", edgecolor="none", pad=1.5), arrowprops=dict(arrowstyle="-", color=BLUE, lw=0.8))
    ax.axhline(0, color="#c3c2b7", lw=0.8); ax.axvline(0, color="#c3c2b7", lw=0.8)
    ax.plot(*w_s, "o", color=ORANGE, ms=8)
    ax.set_title(title, fontsize=10.5); ax.set_xlabel("coefficient $w_1$"); ax.set_aspect("equal")
axs[0].plot(np.cos(th), np.sin(th), color=ORANGE, lw=2); axs[0].set_ylabel("coefficient $w_2$")
axs[0].annotate("solution", w_l2, (0.2, -0.85), color=ORANGE, fontsize=9, bbox=dict(facecolor="#fcfcfb", edgecolor="none", pad=1.5), arrowprops=dict(arrowstyle="-", color=ORANGE, lw=0.8))
axs[1].fill([1, 0, -1, 0, 1], [0, 1, 0, -1, 0], facecolor="none", edgecolor=ORANGE, lw=2)
axs[1].annotate("solution: $w_2=0$", w_l1, (0.9, -0.85), color=ORANGE, fontsize=9, bbox=dict(facecolor="#fcfcfb", edgecolor="none", pad=1.5), arrowprops=dict(arrowstyle="-", color=ORANGE, lw=0.8))
style.save(fig, "ch02-ridge-lasso-geometry.png")
```
<!--output-->
```text
NUM w_l1_1 0.9999990251792866
NUM w_l1_2 9.74820713611349e-07
NUM w_l2_1 0.8687242347744353
NUM w_l2_2 0.49529614022577667
figure: ch02-ridge-lasso-geometry.png
```

![Contour lines of a loss (blue) and allowed region (orange) for an l2 penalty (disk) and an l1 penalty (diamond). The Lasso solution falls on a corner of the diamond, where one coefficient is zero.](figures/ch02-ridge-lasso-geometry.png)

A simple case shows the mechanism without an algorithm: if the features are orthonormal and the loss is quadratic, the Lasso **thresholds** the estimated coefficients $z_j$: $\hat w_j=\operatorname{sign}(z_j)\,(|z_j|-\lambda)_+$, while Ridge **shrinks** them: $\hat w_j=z_j/(1+\lambda)$. With $z=(3,\,0.8,\,-0.3)$ and $\lambda=0.5$, the Lasso gives $(2.5,\ 0.3,\ 0)$ (the small feature disappears) and Ridge gives $(2,\ 0.533,\ -0.2)$ (they all survive, shrunk).

On churn, let us see what the Lasso does as we vary the strength of the penalty. In `scikit-learn`, the setting is called `C` and is the **inverse** of the strength: a small `C` gives a strong penalty.

```python hide
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.model_selection import cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

pre_lin = ColumnTransformer([
    ("num", make_pipeline(SimpleImputer(strategy="median", add_indicator=True), StandardScaler()), num),
    ("cat", OneHotEncoder(handle_unknown="ignore"), cat)])
cv5 = StratifiedKFold(5, shuffle=True, random_state=0)
grid_C = np.logspace(-3, 1, 9)
rows = []
for C in grid_C:
    for pen in ("l1", "l2"):
        mod = make_pipeline(pre_lin, LogisticRegression(C=C, penalty=pen, solver="liblinear", max_iter=2000, random_state=0))
        auc_cv = cross_val_score(mod, Xtr, ytr, cv=cv5, scoring="roc_auc").mean()
        nz = int((mod.fit(Xtr, ytr)[-1].coef_ != 0).sum())
        rows.append({"C": C, "penalty": pen, "CV AUC": auc_cv, "nonzero coefficients": nz})
path = pd.DataFrame(rows)
best = path.sort_values("CV AUC", ascending=False).iloc[0]
NUM("C_opt", best["C"]); NUM("pen_opt", best["penalty"]); NUM("auc_cv_opt", best["CV AUC"])
nz_l1 = path[path["penalty"] == "l1"].set_index("C")["nonzero coefficients"]
NUM("nz_l1_strong", nz_l1.iloc[0]); NUM("nz_l1_weak", nz_l1.iloc[-1]); NUM("nz_l2_all", path[path["penalty"] == "l2"]["nonzero coefficients"].iloc[0])
NUM("n_coef_total", len(pre_lin.fit(Xtr, ytr).get_feature_names_out()))
```
<!--output-->
```text
NUM C_opt 0.31622776601683794
NUM pen_opt l2
NUM auc_cv_opt 0.8605095725050026
NUM nz_l1_strong 1
NUM nz_l1_weak 44
NUM nz_l2_all 49
NUM n_coef_total 49
```

```python hide-code
shown = path.pivot(index="C", columns="penalty", values=["CV AUC", "nonzero coefficients"])
shown.columns = ["AUC l1", "AUC l2", "n coef. l1", "n coef. l2"]
print(shown.round(4).to_string())
```
<!--output-->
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

```python hide
p_lr = logistic.predict_proba(Xte)[:, 1]
NUM("auc_lr", roc_auc_score(yte, p_lr)); NUM("logloss_lr", log_loss(yte, p_lr))
```
<!--output-->
```text
NUM auc_lr 0.8655723784007316
NUM logloss_lr 0.28194274326161317
```

With an **AUC** of 0.866 on the test set (the area under the ROC curve: the probability that a customer who left has a higher score than a customer who stayed; 0.5 = chance, 1 = perfect; chapter 5, section 5.1), this baseline is already solid. Let us now see what it **cannot** do.

### 2.1.6 What a linear score cannot write

A linear score is a **sum**: each feature pushes the result in one direction, independently of the others, and in proportion to its value. So it can express neither an **interaction** ("the risk explodes when recency is large *and* satisfaction is low *at the same time*") nor a **threshold** ("nothing happens before 150 days, then everything changes").

The textbook example is the "exclusive or" (XOR): the class depends on the **sign of the product** of two features.

```python hide
rng = np.random.default_rng(7)
P = rng.uniform(-1, 1, (600, 2))
cl = ((P[:, 0] * P[:, 1]) > 0).astype(int)
cl = np.where(rng.random(600) < 0.05, 1 - cl, cl)
Ptr, Pte, ctr, cte = train_test_split(P, cl, test_size=0.4, random_state=0, stratify=cl)
auc_xor_lin = roc_auc_score(cte, LogisticRegression().fit(Ptr, ctr).predict_proba(Pte)[:, 1])
aug = lambda M: np.column_stack([M, M[:, 0] * M[:, 1]])
auc_xor_int = roc_auc_score(cte, LogisticRegression().fit(aug(Ptr), ctr).predict_proba(aug(Pte))[:, 1])
NUM("auc_xor_lin", auc_xor_lin); NUM("auc_xor_int", auc_xor_int)
fig, ax = plt.subplots(figsize=(4.8, 4.4))
ax.scatter(P[cl == 0, 0], P[cl == 0, 1], s=14, color=BLUE, alpha=0.75, label="class 0")
ax.scatter(P[cl == 1, 0], P[cl == 1, 1], s=14, color=ORANGE, alpha=0.75, label="class 1")
ax.axhline(0, color="#c3c2b7", lw=0.8); ax.axvline(0, color="#c3c2b7", lw=0.8)
ax.set_xlabel("feature 1"); ax.set_ylabel("feature 2"); ax.set_title('The "exclusive or"'); ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=2, fontsize=9)
style.save(fig, "ch02-xor.png")
```
<!--output-->
```text
NUM auc_xor_lin 0.5026506696428572
NUM auc_xor_int 0.9364536830357143
figure: ch02-xor.png
```

![Two classes laid out as a checkerboard: the class depends on the sign of the product of the two features. No line separates them.](figures/ch02-xor.png)

A logistic regression on these two features gets an AUC of 0.503: **pure chance**. No line separates a checkerboard. Yet if we **add by hand** the "product" feature $x_1x_2$, the AUC rises to 0.936. The information was there; it is the **form** of the rule that was missing. There are two answers: make the right features by hand (interactions, thresholds: this is the *feature engineering* of chapter 4), or use a model that can write nonlinear rules **on its own**. Trees are the first of these models.

> ✅ **Key takeaways.**
> - A supervised model = **family of functions + loss + algorithm**. The linear model computes a score $w^\top x+b$; the logistic (or hinge) loss replaces the 0-1 cost, which cannot be minimized directly.
> - The gradient of the logistic loss is $\frac1n\sum(p_i-y_i)x_i$; **gradient descent** (and its stochastic version, SGD) follows it step by step. It requires **scaled** features: the condition number of the problem depends on it.
> - **Penalty = constraint**: Ridge (disk) shrinks, the Lasso (diamond) sets coefficients to zero. `C` is the inverse of the strength of the penalty.
> - A linear score **can express neither an interaction nor a threshold**; on churn, it still provides a respectable baseline (AUC 0.866).

> 📒 **Practice.** Workbook, chapter 2: application 2.1 (gradient descent written by hand) and application 2.2 (regularization paths), exercises 2.1 to 2.3.
