## 8.2 Self-training and label propagation

Two concrete families of methods make use of unlabeled points. **Self-training** lets the model label by itself the cases it is sure of, then train on them. **Label propagation**, on the other hand, lets the known labels "flow" along a similarity graph. We build both by hand, then measure them on our two datasets, with the learning curves of section 8.1.5.

### 8.2.1 Self-training

The idea is that of the good student who corrects their own work: train a first model on the few labels, have it **predict** the unlabeled points, keep the predictions it is **very sure** of, add them to the training set as if they were true (these are called **pseudo-labels**), and start again.

> 📐 **Self-training algorithm**, with a confidence threshold $\tau\in(0,1)$:
> 1. Train the model $f$ on $\mathcal L$.
> 2. For each $x_j\in\mathcal U$, compute the predicted class $\hat y_j$ and the confidence $p_j=\max_c P(c\mid x_j)$.
> 3. For each $j$ such that $p_j\ge\tau$: add $(x_j,\hat y_j)$ to $\mathcal L$ and remove $x_j$ from $\mathcal U$.
> 4. Go back to step 1 until no point exceeds the threshold (or a maximum number of rounds is reached).

The base model can be **any** classifier able to give probabilities. In scikit-learn, self-training is a wrapper around this model, and all you need to do is pass the whole table with the partial labels (the `-1` convention, introduction of the chapter):

```python hide
rng = np.random.default_rng(100)
labeled_indices = rng.choice(len(Xp), 50, replace=False)        # 50 "labeled" images out of 1,347
y_partial = np.full(len(Xp), -1)
y_partial[labeled_indices] = yp[labeled_indices]
```

```python
from sklearn.semi_supervised import SelfTrainingClassifier

base = LogisticRegression(max_iter=2000)
auto = SelfTrainingClassifier(base, threshold=0.9).fit(Xp, y_partial)
alone = LogisticRegression(max_iter=2000).fit(Xp[labeled_indices], yp[labeled_indices])
print("self-training:", round(auto.score(Xt, yt), 3), "| supervised alone:", round(alone.score(Xt, yt), 3))
```
<!--output-->
```text
self-training: 0.831 | supervised alone: 0.831
```

On this draw of 50 labels, self-training does **exactly as well** as the supervised model alone (0.831 on both sides): it brought nothing. A single draw proves nothing, one way or the other. Let us measure over 10 draws, varying the threshold. For each threshold, we also give **how many** pseudo-labels were added and **what share was correct** (we know it, because we hid the true labels without losing them).

```python hide
rows = []
for threshold in (0.6, 0.8, 0.9, 0.95, 0.99):
    acc, nb, prec = [], [], []
    for s in range(10):
        rng = np.random.default_rng(100 + s)
        idx = rng.choice(len(Xp), 50, replace=False)
        y_part = np.full(len(Xp), -1)
        y_part[idx] = yp[idx]
        st = SelfTrainingClassifier(LogisticRegression(max_iter=2000), threshold=threshold).fit(Xp, y_part)
        pseudo = st.labeled_iter_ > 0
        acc.append(st.score(Xt, yt)); nb.append(pseudo.sum())
        prec.append((st.transduction_[pseudo] == yp[pseudo]).mean() if pseudo.sum() else np.nan)
    rows.append((threshold, np.mean(acc), np.mean(nb), np.nanmean(prec) if not np.all(np.isnan(prec)) else np.nan))
sup50 = curve[2].mean()                      # supervised alone with 50 labels (8.1.5)
tab = pd.DataFrame(rows, columns=["threshold", "test accuracy", "pseudo-labels added", "share correct"]).round(3)
print(tab.to_string(index=False))
print("supervised alone, 50 labels:", round(sup50, 3))
```
<!--output-->
```text
 threshold  test accuracy  pseudo-labels added  share correct
      0.60          0.759               1216.5          0.783
      0.80          0.593                888.4          0.734
      0.90          0.706                175.6          0.912
      0.95          0.781                  2.4          1.000
      0.99          0.782                  0.0            NaN
supervised alone, 50 labels: 0.782
```

| Threshold $\tau$ | Accuracy on the test set | Pseudo-labels added (mean) | Share of pseudo-labels that are correct |
|---:|---:|---:|---:|
| 0.60 | 0.759 | 1,216 | 0.783 |
| 0.80 | 0.593 | 888 | 0.734 |
| 0.90 | 0.706 | 176 | 0.912 |
| 0.95 | 0.781 | 2 | 1.000 |
| 0.99 | 0.782 | 0 | (none) |

The supervised model alone, with the same 50 labels, reaches **0.782**. No threshold does **better**. The two extremes are instructive:

