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

```python hide
rng = np.random.default_rng(0); mu, s2, n = 2.0, 4.0, 4
mbar = rng.normal(mu, np.sqrt(s2 / n), 400000)
print("simulated MSE: mean", ((mbar - mu) ** 2).mean().round(3), "| 0.8 x mean", ((0.8 * mbar - mu) ** 2).mean().round(3), "| c* =", mu ** 2 / (mu ** 2 + s2 / n))
```
<!--output-->
```text
simulated MSE: mean 1.003 | 0.8 x mean 0.802 | c* = 0.8
```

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

```python hide
from numpy.polynomial import Polynomial
rng = np.random.default_rng(1); f_true = lambda x: np.sin(1.5 * np.pi * x); sig = 0.3; N = 30; R = 500; grid = np.linspace(0, 1, 200)
rows = []; ex = {}
for d in range(1, 13):
    P = np.empty((R, len(grid)))
    for r in range(R):
        x = rng.uniform(0, 1, N); yy = f_true(x) + rng.normal(0, sig, N); P[r] = Polynomial.fit(x, yy, d)(grid)
    rows.append((d, ((P.mean(0) - f_true(grid)) ** 2).mean(), P.var(0).mean()))
    if d in (1, 3, 7): ex[d] = P[:12]
tab = pd.DataFrame(rows, columns=["degree", "bias²", "variance"]); tab["expected error"] = tab["bias²"] + tab["variance"] + sig ** 2
print(tab[tab["degree"] <= 7].round(4).to_string(index=False))
print("degrees 8 and 9: variance", tab.loc[7, "variance"].round(2), "and", tab.loc[8, "variance"].round(0))
fig, ax = plt.subplots(1, 4, figsize=(12.5, 3.0), gridspec_kw={"width_ratios": [1, 1, 1, 1.35]})
for a_, d in zip(ax[:3], (1, 3, 7)):
    for p in ex[d]: a_.plot(grid, p, color=BLUE, alpha=0.35, lw=1)
    a_.plot(grid, f_true(grid), color=ORANGE, lw=2); a_.set_ylim(-2.2, 2.2); a_.set_title(f"degree {d}", fontsize=10); a_.set_xlabel("x")
ax[0].set_ylabel("prediction")
ax[3].plot(tab["degree"][:7], tab["bias²"][:7], color=VIOLET, label="bias²"); ax[3].plot(tab["degree"][:7], tab["variance"][:7], color=AQUA, label="variance")
ax[3].plot(tab["degree"][:7], tab["expected error"][:7], color=RED, lw=2.4, label="expected error")
ax[3].axhline(sig ** 2, color=MUTED, ls="--", lw=1, label="irreducible noise")
ax[3].set_xlabel("degree of the polynomial"); ax[3].legend(frameon=False, fontsize=8.5); ax[3].set_ylim(0, 0.55)
plt.tight_layout(); plt.savefig("figures/ch01-bias-variance.png", dpi=200, bbox_inches="tight"); plt.close()
```
<!--output-->
```text
 degree  bias²  variance  expected error
      1 0.1835    0.0241          0.2976
      2 0.0330    0.0166          0.1396
      3 0.0033    0.0175          0.1108
      4 0.0003    0.0252          0.1155
      5 0.0001    0.0758          0.1659
      6 0.0003    0.1434          0.2337
      7 0.0012    0.4150          0.5062
degrees 8 and 9: variance 5.58 and 1906.0
```

![Bias and variance of a polynomial of increasing degree. Left: 12 fits (blue) of degree 1, 3 and 7 on different training sets, and the true function (orange). Right: squared bias, variance and expected error as a function of the degree.](figures/ch01-bias-variance.png)

The three panels on the left show **bundles of arrows**: degree 1 always gives more or less the same line, but it is far from the curve (high bias, low variance); degree 7 gives very different curves from one training set to another (high variance); degree 3 follows the curve well and varies little from one training set to another. On the right, the tradeoff: the bias collapses as early as degree 3, the variance grows, and the expected error is smallest at **degree 3** (0.111, to be compared with the floor of 0.09). Further on, things get worse quickly: the variance exceeds 5 at degree 8 and 1,000 at degree 9, because, with 30 points, a polynomial of degree 9 can oscillate wildly in the regions without data.

### 1.3.5 Underfitting, overfitting

The usual vocabulary names the two extremes:

- **Underfitting**: the model is **too rigid** to represent the structure of the data; bias dominates. The training **and** validation errors are both high.
- **Overfitting**: the model is **too flexible**; it has learned the noise of the training sample; variance dominates. The training error is low, the validation error much higher.

