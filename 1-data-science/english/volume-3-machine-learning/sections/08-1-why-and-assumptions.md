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

```python hide
a, b = -1.4, 0.6
U = np.array([-2.1, -1.8, -1.2, 1.3, 1.7, 2.0])
f0 = (a + b) / 2
A = [a] + [u for u in U if u < f0]
B = [b] + [u for u in U if u >= f0]
print("initial boundary:", round(f0, 4), "| centers:", round(np.mean(A), 4), round(np.mean(B), 4),
      "| new boundary:", round((np.mean(A) + np.mean(B)) / 2, 4))
```
<!--output-->
```text
initial boundary: -0.4 | centers: -1.625 1.4 | new boundary: -0.1125
```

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

```python hide
from sklearn.datasets import make_moons, make_blobs
datasets = {"moons": make_moons(300, noise=0.08, random_state=0),
            "overlap": make_blobs(300, centers=[[-0.75, 0], [0.75, 0]], cluster_std=1.6, random_state=0)}

def two_methods(X, y, seed):
    rng = np.random.default_rng(seed)
    idx = np.r_[rng.choice(np.where(y == 0)[0], 3, replace=False), rng.choice(np.where(y == 1)[0], 3, replace=False)]
    y_part = np.full(len(y), -1)
    y_part[idx] = y[idx]
    sup = LogisticRegression().fit(X[idx], y[idx])
    prop = LabelSpreading(kernel="knn", n_neighbors=10, alpha=0.2, max_iter=300).fit(X, y_part)
    return idx, sup, prop

res = {}
for name, (X, y) in datasets.items():
    sc = np.array([[m.score(X, y) for m in two_methods(X, y, s)[1:]] for s in range(20)])
    res[name] = sc
    print(f"{name:14s} supervised {sc[:, 0].mean():.3f} (± {sc[:, 0].std():.3f})   propagation {sc[:, 1].mean():.3f} (± {sc[:, 1].std():.3f})")

fig, axes = plt.subplots(2, 2, figsize=(9.2, 7.6))
for r, (name, (X, y)) in enumerate(datasets.items()):
    gains = res[name][:, 1] - res[name][:, 0]
    typical_seed = int(np.argmin(np.abs(gains - gains.mean())))          # representative draw: gain close to the mean gain
    idx, sup, prop = two_methods(X, y, typical_seed)
    xx, yy_ = np.meshgrid(np.linspace(X[:, 0].min() - 0.5, X[:, 0].max() + 0.5, 220), np.linspace(X[:, 1].min() - 0.5, X[:, 1].max() + 0.5, 220))
    grid = np.c_[xx.ravel(), yy_.ravel()]
    for c, (title, m) in enumerate([("supervised model (6 labels)", sup), ("with propagation (same 6 labels)", prop)]):
        ax = axes[r, c]
        ax.contourf(xx, yy_, m.predict(grid).reshape(xx.shape), levels=[-0.5, 0.5, 1.5], colors=["#cde2fb", "#fbd9cc"], alpha=0.8)
        ax.scatter(X[:, 0], X[:, 1], c="#9a9892", s=9, zorder=2)
        ax.scatter(X[idx, 0], X[idx, 1], c=[BLUE if v == 0 else ORANGE for v in y[idx]], s=85, edgecolor="white", linewidth=1.2, zorder=3)
        ax.set_title(f"{title}\naccuracy on the 300 points: {m.score(X, y):.2f}", fontsize=9.5)
        ax.set_xticks([]); ax.set_yticks([]); ax.grid(False)
    axes[r, 0].set_ylabel("two moons" if r == 0 else "two overlapping clouds", fontsize=10)
plt.tight_layout()
style.save(fig, "ch08-assumptions-moons.png")
```
<!--output-->
```text
moons          supervised 0.819 (± 0.046)   propagation 0.897 (± 0.062)
overlap        supervised 0.591 (± 0.076)   propagation 0.573 (± 0.056)
figure: ch08-assumptions-moons.png
```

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

```python hide
w = np.array([6] + [1] * 9, float)
rows = []
for s in range(10):
    rng = np.random.default_rng(300 + s)
    idx = rng.choice(len(yp), 50, replace=False, p=w[yp] / w[yp].sum())
    y_part = np.full(len(yp), -1)
    y_part[idx] = yp[idx]
    rows.append((LogisticRegression(max_iter=2000).fit(Xp[idx], yp[idx]).score(Xt, yt),
                 LabelSpreading(kernel="knn", n_neighbors=7, alpha=0.2, max_iter=200).fit(Xp, y_part).score(Xt, yt),
                 SelfTrainingClassifier(LogisticRegression(max_iter=2000), threshold=0.9).fit(Xp, y_part).score(Xt, yt),
                 (yp[idx] == 0).mean()))
imbalanced = np.array(rows).mean(axis=0)
print('share of "0" among the labels:', round(imbalanced[3], 3))
print("supervised", round(imbalanced[0], 3), "| propagation", round(imbalanced[1], 3), "| self-training", round(imbalanced[2], 3))
```
<!--output-->
```text
share of "0" among the labels: 0.388
supervised 0.695 | propagation 0.894 | self-training 0.649
```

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

```python hide
budgets = [10, 20, 50, 100, 200, 400, 800]
curve = []
for nl in budgets:
    sc = []
    for s in range(10):
        rng = np.random.default_rng(100 + s)
        idx = rng.choice(len(Xp), nl, replace=False)
        sc.append(LogisticRegression(max_iter=2000).fit(Xp[idx], yp[idx]).score(Xt, yt))
    curve.append(sc)
curve = np.array(curve)
ceiling = LogisticRegression(max_iter=3000).fit(Xp, yp).score(Xt, yt)
for nl, sc in zip(budgets, curve):
    print(f"{nl:4d} labels: {sc.mean():.3f} (± {sc.std():.3f})")
print("with the 1347 labels:", round(ceiling, 3))
print("with 10 labels, from", round(curve[0].min(), 3), "to", round(curve[0].max(), 3), "depending on the draw")

fig, ax = plt.subplots(figsize=(7.4, 4.2))
m, s = curve.mean(axis=1), curve.std(axis=1)
ax.fill_between(budgets, m - s, m + s, color=BLUE, alpha=0.18)
ax.plot(budgets, m, "o-", color=BLUE, lw=2)
ax.axhline(ceiling, color=MUTED, ls="--", lw=1)
ax.text(11, ceiling + 0.012, f"all the labels: {ceiling:.2f}", color=INK2, fontsize=9)
ax.set_xscale("log"); ax.set_xticks(budgets); ax.set_xticklabels(budgets)
ax.set_xlabel("number of available labels (logarithmic scale)")
ax.set_ylabel("accuracy on the test set")
ax.set_ylim(0.2, 1.02)
ax.set_title("Handwritten digits: supervised model alone")
plt.tight_layout()
style.save(fig, "ch08-supervised-curve.png")
```
<!--output-->
```text
  10 labels: 0.429 (± 0.082)
  20 labels: 0.577 (± 0.056)
  50 labels: 0.782 (± 0.042)
 100 labels: 0.874 (± 0.010)
 200 labels: 0.927 (± 0.008)
 400 labels: 0.947 (± 0.009)
 800 labels: 0.962 (± 0.003)
with the 1347 labels: 0.969
with 10 labels, from 0.331 to 0.571 depending on the draw
figure: ch08-supervised-curve.png
```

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