- at $\tau=0.99$ and $\tau=0.95$, the model is never sure enough of itself: almost no pseudo-label is added, and the result is that of the supervised model alone (**0.78**);
- at $\tau=0.6$ or $0.8$, the model adds **hundreds** of pseudo-labels, of which **about a fifth to a quarter are wrong** (0.78 and 0.73 correct): it learns from its own errors.

The intermediate threshold of 0.90 is the most deceptive: 91% of the 176 pseudo-labels are correct, but the wrong ones are **wrong with confidence**, and the final accuracy still drops to 0.71.

### 8.2.2 Why self-training can fool itself

What we have just seen is not an accident of tuning: it is the **confirmation bias** of the method. Three mechanisms add up.

1. **Confidence is not a probability of being right.** Trained on 50 images, our logistic model starts out rather cautious: on the test set, it announces a confidence of 52% on average, and it is right 78% of the time. But once retrained on hundreds of its own predictions, it becomes **too sure of itself**: with $\tau=0.8$, on the images where the final model announces more than 0.9 (0.97 on average), it is wrong one time in four. A threshold of 0.9 on a badly calibrated probability (section 5.2) is not a threshold of 90% success.
2. **The error becomes data.** A wrong pseudo-label enters the training set with the same weight as a true label. In the next round, the model adapts to it, and becomes *more* sure of itself on neighboring points: the error is **reinforced** instead of being corrected.
3. **The class that is already in the majority spreads.** Let us go back to the imbalanced set of labels of 8.1.4 (39% of "0" among the labels, against 10% in the population) and look at the classes of the pseudo-labels that are added.

```python hide
pred0, true0, n_pseudo = [], [], []
w = np.array([6] + [1] * 9, float)
for s in range(10):
    rng = np.random.default_rng(300 + s)
    idx = rng.choice(len(yp), 50, replace=False, p=w[yp] / w[yp].sum())
    y_part = np.full(len(yp), -1)
    y_part[idx] = yp[idx]
    st = SelfTrainingClassifier(LogisticRegression(max_iter=2000), threshold=0.9).fit(Xp, y_part)
    ps = st.labeled_iter_ > 0
    n_pseudo.append(ps.sum()); pred0.append((st.transduction_[ps] == 0).mean()); true0.append((yp[ps] == 0).mean())
print("pseudo-labels added (mean):", round(np.mean(n_pseudo)))
print('share predicted "0" among them:', round(np.nanmean(pred0), 3), '| share truly "0":', round(np.nanmean(true0), 3), '| share of "0" in the population:', round((yp == 0).mean(), 3))

# mechanism 1: announced confidence and actual accuracy on the test set, before and after self-training (threshold 0.8)
trust = {"before": [], "after": []}
for s in range(10):
    idx = np.random.default_rng(100 + s).choice(len(Xp), 50, replace=False)
    y_part = np.full(len(Xp), -1)
    y_part[idx] = yp[idx]
    m0 = LogisticRegression(max_iter=2000).fit(Xp[idx], yp[idx])
    m1 = SelfTrainingClassifier(LogisticRegression(max_iter=2000), threshold=0.8).fit(Xp, y_part)
    for when, m in (("before", m0), ("after", m1)):
        trust[when] += list(zip(m.predict_proba(Xt).max(axis=1), m.predict(Xt) == yt))
for when, v in trust.items():
    v = np.array(v, float); sure = v[:, 0] >= 0.9
    print(f"{when} self-training: mean confidence {v[:, 0].mean():.3f}, accuracy {v[:, 1].mean():.3f} | confidence >= 0.9: mean {v[sure, 0].mean():.3f}, accuracy {v[sure, 1].mean():.3f}")
```
<!--output-->
```text
pseudo-labels added (mean): 150
share predicted "0" among them: 0.875 | share truly "0": 0.85 | share of "0" in the population: 0.099
before self-training: mean confidence 0.523, accuracy 0.782 | confidence >= 0.9: mean 0.916, accuracy 1.000
after self-training: mean confidence 0.832, accuracy 0.593 | confidence >= 0.9: mean 0.974, accuracy 0.750
```

On average, **88%** of the pseudo-labels added are "0"s (and 85% of these points really are 0s: the model does not make many mistakes on them), whereas "0"s make up only 10% of the images. The points the model considers safe are, by very far, those of the class it has seen the most: it adds them in bulk to its training set, the initial imbalance **gets worse** (this is the most plausible explanation, which we have not isolated with a dedicated experiment), and accuracy falls to 0.65 (section 8.1.4).