Let us reproduce this on the shop's data, with a decision tree that we allow to grow deeper and deeper (a deeper tree asks more questions in a row: it is a more flexible model; chapter 2 covers it in detail). For each depth from 1 to 20, we measure the AUC on the training data and by cross-validation.

```python hide
from sklearn.tree import DecisionTreeClassifier
tree = make_pipeline(SimpleImputer(strategy="median"), DecisionTreeClassifier(random_state=0))
depths = list(range(1, 21)); cv3 = StratifiedKFold(3, shuffle=True, random_state=0)
tr_, va_ = validation_curve(tree, X_tr[NUM], y_tr, param_name="decisiontreeclassifier__max_depth", param_range=depths, cv=cv3, scoring="roc_auc")
mt, mv = tr_.mean(1), va_.mean(1); mb = int(mv.argmax())
print("best depth", depths[mb], "| validation AUC", mv[mb].round(3), "| training AUC at this depth", mt[mb].round(3), "| depth 20: training", mt[-1].round(3), "validation", mv[-1].round(3), "| depth 1: training", mt[0].round(3), "validation", mv[0].round(3))
fig, ax = plt.subplots(figsize=(7.2, 3.6))
ax.plot(depths, mt, color=BLUE, lw=2, label="training"); ax.plot(depths, mv, color=ORANGE, lw=2, label="cross-validation")
ax.axvline(depths[mb], color=MUTED, ls="--", lw=1); ax.text(depths[mb] + 0.3, 0.52, f"best depth: {depths[mb]}", color=INK2, fontsize=9)
ax.set_xlabel("depth of the tree (model complexity)"); ax.set_ylabel("AUC"); ax.legend(frameon=False, loc="lower right"); ax.set_ylim(0.5, 1.02)
ax.annotate("underfitting", xy=(1.3, 0.65), color=INK2, fontsize=9); ax.annotate("overfitting", xy=(13, 0.79), color=INK2, fontsize=9)
plt.tight_layout(); plt.savefig("figures/ch01-complexity.png", dpi=200, bbox_inches="tight"); plt.close()
```
<!--output-->
```text
best depth 4 | validation AUC 0.864 | training AUC at this depth 0.882 | depth 20: training 1.0 validation 0.681 | depth 1: training 0.708 validation 0.708
```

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

```python hide
sizes = [200, 500, 1000, 2000, 4000, 6000]; curves = {}
for name, mod, Xm in [("logistic regression", logit_model(), X_tr), ("gradient boosting", hgb_model(), X_tr),
                      ("deep decision tree", make_pipeline(SimpleImputer(strategy="median"), DecisionTreeClassifier(random_state=0)), X_tr[NUM])]:
    ts, trn, vl = learning_curve(mod, Xm, y_tr, train_sizes=sizes, cv=cv3, scoring="roc_auc")[:3]
    curves[name] = (trn.mean(1), vl.mean(1))
    print(name, "| training", trn.mean(1).round(3), "| validation", vl.mean(1).round(3))
fig, ax = plt.subplots(1, 3, figsize=(11.5, 3.3), sharey=True)
for a_, (name, (trn, vl)) in zip(ax, curves.items()):
    a_.plot(sizes, trn, color=BLUE, lw=2, marker="o", ms=4, label="training"); a_.plot(sizes, vl, color=ORANGE, lw=2, marker="o", ms=4, label="validation")
    a_.set_title(name, fontsize=10); a_.set_xlabel("customers used for training"); a_.set_xscale("log"); a_.set_xticks([200, 1000, 6000]); a_.set_xticklabels(["200", "1,000", "6,000"]); a_.minorticks_off()
ax[0].set_ylabel("AUC"); ax[0].legend(frameon=False, loc="lower right"); ax[0].set_ylim(0.6, 1.02)
plt.tight_layout(); plt.savefig("figures/ch01-learning-curves.png", dpi=200, bbox_inches="tight"); plt.close()
```
<!--output-->
```text
logistic regression | training [0.974 0.91  0.892 0.883 0.872 0.868] | validation [0.826 0.833 0.845 0.851 0.857 0.86 ]
gradient boosting | training [1.    1.    1.    1.    1.    0.999] | validation [0.827 0.847 0.863 0.869 0.877 0.886]
deep decision tree | training [1. 1. 1. 1. 1. 1.] | validation [0.657 0.651 0.675 0.686 0.677 0.682]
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