> ⚠️ **When self-training can work.** It has its good cases: when the initial model is already **good** (around 90% accuracy) and the clusters are well separated, adding its easy cases widens the base a little without polluting it. But that is exactly the case where you *least* need semi-supervised learning. With very few labels and a mediocre model, it is at its most dangerous.

Some usual safeguards: a **high** threshold; a **calibrated** probability (section 5.2); adding pseudo-labels **class by class**, in proportion to their expected frequency, rather than with a global threshold; never evaluating yourself on the pseudo-labels; and above all **comparing with the supervised model alone on the same labels**.

### 8.2.3 Co-training

**Co-training** is a variant that limits confirmation bias by having **two** models help each other. We assume that each observation has **two "views"** $x=(x^{(1)},x^{(2)})$, that is, two sets of features, and that:

1. **each view is sufficient** to predict the class (each carries enough information for a decent model);
2. the two views are **independent given the class**.

We train one model per view; each one labels the unlabeled points it is most sure of, and **these pseudo-labels are used to train the other**. The idea is that an error of the first model is, by independence, an "ordinary" case for the second, which can correct it.

The classic example is a web page, described by its **text** and by the **links that point to it**. For the shop, we could imagine describing a customer by their **purchasing behavior** on one side and by their **declared profile** (age, city) on the other, if each were enough to predict an attribute.

The conditions are **demanding** and rarely met. On our handwritten digits, we can try taking as views the **top half** and the **bottom half** of the image: neither half is sufficient on its own, and they are strongly dependent (they describe the same pen stroke). The workbook offers this attempt (application 8.4); it ends in an **instructive failure**, much worse than the supervised model alone. This is the lesson to remember: a method whose assumptions do not hold is not "a little less effective", it can be downright harmful.

### 8.2.4 Propagating labels along a graph

Let us change our point of view. Instead of a model that learns from its own predictions, let us build a **similarity graph** between *all* the points (labeled or not) and let the labels **spread** from neighbor to neighbor, like ink in a network of channels.

**The graph.** Each observation is a **node**. We connect two nodes that are close: for example, each point to its $k$ nearest neighbors. We obtain a matrix of **weights** $W$ ($W_{ij}>0$ if $i$ and $j$ are neighbors, 0 otherwise, $W$ symmetric), the **degrees** $d_i=\sum_jW_{ij}$, and the normalized matrix
$$S=D^{-1/2}\,W\,D^{-1/2},\qquad S_{ij}=\frac{W_{ij}}{\sqrt{d_i\,d_j}}.$$

**The spreading.** Let $Y$ be the label matrix ($n\times c$): row $i$ is the indicator vector of the class if $i$ is labeled, and zero otherwise. We start from $F^{(0)}=Y$ and repeat
$$F^{(t+1)}=\alpha\,S\,F^{(t)}+(1-\alpha)\,Y,\qquad \alpha\in(0,1).$$
In each round, each node receives a weighted sum of its neighbors' scores (the term $\alpha SF$), while keeping a share $(1-\alpha)$ of its original label (which prevents the known labels from being diluted). At the end, each node receives the class with the **highest score**: $\hat y_i=\arg\max_c F_{ic}$. This is the **propagation** algorithm (more precisely, *label spreading*) of Zhou et al.

> 📐 **Why it converges, and to what.** The key point is that the eigenvalues of $S$ lie in $[-1,1]$. Indeed, $S=D^{-1/2}WD^{-1/2}$ is **similar** to $P=D^{-1}W$ (since $S=D^{1/2}PD^{-1/2}$), and $P$ is a **stochastic** matrix (its rows are nonnegative and sum to 1), whose eigenvalues have modulus at most 1. The spectral radius of $\alpha S$ is therefore at most $\alpha<1$. Unrolling the recurrence:
> $$F^{(t)}=(\alpha S)^tY+(1-\alpha)\sum_{s=0}^{t-1}(\alpha S)^sY\ \xrightarrow[t\to\infty]{}\ F^*=(1-\alpha)\,(I-\alpha S)^{-1}\,Y,$$
> because $(\alpha S)^t\to0$ and the Neumann series $\sum_s(\alpha S)^s$ converges to $(I-\alpha S)^{-1}$. **So there is no need to iterate**: solving one linear system is enough.
>
> **What is being minimized.** $F^*$ is the unique minimizer of
> $$J(F)=\tfrac12\sum_{i,j}W_{ij}\Bigl\|\tfrac{F_i}{\sqrt{d_i}}-\tfrac{F_j}{\sqrt{d_j}}\Bigr\|^2+\mu\,\|F-Y\|_F^2,\qquad \mu=\tfrac{1-\alpha}{\alpha}.$$
> The first term is a **smoothness** term: it is small when two close nodes have close scores (this is the smoothness assumption of 8.1.3). The second is a **fidelity** term: it asks us not to stray too far from the known labels. Expanding, the first term equals $\operatorname{tr}\bigl(F^\top(I-S)F\bigr)$, and setting the gradient to zero gives $(I-S)F+\mu(F-Y)=0$, that is, $F=\frac{\mu}{1+\mu}\bigl(I-\frac{1}{1+\mu}S\bigr)^{-1}Y$, which is exactly $F^*$ with $\alpha=1/(1+\mu)$.

**Worked by hand: six nodes.** Two triangles connected by a single edge: nodes $1,2,3$ on one side, $4,5,6$ on the other, and the edge $3$–$4$ in the middle. Node 1 is labeled **A**, node 6 is labeled **B**, the other four are not labeled. The degrees are $d=(2,2,3,3,2,2)$. The normalized weights we need are

$$S_{12}=\frac1{\sqrt{2\cdot2}}=0.5,\qquad S_{13}=S_{23}=\frac1{\sqrt{2\cdot3}}\approx0.408,\qquad S_{34}=\frac1{\sqrt{3\cdot3}}=\tfrac13,$$

and symmetrically on the other side ($S_{56}=0.5$, $S_{45}=S_{46}\approx0.408$). Take $\alpha=0.5$. Let us compute the first round for the column of class A, starting from $F^{(0)}_A=(1,0,0,0,0,0)$:

- node 1: $0.5\cdot(S_{12}\cdot0+S_{13}\cdot0)+0.5\cdot1=0.5$;
- node 2: $0.5\cdot S_{21}\cdot1+0=0.5\cdot0.5=0.25$;
- node 3: $0.5\cdot S_{31}\cdot1=0.5\cdot0.408\approx0.204$;
- nodes 4, 5, 6: no neighbor has an A score yet: $0$.

The A score has moved from node 1 to its two neighbors, **weakened** by the distance. In the second round, it reaches node 4 (through the edge $3$–$4$), still very faintly. The two columns are computed together; letting the process converge (or solving directly for $F^*$), we get:

```python hide
W6 = np.zeros((6, 6))
for i, j in [(0, 1), (0, 2), (1, 2), (2, 3), (3, 4), (3, 5), (4, 5)]:
    W6[i, j] = W6[j, i] = 1
d6 = W6.sum(axis=1)
S6 = W6 / np.sqrt(np.outer(d6, d6))
Y6 = np.zeros((6, 2)); Y6[0, 0] = 1; Y6[5, 1] = 1
al = 0.5
F = Y6.copy()
rounds = [F.copy()]
for _ in range(3):
    F = al * S6 @ F + (1 - al) * Y6
    rounds.append(F.copy())
Fstar = (1 - al) * np.linalg.inv(np.eye(6) - al * S6) @ Y6
print("round 1, column A:", rounds[1][:, 0].round(3))
print("round 2, column A:", rounds[2][:, 0].round(3))
print("exact solution F* (A, B):")
print(np.c_[np.arange(1, 7), Fstar.round(3)])
print("classes:", np.array(list("AB"))[Fstar.argmax(axis=1)])
print("largest eigenvalue of S:", round(np.linalg.eigvalsh(S6).max(), 6))

from matplotlib.colors import to_rgb
fig, ax = plt.subplots(figsize=(7.2, 3.6))
pos = {0: (0, 1), 1: (0, -1), 2: (1.3, 0), 3: (3.0, 0), 4: (4.3, 1), 5: (4.3, -1)}
for i in range(6):
    for j in range(i + 1, 6):
        if W6[i, j]:
            ax.plot([pos[i][0], pos[j][0]], [pos[i][1], pos[j][1]], color=MUTED, lw=1.4, zorder=1)
offset = {0: (-0.35, "right"), 1: (-0.35, "right"), 2: (0, "center"), 3: (0, "center"), 4: (0.35, "left"), 5: (0.35, "left")}
for i in range(6):
    a_, b_ = Fstar[i]
    base = np.array(to_rgb(BLUE if a_ >= b_ else ORANGE))
    strength = 0.3 + 0.7 * max(a_, b_) / Fstar.max()
    ax.scatter(*pos[i], s=1500, color=tuple(strength * base + (1 - strength) * np.ones(3)), edgecolor="white", linewidth=2, zorder=2)
    ax.text(pos[i][0], pos[i][1], f"{i + 1}", ha="center", va="center", fontsize=12, color="white", fontweight="bold", zorder=3)
    dx, ha = offset[i]
    dy = -0.62 if i in (2, 3) else 0
    ax.text(pos[i][0] + dx, pos[i][1] + dy, f"A {a_:.2f}\nB {b_:.2f}", ha=ha, va="top" if i in (2, 3) else "center", fontsize=8.5, color=INK2)
ax.text(0, 1.55, "label A", ha="center", fontsize=9.5, color=BLUE)
ax.text(4.3, -1.75, "label B", ha="center", fontsize=9.5, color=ORANGE)
ax.set_xlim(-1.4, 5.6); ax.set_ylim(-2.2, 2.0); ax.axis("off")
plt.tight_layout()
style.save(fig, "ch08-graph-propagation.png")
```
<!--output-->
```text
round 1, column A: [0.5   0.25  0.204 0.    0.    0.   ]
round 2, column A: [0.604 0.167 0.153 0.034 0.    0.   ]
exact solution F* (A, B):
[[1.    0.577 0.008]
 [2.    0.177 0.008]
 [3.    0.159 0.03 ]
 [4.    0.03  0.159]
 [5.    0.008 0.177]
 [6.    0.008 0.577]]
classes: ['A' 'A' 'A' 'B' 'B' 'B']
largest eigenvalue of S: 1.0
figure: ch08-graph-propagation.png
```

| Node | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|
| A score | 0.577 | 0.177 | 0.159 | 0.030 | 0.008 | 0.008 |
| B score | 0.008 | 0.008 | 0.030 | 0.159 | 0.177 | 0.577 |
| **Class** | A | A | A | B | B | B |

![Label propagation on six nodes: two triangles connected by one edge. Only nodes 1 (class A) and 6 (class B) are labeled. The final scores (A and B) are shown next to each node; the intensity of the color follows the highest score.](figures/ch08-graph-propagation.png)

The class given to each node matches the **shape of the graph**: the three nodes of the left triangle receive A, those on the right receive B. Notice that node 3, a direct neighbor of node 4 and therefore exposed to both classes, still leans (0.159 against 0.030) toward its own triangle: the label spread **inside** the clusters much more than **between** them, because there are many links within each triangle and only one in the middle. This is exactly the cluster assumption of 8.1.3.

### 8.2.5 Propagation on handwritten digits

Now for practice. For the digits, the graph connects each image to its **7 nearest neighbors** (Euclidean distance between the 64 pixels). Here is the call, similar to the one for self-training:

```python
from sklearn.semi_supervised import LabelSpreading

prop = LabelSpreading(kernel="knn", n_neighbors=7, alpha=0.2).fit(Xp, y_partial)
print("propagation:", round(prop.score(Xt, yt), 3), "| self-training:", round(auto.score(Xt, yt), 3), "| supervised alone:", round(alone.score(Xt, yt), 3))
```
<!--output-->
```text
propagation: 0.949 | self-training: 0.831 | supervised alone: 0.831
```

On this same draw of 50 labels, propagation reaches an accuracy of **0.95**, against 0.83 for the supervised model alone and for self-training. A single draw proves nothing: here is the full learning curve, with the **same labels** for the three methods and 10 draws per budget.

```python hide
bud = [10, 20, 50, 100, 200]
cs = o.semi_curve(Xp, yp, Xt, yt, bud, seeds=10)
for name, v in cs.items():
    print(f"{name:13s}", " ".join(f"{m:.3f}±{s:.3f}" for m, s in zip(v.mean(axis=1), v.std(axis=1))))
gain = cs["spreading"] - cs["supervised"]
print("mean gain of propagation:", np.round(gain.mean(axis=1), 3), "| draws where propagation does better:", (gain > 0).sum(axis=1).tolist(), "out of 10")

fig, ax = plt.subplots(figsize=(7.6, 4.4))
for name, color, label in [("supervised", BLUE, "supervised alone"), ("self_training", RED, "self-training (threshold 0.9)"), ("spreading", AQUA, "propagation (7 neighbors)")]:
    m, s = cs[name].mean(axis=1), cs[name].std(axis=1)
    ax.fill_between(bud, m - s, m + s, color=color, alpha=0.14)
    ax.plot(bud, m, "o-", color=color, lw=2, label=label)
ax.set_xscale("log"); ax.set_xticks(bud); ax.set_xticklabels(bud)
ax.set_xlabel("number of available labels (logarithmic scale)")
ax.set_ylabel("accuracy on the test set")
ax.set_ylim(0.3, 1.0)
ax.legend(frameon=False, loc="lower right")
ax.set_title("Handwritten digits: three ways to use the same labels")
plt.tight_layout()
style.save(fig, "ch08-semi-curves.png")
```
<!--output-->
```text
supervised    0.429±0.082 0.577±0.056 0.782±0.042 0.874±0.010 0.927±0.008
self_training 0.429±0.082 0.577±0.056 0.706±0.082 0.840±0.019 0.923±0.007
spreading     0.540±0.083 0.779±0.075 0.913±0.041 0.940±0.013 0.966±0.006
mean gain of propagation: [0.111 0.202 0.131 0.066 0.039] | draws where propagation does better: [10, 10, 10, 10, 10] out of 10
figure: ch08-semi-curves.png
```

![Accuracy on the test set of handwritten digits by number of labels, for the supervised model alone, self-training and label propagation (mean and standard deviation over 10 draws, same labels for the three methods). Propagation clearly dominates at small budgets; self-training does no better than the supervised model.](figures/ch08-semi-curves.png)

| Labels | 10 | 20 | 50 | 100 | 200 |
|---|---:|---:|---:|---:|---:|
| Supervised alone | 0.429 | 0.577 | 0.782 | 0.874 | 0.927 |
| Self-training ($\tau=0.9$) | 0.429 | 0.577 | 0.706 | 0.840 | 0.923 |
| **Propagation** | **0.540** | **0.779** | **0.913** | **0.940** | **0.966** |

Four observations:

- With **20 labels**, propagation gains **20 points** of accuracy over the supervised model (0.78 against 0.58); with 50, **13 points**. This is considerable, and the gain is **largest where the supervised curve is steepest** (8.1.5).
- The gain **shrinks as the budget grows**: with 200 labels, 4 points. When labels are plentiful, the structure of the graph no longer teaches much that is new.
- Propagation does better than the supervised model in **all 10 draws, at each of the five budgets**.
- Self-training **never does better** than the supervised model: it ties at small budgets (the model is almost never sure of itself), then does worse.

**Transductive or inductive?** With 50 labels, the accuracy of propagation on the unlabeled points *of the pool* (the **transductive** use) and on the test set (the **inductive** use, through `predict`) are very close: 0.90 and 0.91 on average, respectively. For a model meant to predict new customers tomorrow, you have to plan **to propagate again** (or to replace propagation with a classifier trained on its labels): the graph exists only on the points it contains.

```python hide
trans, induc = [], []
for s in range(10):
    rng = np.random.default_rng(100 + s)
    idx = rng.choice(len(Xp), 50, replace=False)
    y_part = np.full(len(Xp), -1)
    y_part[idx] = yp[idx]
    ls = LabelSpreading(kernel="knn", n_neighbors=7, alpha=0.2, max_iter=200).fit(Xp, y_part)
    free = y_part == -1
    trans.append((ls.transduction_[free] == yp[free]).mean()); induc.append(ls.score(Xt, yt))
print("propagation, 50 labels: transductive", round(np.mean(trans), 3), "| inductive", round(np.mean(induc), 3))
print("customer columns:", Xc.shape[1], "of which", Xc.shape[1] - 15, "dummies")
```
<!--output-->
```text
propagation, 50 labels: transductive 0.897 | inductive 0.913
customer columns: 49 of which 34 dummies
```

**The settings matter, above all the number of neighbors.** With 20 labels, here is the accuracy by $k$ (number of neighbors) and $\alpha$:

```python hide-code
res_k = {}
for k in (3, 7, 15, 30, 60):
    for al_ in (0.2, 0.9):
        sc = []
        for s in range(10):
            rng = np.random.default_rng(100 + s)
            idx = rng.choice(len(Xp), 20, replace=False)
            y_part = np.full(len(Xp), -1)
            y_part[idx] = yp[idx]
            sc.append(LabelSpreading(kernel="knn", n_neighbors=k, alpha=al_, max_iter=300).fit(Xp, y_part).score(Xt, yt))
        res_k[(k, al_)] = np.mean(sc)
tab_k = pd.DataFrame({"α = 0.2": [res_k[(k, 0.2)] for k in (3, 7, 15, 30, 60)], "α = 0.9": [res_k[(k, 0.9)] for k in (3, 7, 15, 30, 60)]},
                     index=pd.Index([3, 7, 15, 30, 60], name="neighbors k")).round(3)
print(tab_k.to_string())
```
<!--output-->
```text
             α = 0.2  α = 0.9
neighbors k                  
3              0.290    0.309
7              0.779    0.780
15             0.785    0.780
30             0.775    0.754
60             0.739    0.685
```

```python hide
reached = {}
for k in (3, 7, 15):
    without = []
    for s_ in range(10):
        rng = np.random.default_rng(100 + s_)
        idx = rng.choice(len(Xp), 20, replace=False)
        y_part = np.full(len(Xp), -1)
        y_part[idx] = yp[idx]
        D = LabelSpreading(kernel="knn", n_neighbors=k, alpha=0.2, max_iter=300).fit(Xp, y_part).label_distributions_
        without.append((D.sum(axis=1)[y_part == -1] == 0).mean())
    reached[k] = np.mean(without)
print("share of unlabeled points that receive NO score (20 labels):", {k: round(v, 3) for k, v in reached.items()})
```
<!--output-->
```text
share of unlabeled points that receive NO score (20 labels): {3: np.float64(0.858), 7: np.float64(0.131), 15: np.float64(0.005)}
```

- **$k=3$ is catastrophic** (0.29). The scikit-learn graph is **directed**: each image looks only at its own $k$ neighbors (and it counts itself among them, so $k=3$ leaves two real neighbors), and a label can reach an image only if one of those neighbors has already been reached. With $k=3$ and 20 labels, **86%** of the unlabeled images receive **no score at all** (13% with $k=7$, 0.5% with $k=15$): the method has nothing left to say. (A **symmetrized** graph, where two images are connected as soon as one is a neighbor of the other, does not suffer from this defect: see application 8.3 of the workbook.)
- **From $k=7$ to $k=30$**, the result is stable and good (between 0.75 and 0.79). This is the zone where the labels reach almost all the images without mixing the classes.
- **At $k=60$**, the neighbors become too distant: links cross the boundaries between digits and accuracy falls (0.74 for $\alpha=0.2$, 0.69 for $\alpha=0.9$).
- The parameter $\alpha$ matters little as long as $k$ is reasonable.

> ⚠️ **The cost.** A graph with a Gaussian kernel on $n$ points is a dense $n\times n$ matrix: for $n=100{,}000$, that is $10^{10}$ numbers, out of reach. The **$k$-nearest-neighbor** kernel (used here) is **sparse** and scales up. As for the choice of $k$, it cannot be tuned by validation on 20 labels: we choose it on principle (a connected graph, $k$ around 7 to 15) and check it with the diagnostic of the next section.

### 8.2.6 When the graph says nothing: the customers of the shop

Propagation shines on the digits. What about the **customers of the shop**, where we want to predict churn at 90 days with very few labels? Same protocol: labels drawn in their proportions (14% churn; at least 2 positives), quality measured by the **area under the ROC curve** (AUC, section 5.1) since the classes are imbalanced.

```python hide
from sklearn.metrics import roc_auc_score
rows = []
for nl in (30, 100, 300):
    sup_t, st_t, ls_p, sup_p, cover = [], [], [], [], []
    for s in range(6):
        rng = np.random.default_rng(10 + s)
        idx = o.draw_labels(yc, nl, rng, stratified=True)
        y_part = np.full(len(Xc), -1)
        y_part[idx] = yc[idx]
        lr = LogisticRegression(max_iter=2000).fit(Xc[idx], yc[idx])
        sup_t.append(roc_auc_score(yct, lr.predict_proba(Xct)[:, 1]))
        st_t.append(roc_auc_score(yct, SelfTrainingClassifier(LogisticRegression(max_iter=2000), threshold=0.9).fit(Xc, y_part).predict_proba(Xct)[:, 1]))
        ls = LabelSpreading(kernel="knn", n_neighbors=10, alpha=0.2, max_iter=100).fit(Xc, y_part)
        D = ls.label_distributions_
        total = D.sum(axis=1)
        hit = (y_part == -1) & (total > 0)                       # unlabeled points that the labels have reached
        score = D[:, 1] / np.where(total > 0, total, 1)
        ls_p.append(roc_auc_score(yc[hit], score[hit]))
        sup_p.append(roc_auc_score(yc[hit], lr.predict_proba(Xc[hit])[:, 1]))
        cover.append(hit.sum() / (y_part == -1).sum())
    rows.append((nl, np.mean(sup_t), np.mean(st_t), np.mean(sup_p), np.mean(ls_p), np.mean(cover)))
tab_c = pd.DataFrame(rows, columns=["labels", "supervised (test)", "self-training (test)", "supervised (pool reached)", "propagation (pool reached)", "share of pool reached"]).round(3)
print(tab_c.to_string(index=False))
```
<!--output-->
```text
 labels  supervised (test)  self-training (test)  supervised (pool reached)  propagation (pool reached)  share of pool reached
     30              0.719                 0.718                      0.705                       0.510                  0.741
    100              0.734                 0.731                      0.727                       0.527                  0.956
    300              0.791                 0.792                      0.787                       0.577                  1.000
```

| Labels | Supervised (AUC, test) | Self-training (AUC, test) | Supervised (AUC, points reached) | **Propagation** (AUC, points reached) | Share of the pool reached |
|---:|---:|---:|---:|---:|---:|
| 30 | 0.719 | 0.718 | 0.705 | **0.510** | 74% |
| 100 | 0.734 | 0.731 | 0.727 | **0.527** | 96% |
| 300 | 0.791 | 0.792 | 0.787 | **0.577** | 100% |

(Propagation is evaluated on the unlabeled customers that the labels have reached, with the supervised model evaluated on these same customers for comparison: its result there is roughly the same as on the test set.)

The verdict is clear: self-training **changes nothing**, and propagation is **barely better than chance** (AUC from 0.51 to 0.58, against 0.5 for a coin toss) where the supervised model reaches 0.71 to 0.79. Why? Because the assumption of 8.1.3 is false here. A simple diagnostic shows it: **to what extent do the neighbors of a point share its label?**

```python hide
from sklearn.neighbors import NearestNeighbors
def homophily(X, y, k=7):
    idx = NearestNeighbors(n_neighbors=k + 1).fit(X).kneighbors(X, return_distance=False)[:, 1:]
    same = (y[idx] == y[:, None]).mean()
    chance = ((np.bincount(y) / len(y)) ** 2).sum()
    return same, chance, y[idx[y == 1]].mean() if y.max() == 1 else np.nan
m_di, h_di, _ = homophily(Xp, yp)
m_cu, h_cu, v_cu = homophily(Xc, yc)
print(f"digits   : {m_di:.3f} of the neighbors have the same label (by chance: {h_di:.3f})")
print(f"customers: {m_cu:.3f} of the neighbors have the same label (by chance: {h_cu:.3f}); among the churners, {v_cu:.3f} of the neighbors also churn (base rate {yc.mean():.3f})")
```
<!--output-->
```text
digits   : 0.969 of the neighbors have the same label (by chance: 0.100)
customers: 0.805 of the neighbors have the same label (by chance: 0.759); among the churners, 0.269 of the neighbors also churn (base rate 0.140)
```

| | Neighbors with the same label | Share expected by chance |
|---|---:|---:|
| **Digits** (7 neighbors) | **96.9%** | 10.0% |
| **Customers** (7 neighbors) | 80.5% | 75.9% |

On the digits, **97%** of the 7 nearest neighbors of an image show the same digit: the graph is almost perfectly "clean". On the customers, only **80.5%**, barely more than the **75.9%** we would get by choosing neighbors at random (since 86% of the customers do not churn). Among the customers who churn, only 27% of their neighbors also churn (for a base rate of 14%): the link exists, but it is weak. The distance between two customers, computed on 49 features (including 34 dummy columns for cities, channels, devices and categories) of very different natures, **does not reflect what makes customers leave**: a threshold on recency, an interaction between support tickets and returns, that is, thresholds and interactions that the trees of chapter 2 can capture, but a distance cannot. The graph connects customers who look alike *on the surface*, not customers who are alike *in their risk*.

> 💡 **A test to run before propagating.** Even with few labels, you can estimate this rate of **homophily**: among the *labeled* points that are neighbors of each other, what share has the same label? Compare it with the share expected by chance. If the two are close, do not count on propagation. Another avenue is to **first** learn a suitable representation (for example a supervised model on the available labels, then a graph built on its outputs), but this is beyond the scope of this chapter.

> ✅ **Key takeaways.**
> - **Self-training** adds the pseudo-labels the model is sure of. With few labels and a mediocre model, it confirms its own errors and **does not beat** the supervised model alone (digits, 50 labels: never better than 0.78).
> - Errors **reinforce themselves** (confirmation bias); a class already in the majority spreads. Safeguards: a high threshold, calibrated probabilities, a systematic comparison with the supervised model on the same labels.
> - **Co-training** requires two sufficient and independent views: a condition rarely met.
> - **Label propagation** spreads the labels over a similarity graph; it has a closed form, $F^*=(1-\alpha)(I-\alpha S)^{-1}Y$, and minimizes smoothness + fidelity. On the digits, **+20 points** with 20 labels; the choice of $k$ is critical (with $k=3$, most images are never reached).
> - It assumes that **neighbors are alike in their class**: on the customers (80.5% of neighbors with the same label against 75.9% by chance), it fails. **Measure homophily before propagating.**

> 📒 **Practice.** Workbook, chapter 8: applications 8.2 to 8.5, exercises 8.4 to 8.6.
