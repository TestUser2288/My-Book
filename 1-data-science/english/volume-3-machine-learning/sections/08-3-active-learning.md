## 8.3 Active learning

Semi-supervised learning makes use of what we already have. **Active learning** asks the other question: *since each label has to be paid for, which ones should we buy?* Instead of having examples drawn at random labeled, we let the **model choose** the ones it has the most to learn from.

### 8.3.1 The idea and the loop

Imagine a student preparing for an exam with a teacher who is available for one hour. A passive student listens to what the teacher chooses to say. An **active** student asks questions about what they do not understand yet. In the same time, they learn faster. Active learning applies this idea to a model: it asks for the labels of the points that, it believes, will teach it the most.

There are three settings; we will work in the first, the most common:

| Setting | Principle | Example |
|---|---|---|
| **Pool-based** | we have a large unlabeled set; in each round, we choose from this set what to have labeled | the 9,000 customers whose future behavior is unknown |
| **Stream-based** | the points arrive one by one; we decide on the fly whether or not to ask for their label | transactions going by |
| **Query synthesis** | the model *invents* the point whose label it wants | rarely possible: a human must be able to label a point that does not exist |

> 📐 **The active learning loop** (pool-based, in batches of $b$ points):
> 1. Choose a small **initial set** and have it labeled; train a model $f$.
> 2. For each unlabeled point $x$, compute a **usefulness score** $u(x)$ (we will see several in 8.3.2 to 8.3.4).
> 3. Have the $b$ points with the **highest scores** labeled; add them to the labeled set.
> 4. Retrain $f$. If the budget is not spent, go back to step 2.

The whole art lies in the choice of the score $u$. For the margin strategy (8.3.2), step 2 comes down to a few lines:

```python noexec
P = model.predict_proba(X_free)                     # model probabilities on the unlabeled points
s = np.sort(P, axis=1)
margin = s[:, -1] - s[:, -2]                        # gap between the two most probable classes
to_ask = free[np.argsort(margin)[:10]]              # the 10 points on which the model hesitates the most
```

> ⚠️ **Two precautions from the start.** A model learned on *chosen* points is no longer learned on a representative sample: this has consequences for the measurement of its quality and for its probabilities (8.3.6). And at the beginning, a model that knows almost nothing does not know what would inform it: this is the cold start problem (8.3.7).

### 8.3.2 Measuring uncertainty

The most natural criterion: ask for the points on which the model **hesitates**. For a point $x$, the model gives probabilities $P(c\mid x)$ for each class $c$. There are three ways to measure hesitation:

| Criterion | Formula (large = more uncertain) | Idea |
|---|---|---|
| **Least confidence** | $1-\max_cP(c\mid x)$ | is the best class improbable? |
| **Margin** | $-\bigl(P(c_1\mid x)-P(c_2\mid x)\bigr)$, where $c_1,c_2$ are the two most probable classes | does the model hesitate **between two** classes? |
| **Entropy** | $-\sum_cP(c\mid x)\ln P(c\mid x)$ | are the probabilities **spread out** over all the classes? |

For two classes, the three criteria are **equivalent**: they rank the points in the same order (the most uncertain is the one whose probability is closest to $1/2$). With three classes or more, they can **diverge**. Here are three candidates for labeling, in a problem with three classes:

| Candidate | Probabilities | $1-\max$ | Gap between the two best | Entropy |
|---|---|---:|---:|---:|
| **a** | $(0.50,\ 0.45,\ 0.05)$ | 0.50 | **0.05** | 0.856 |
| **b** | $(0.40,\ 0.30,\ 0.30)$ | **0.60** | 0.10 | **1.089** |
| **c** | $(0.60,\ 0.20,\ 0.20)$ | 0.40 | 0.40 | 0.950 |

(For example, for candidate a: $-\bigl(0.5\ln0.5+0.45\ln0.45+0.05\ln0.05\bigr)=0.347+0.359+0.150=0.856$.) The three criteria give **three different rankings**:

- **least confidence** puts b first (its best class only has 0.40), then a, then c;
- the **margin** puts **a** first (for the model it is almost a coin toss between two classes: 0.50 against 0.45), then b, then c;
- **entropy** puts b first (probabilities very spread out), then c, then a: it judges candidate a *less* uncertain than c, because the third class is almost ruled out.

```python hide
P_cand = np.array([[0.50, 0.45, 0.05], [0.40, 0.30, 0.30], [0.60, 0.20, 0.20]])
names_c = ["a", "b", "c"]
lc = o.uncertainty_score(P_cand)
gap = np.sort(P_cand, axis=1)[:, -1] - np.sort(P_cand, axis=1)[:, -2]
ent = o.entropy_score(P_cand)
for n_, l_, e_, h_ in zip(names_c, lc, gap, ent):
    print(f"candidate {n_}: 1 - max = {l_:.2f} | gap between the two best = {e_:.2f} | entropy = {h_:.3f}")
print("ranking by least confidence:", [names_c[i] for i in np.argsort(-lc)], "| by margin:", [names_c[i] for i in np.argsort(gap)], "| by entropy:", [names_c[i] for i in np.argsort(-ent)])
for votes in [(5, 0), (4, 1), (3, 2)]:
    f = np.array(votes) / 5
    print("vote", votes, "entropy", round(float(-(f[f > 0] * np.log(f[f > 0])).sum()), 3))
```
<!--output-->
```text
candidate a: 1 - max = 0.50 | gap between the two best = 0.05 | entropy = 0.856
candidate b: 1 - max = 0.60 | gap between the two best = 0.10 | entropy = 1.089
candidate c: 1 - max = 0.40 | gap between the two best = 0.40 | entropy = 0.950
ranking by least confidence: ['b', 'a', 'c'] | by margin: ['a', 'b', 'c'] | by entropy: ['b', 'c', 'a']
vote (5, 0) entropy -0.0
vote (4, 1) entropy 0.5
vote (3, 2) entropy 0.673
```

Which one should you choose? The **margin** aims precisely at the **decision boundary**: a point with two classes tied is exactly a point that would move the boundary if we knew its true class. When there are many classes (10 digits), entropy, on the other hand, can be high simply because small probabilities are scattered over many unlikely classes, even if the model barely hesitates about the best one: part of the label we "buy" is wasted on irrelevant classes. We will compare the criteria in 8.3.5.

### 8.3.3 The committee of models

Another way to spot a useful point: **ask several models for their opinion** and see whether they disagree. This is the **committee** strategy (*query by committee*).

We build a committee of $M$ models (here $M=5$), all trained on the **current labeled set**, but made different: each one is learned on a **resample with replacement** of the labeled set (bootstrap, Volume I, section 3.3.5). Each model **votes** for a class. The **disagreement** is measured by the **vote entropy**: if $v_c$ is the share of the models that vote for class $c$, the score is $-\sum_cv_c\ln v_c$.

For a committee of five models and two classes:

| Split of the votes | Share of the votes | Vote entropy |
|---|---|---:|
| 5 to 0 | $(1,\ 0)$ | 0 |
| 4 to 1 | $(0.8,\ 0.2)$ | 0.500 |
| 3 to 2 | $(0.6,\ 0.4)$ | 0.673 |

Unanimity gives a score of zero; the most even split gives the highest. So we ask for the labels of the cases that **decide between** the models still plausible: since it reduces the number of models compatible with the data, each label is useful.

The committee has an **advantage** over the margin: it measures the uncertainty *of the model* (what it does not know, for lack of data) and not only the uncertainty *of the data* (a point that is intrinsically ambiguous, where no label will reduce the doubt). Its **cost**: $M$ trainings per round instead of one.

### 8.3.4 Density and representativeness

Uncertainty criteria have a known flaw: they can point to **outliers**. A very atypical point, far from all the other data, puzzles the model; but labeling it teaches almost nothing about the common cases, which make up most of what we want to predict.

To limit this risk, we weight uncertainty by **density**: the value of a point is its uncertainty *multiplied* by its mean similarity to the rest of the pool. A point that is both **uncertain** and **typical** is the best candidate:
$$u(x)=\underbrace{H(x)}_{\text{uncertainty}}\times\Bigl(\underbrace{\tfrac1n\sum_{x'}\operatorname{sim}(x,x')}_{\text{density}}\Bigr)^{\beta}.$$
Here, similarity is the cosine of the angle between two vectors, and $\beta=1$. Another family of criteria, which we will not compute, aims to **estimate directly the reduction in error** that each label would bring (*expected error reduction*): very expensive, because it requires retraining the model for each candidate point and each possible label.

> 💡 **Representative or informative?** **Uncertainty** looks for *informative* points (those that would move the boundary); **density** looks for *representative* points (those that resemble the bulk of the data). Neither is enough on its own. In practice we combine them, or alternate: every other round, a few points drawn at random to stay in touch with the real distribution.

### 8.3.5 Comparing the strategies

Let us compare six strategies on the **handwritten digits**, with the protocol of 8.1.5: the same initial set of 10 images drawn at random for all the strategies, 10 different draws, batches of 10 images, up to 150 labels, accuracy measured on the test set of 450 images. The model is logistic regression.

```python hide
strats = ["random", "uncertainty", "margin", "entropy", "committee", "density"]
pts = list(range(10, 151, 10))
cb = {}
for st in strats:
    R = []
    for s in range(10):
        rng = np.random.default_rng(500 + s)
        idx0 = o.draw_labels(yp, 10, rng)
        R.append(o.active_loop(Xp, yp, Xt, yt, st, idx0, 10, 150, seed=s, k=10)[:, 1])
    cb[st] = np.array(R)
for st in strats:
    m = cb[st].mean(axis=0)
    print(f"{st:12s}", " ".join(f"{m[pts.index(b)]:.3f}" for b in (30, 60, 100, 150)))
d60 = cb["margin"][:, pts.index(60)] - cb["random"][:, pts.index(60)]
print("margin - random with 60 labels: mean", round(d60.mean(), 3), "| draws where the margin wins:", int((d60 > 0).sum()), "out of 10")
for st in strats:
    m = cb[st].mean(axis=0)
    hit = [b for b, v in zip(pts, m) if v >= 0.90]
    print(st, "first budget with mean accuracy >= 0.90:", hit[0] if hit else "not reached")
print("sd with 60 labels:", {st: round(cb[st][:, pts.index(60)].std(), 3) for st in strats})

fig, ax = plt.subplots(figsize=(7.8, 4.6))
styles = {"random": (MUTED, "random", 1.8), "uncertainty": (ORANGE, "least confidence", 1.5), "margin": (BLUE, "margin", 2.4),
          "entropy": (VIOLET, "entropy", 1.5), "committee": (AQUA, "committee", 1.5), "density": (RED, "entropy × density", 1.5)}
for st in ("random", "margin"):
    m, s_ = cb[st].mean(axis=0), cb[st].std(axis=0)
    ax.fill_between(pts, m - s_, m + s_, color=styles[st][0], alpha=0.13)
for st in strats:
    c, name, lw = styles[st]
    ax.plot(pts, cb[st].mean(axis=0), "-", color=c, lw=lw, label=name)
ax.set_xlabel("number of labels asked for (in total)")
ax.set_ylabel("accuracy on the test set")
ax.set_ylim(0.3, 1.0)
ax.legend(frameon=False, loc="lower right", ncol=2)
ax.set_title("Handwritten digits: six ways to choose the images to label")
plt.tight_layout()
style.save(fig, "ch08-active-digits.png")
```
<!--output-->
```text
random       0.673 0.815 0.890 0.919
uncertainty  0.607 0.808 0.901 0.938
margin       0.744 0.886 0.928 0.950
entropy      0.576 0.755 0.864 0.917
committee    0.655 0.833 0.898 0.931
density      0.527 0.718 0.842 0.901
margin - random with 60 labels: mean 0.072 | draws where the margin wins: 10 out of 10
random first budget with mean accuracy >= 0.90: 130
uncertainty first budget with mean accuracy >= 0.90: 100
margin first budget with mean accuracy >= 0.90: 80
entropy first budget with mean accuracy >= 0.90: 140
committee first budget with mean accuracy >= 0.90: 110
density first budget with mean accuracy >= 0.90: 150
sd with 60 labels: {'random': np.float64(0.048), 'uncertainty': np.float64(0.034), 'margin': np.float64(0.014), 'entropy': np.float64(0.04), 'committee': np.float64(0.045), 'density': np.float64(0.064)}
figure: ch08-active-digits.png
```

![Accuracy on the test set of handwritten digits by number of labels asked for, for six selection strategies (mean over 10 draws; bands: standard deviation for random drawing and for the margin). The margin clearly dominates; entropy and entropy weighted by density do worse than random drawing.](figures/ch08-active-digits.png)

| Strategy | 30 labels | 60 | 100 | 150 | First budget where mean accuracy reaches 0.90 |
|---|---:|---:|---:|---:|---:|
| Random | 0.673 | 0.815 | 0.890 | 0.919 | 130 |
| Least confidence | 0.607 | 0.808 | 0.901 | 0.938 | 100 |
| **Margin** | **0.744** | **0.886** | **0.928** | **0.950** | **80** |
| Entropy | 0.576 | 0.755 | 0.864 | 0.917 | 140 |
| Committee | 0.655 | 0.833 | 0.898 | 0.931 | 110 |
| Entropy × density | 0.527 | 0.718 | 0.842 | 0.901 | 150 |

What do we read?

- **The margin is the big winner.** With 60 labels, it beats random drawing by **7 points** (0.886 against 0.815), and it does so in **all 10 draws**. It reaches an accuracy of 0.90 with **80 labels**, against **130** for random drawing: **38% fewer labels**. It is also more **consistent**: the standard deviation from one draw to the next with 60 labels is 0.014, against 0.048 for random drawing.
- **Several strategies are worse than random at the start.** With 30 labels, least confidence (0.607), entropy (0.576) and entropy weighted by density (0.527) are **below** random drawing (0.673), and so is the committee, by a little (0.655). Least confidence overtakes random at the checkpoints of 100 and 150 labels (0.901 against 0.890, then 0.938 against 0.919); entropy never overtakes it in this window (0.917 against 0.919 with 150).
- **The committee then settles in between**: a little better than random with 60 labels (0.833 against 0.815), but far from the margin, at the price of five trainings per round.
- **Density does not help here.** Entropy weighted by density is the **worst** of all. Handwritten digits have almost no outliers: the safeguard costs more than it brings. On noisy data, the verdict could be reversed.

> ⚠️ **Why can a reasonable criterion lose to random?** At the start, the model has seen only a few images of a few digits. Its "uncertainties" are those of an ignorant model: entropy over ten classes, for example, is high for *almost* any image that is not close to a known example, that is, for many very different images, without saying which would be the most instructive. This is a plausible explanation, which these experiments do not prove; what is established is the ranking, measured on the same draws. Above all, remember that **you have to measure**: no strategy is guaranteed to beat random.

### 8.3.6 The sampling bias trap

Let us move on to the **customers of the shop**, where we try to predict churn at 90 days. We start with 40 labels (drawn in proportion to the churn rate, with at least 2 churners), in batches of 20 up to 400. The model is a logistic regression; quality is measured by the AUC on a test set of 3,000 customers drawn at random.

```python hide
rng = np.random.default_rng(0)
cover_random = np.mean([len(set(yp[rng.choice(len(Xp), 10, replace=False)])) for _ in range(2000)])
acc_med, cover_med, acc_random = [], [], []
for s in range(10):
    idx = o.init_medoids(Xp, 10, seed=s)
    acc_med.append(LogisticRegression(max_iter=2000).fit(Xp[idx], yp[idx]).score(Xt, yt)); cover_med.append(len(set(yp[idx])))
    r = np.random.default_rng(500 + s); i2 = o.draw_labels(yp, 10, r)
    acc_random.append(LogisticRegression(max_iter=2000).fit(Xp[i2], yp[i2]).score(Xt, yt))
print("classes covered by 10 random labels:", round(cover_random, 2), "| by 10 medoids:", round(np.mean(cover_med), 2))
print("accuracy with 10 labels: random", round(np.mean(acc_random), 3), "| medoids", round(np.mean(acc_med), 3))
res_i = {}
for name_i in ("random", "medoids"):
    R = []
    for s in range(10):
        idx0 = o.init_medoids(Xp, 10, seed=s) if name_i == "medoids" else o.draw_labels(yp, 10, np.random.default_rng(500 + s))
        R.append(o.active_loop(Xp, yp, Xt, yt, "margin", idx0, 10, 100, seed=s, k=10)[:, 1])
    res_i[name_i] = np.array(R).mean(axis=0)
print("margin, random start:", np.round(res_i["random"][[0, 2, 5, 9]], 3), "| medoid start:", np.round(res_i["medoids"][[0, 2, 5, 9]], 3))
print("probability that a draw of 10 customers contains no churner:", round((1 - yc.mean()) ** 10, 3))
```
<!--output-->
```text
classes covered by 10 random labels: 6.54 | by 10 medoids: 9.2
accuracy with 10 labels: random 0.374 | medoids 0.713
margin, random start: [0.374 0.744 0.886 0.928] | medoid start: [0.713 0.781 0.887 0.926]
probability that a draw of 10 customers contains no churner: 0.22
```

![Left: AUC on the test set by number of labels, for four strategies on the customers of the shop (mean of 10 draws). Right: share of churners among the labeled customers; random drawing stays at the true rate of 14%, the active strategies move far away from it.](figures/ch08-active-customers.png)

Two lessons.

**1. Active learning helps, modestly.** With 400 labels, the AUC is **0.845** for least confidence and **0.843** for the committee, against **0.827** for random. To reach an AUC of 0.80, it takes **200** random labels but **140** with either of these active strategies (30% fewer). Density, here again, hardly helps (180 labels, and only 0.821 with 400).

**2. But the labeled set is no longer representative, and neither are its probabilities.** The graph on the right shows it: among the 400 customers labeled by the least confidence strategy, **38%** are churners, whereas the true rate is **14%**. This is to be expected: by asking for the "borderline" customers, we ended up with many intermediate cases. Random drawing stays faithful (14.5%). A concrete consequence for the **predicted probabilities**: the mean churn probability predicted on the test set is **0.078** for the active model, whereas the truth is **0.14**: the model **underestimates** the risk by 44%. The one trained at random gives 0.142. The ordering of the customers (the AUC) is better; the **levels** of probability are wrong.

> ⚠️ **Three rules of hygiene.**
> 1. **The test set must be drawn at random** and must *never* have been used to choose points. Evaluating an active model on actively chosen points would be doubly misleading.
> 2. **You cannot estimate a rate (of churn, of fraud, etc.) on the labeled set.** It was **chosen** to be atypical.
> 3. **If you need reliable probabilities**, you must **recalibrate** them (section 5.2) on a small labeled sample **drawn at random**.

Let us try rule 3: we have **300 more customers labeled, at random**, and we readjust the probabilities of the model with a one-variable logistic regression ("Platt scaling", section 5.2). After recalibration, the mean probability of the active model goes from **0.078 to 0.141** (the true rate is 0.14), and its **Brier score** (the mean squared error of the probabilities, section 5.1) from **0.1040 to 0.0920**. The model trained at random goes from 0.1014 to 0.0959: once recalibrated, the active model is the better of the two. But these 300 labels have a **cost**: we come back to it in 8.3.8.

### 8.3.7 The cold start

There remains the question of the **first batch**. A model without data does not know what it does not know. Two phenomena combine.

**Classes are missing.** On the digits, 10 images drawn at random cover on average only **6.5 digits out of 10**; the model simply cannot predict classes it has never seen, and its initial accuracy is only **0.37**. On the customers, the probability that a draw of 10 customers contains **no churner** is $0.86^{10}\approx0.22$: training would fail one time in five.

**A simple remedy: medoids.** We first cluster the unlabeled data with k-means (Volume II, section 3.3), then, for each cluster, we have the image **closest to its center** labeled (the *medoid*). With 10 clusters on the digits, the 10 medoids cover on average **9.2 digits** and give a starting accuracy of **0.71**, against 0.37 for 10 random labels.

```python hide
from sklearn.metrics import brier_score_loss
stc = ["random", "uncertainty", "committee", "density"]
pts_c = list(range(40, 401, 20))
cc = {}
for st in stc:
    R = []
    for s in range(10):
        rng = np.random.default_rng(700 + s)
        idx0 = o.draw_labels(yc, 40, rng, stratified=True)
        R.append(o.active_loop(Xc, yc, Xct, yct, st, idx0, 20, 400, seed=s, k=2, metric="auc"))
    cc[st] = np.array(R)                       # (10 draws, 19 budgets, 4 columns)
for st in stc:
    M = cc[st].mean(axis=0)
    print(f"{st:12s} AUC with 100/200/400:", [round(M[pts_c.index(b), 1], 3) for b in (100, 200, 400)],
          "| share of churners among the labels with 400:", round(M[-1, 2], 3), "| mean probability predicted on the test set:", round(M[-1, 3], 3))
print("true churn rate (test):", round(yct.mean(), 3))
for st in stc:
    m = cc[st][:, :, 1].mean(axis=0)
    ok = [b for b, v in zip(pts_c, m) if v >= 0.80]
    print(st, "first budget with mean AUC >= 0.80:", ok[0] if ok else "not reached")

def platt(model, X_cal, y_cal):
    cal = LogisticRegression(C=1e6).fit(model.decision_function(X_cal).reshape(-1, 1), y_cal)
    return lambda X: cal.predict_proba(model.decision_function(X).reshape(-1, 1))[:, 1]

before, after, brier_be, brier_af = {}, {}, {}, {}
for st in ("random", "uncertainty"):
    a_, b_, c_, d_ = [], [], [], []
    for s in range(10):
        rng = np.random.default_rng(700 + s)
        idx0 = o.draw_labels(yc, 40, rng, stratified=True)
        _, labeled = o.active_loop(Xc, yc, Xct, yct, st, idx0, 20, 400, seed=s, k=2, metric="auc", return_labeled=True)
        m = LogisticRegression(max_iter=1000).fit(Xc[labeled], yc[labeled])
        free = np.setdiff1d(np.arange(len(Xc)), labeled)
        cal_idx = np.random.default_rng(900 + s).choice(free, 300, replace=False)       # 300 more RANDOM labels
        f = platt(m, Xc[cal_idx], yc[cal_idx])
        p0, p1 = m.predict_proba(Xct)[:, 1], f(Xct)
        a_.append(p0.mean()); b_.append(p1.mean()); c_.append(brier_score_loss(yct, p0)); d_.append(brier_score_loss(yct, p1))
    before[st], after[st], brier_be[st], brier_af[st] = np.mean(a_), np.mean(b_), np.mean(c_), np.mean(d_)
    print(f"{st:12s} mean probability: before {before[st]:.3f} | after recalibration {after[st]:.3f}; Brier: before {brier_be[st]:.4f} | after {brier_af[st]:.4f}")

fig, axes = plt.subplots(1, 2, figsize=(10.2, 4.1))
col = {"random": MUTED, "uncertainty": ORANGE, "committee": AQUA, "density": RED}
name_c = {"random": "random", "uncertainty": "least confidence", "committee": "committee", "density": "entropy × density"}
for st in stc:
    M = cc[st].mean(axis=0)
    axes[0].plot(pts_c, M[:, 1], color=col[st], lw=2 if st != "random" else 1.8, label=name_c[st])
    axes[1].plot(pts_c, M[:, 2], color=col[st], lw=2 if st != "random" else 1.8, label=name_c[st])
axes[1].axhline(yc.mean(), color=INK2, ls="--", lw=1)
axes[1].text(250, yc.mean() - 0.009, "true rate: 14%", fontsize=9, color=INK2)
axes[0].set_xlabel("number of labels"); axes[0].set_ylabel("AUC on the test set"); axes[0].set_title("The quality of the model")
axes[1].set_xlabel("number of labels"); axes[1].set_ylabel("share of churners among labeled customers"); axes[1].set_title("The composition of the labeled set")
axes[0].legend(frameon=False, loc="lower right")
plt.tight_layout()
style.save(fig, "ch08-active-customers.png")
```
<!--output-->
```text
random       AUC with 100/200/400: [np.float64(0.775), np.float64(0.801), np.float64(0.827)] | share of churners among the labels with 400: 0.145 | mean probability predicted on the test set: 0.142
uncertainty  AUC with 100/200/400: [np.float64(0.782), np.float64(0.824), np.float64(0.845)] | share of churners among the labels with 400: 0.384 | mean probability predicted on the test set: 0.078
committee    AUC with 100/200/400: [np.float64(0.785), np.float64(0.821), np.float64(0.843)] | share of churners among the labels with 400: 0.364 | mean probability predicted on the test set: 0.087
density      AUC with 100/200/400: [np.float64(0.763), np.float64(0.806), np.float64(0.821)] | share of churners among the labels with 400: 0.331 | mean probability predicted on the test set: 0.092
true churn rate (test): 0.14
random first budget with mean AUC >= 0.80: 200
uncertainty first budget with mean AUC >= 0.80: 140
committee first budget with mean AUC >= 0.80: 140
density first budget with mean AUC >= 0.80: 180
random       mean probability: before 0.142 | after recalibration 0.145; Brier: before 0.1014 | after 0.0959
uncertainty  mean probability: before 0.078 | after recalibration 0.141; Brier: before 0.1040 | after 0.0920
figure: ch08-active-customers.png
```

But what follows is more nuanced. If we then continue with the margin strategy, the advantage of the medoids **melts away quickly**:

| Labels | 10 | 30 | 60 | 100 |
|---|---:|---:|---:|---:|
| Margin, random start | 0.374 | 0.744 | 0.886 | 0.928 |
| Margin, medoid start | 0.713 | 0.781 | 0.887 | 0.926 |

With 60 labels, the two starts are **tied**: the active strategy corrects a bad start by itself in a few rounds. The cold start therefore matters mostly when the budget is **very** small, or when a **rare class** is missing (such as the churners) that the strategy is unlikely to discover by itself: we then guarantee its presence by including, for example, a few customers already known to have left.

### 8.3.8 How much does it bring in?

Active learning is not free: it takes a system able to **retrain** and to **serve** questions to annotators who are waiting, and each round is a trip back and forth. To know whether it is worth it, we reason in **dollars**.

**Assumptions for the calculation** (invented for illustration, to be replaced with your real costs): having one digit image labeled costs **\$0.40**; having one customer labeled (by a phone call) costs **\$4**.

```python hide
m_random = cb["random"].mean(axis=0); m_margin = cb["margin"].mean(axis=0)
b_random = next(b for b, v in zip(pts, m_random) if v >= 0.90) if (m_random >= 0.90).any() else None
b_margin = next(b for b, v in zip(pts, m_margin) if v >= 0.90)
print("digits, accuracy >= 0.90: random", b_random, "| margin", b_margin)
Ma = cc["random"].mean(axis=0)[:, 1]; Mi = cc["uncertainty"].mean(axis=0)[:, 1]
ba = next((b for b, v in zip(pts_c, Ma) if v >= 0.80), None); bi = next((b for b, v in zip(pts_c, Mi) if v >= 0.80), None)
print("customers, AUC >= 0.80: random", ba, "| least confidence", bi)
print("accuracy gain per batch of 10 labels (random):", np.round(np.diff(m_random)[[2, 5, 9, 13]], 4), "at budgets", [pts[i] for i in (2, 5, 9, 13)])
print("accuracy gain per batch of 10 labels (margin):", np.round(np.diff(m_margin)[[2, 5, 9, 13]], 4))
```
<!--output-->
```text
digits, accuracy >= 0.90: random 130 | margin 80
customers, AUC >= 0.80: random 200 | least confidence 140
accuracy gain per batch of 10 labels (random): [0.0578 0.0262 0.0073 0.0049] at budgets [30, 60, 100, 140]
accuracy gain per batch of 10 labels (margin): [0.0578 0.0118 0.0056 0.0022]
```

| | Labels to reach the goal | Labeling cost |
|---|---:|---:|
| **Digits**, accuracy $\ge0.90$: random drawing | 130 | \$52 |
| **Digits**, accuracy $\ge0.90$: margin | 80 | \$32 |
| **Customers**, AUC $\ge0.80$: random drawing | 200 | \$800 |
| **Customers**, AUC $\ge0.80$: least confidence | 140 | \$560 |

The savings: **\$20** (38%) on the digits, **\$240** (30%) on the customers. But let us look at the trap of 8.3.6: if you need **calibrated probabilities**, the active model requires 300 additional random labels, that is, **\$1,200**, far more than the \$240 saved. The model trained at random is already right on average (a mean probability of 0.142). The conclusion therefore depends on the **use**:

- if you only want to **rank** the customers (call the 10% most at risk), the AUC is enough, and active learning **saves money**;
- if you want to **put a number** on the risk (compute an expected loss in dollars), the cost of recalibration can **cancel out** the gain.

**When should you stop?** The accuracy gain per label decreases: the further you go, the less an additional label brings. On the digits, here is the gain per batch of 10 labels:

| Batch | 60 → 70 | 100 → 110 | 140 → 150 |
|---|---:|---:|---:|
| Random drawing | +2.6 points | +0.7 point | +0.5 point |
| Margin | +1.2 points | +0.6 point | +0.2 point |

(The gain of the margin is smaller in absolute value because it already starts from higher up.) A simple rule: **continue as long as the expected gain is worth more than the cost**. Suppose that one more point of accuracy is worth **\$5** (an assumption): ten labels cost \$4, so we need a gain of **at least 0.8 point** per 10 labels. With the margin, at 60 labels the gain (1.2 points, or \$5.90) exceeds the cost (\$4): we continue; at 100 labels (0.6 point, or \$2.80), it does not: we stop, somewhere around **80 to 100 labels**.

> ✅ **Key takeaways.**
> - **Active learning** has the most useful points labeled: a loop of *train, score, ask, start again*. It aims for the same level with **fewer labels**.
> - **Criteria**: least confidence, **margin** (hesitation between two classes), entropy, **committee** (disagreement between models), weighting by **density** (to avoid outliers). The criteria differ as soon as there are three classes; on the digits, the **margin** clearly wins (80 labels to reach 0.90 instead of 130), while entropy and density do **worse than random**.
> - The labeled set is not a representative sample: a **random** test set, no estimation of rates on the labeled set, **recalibration** on a small random sample (mean probability 0.078 before, 0.141 after).
> - **Cold start**: 10 random labels cover 6.5 classes out of 10; **medoids** (9.2 classes) help mostly at very small budgets.
> - Reason in **dollars**: the savings on labels can be canceled out by the cost of recalibration; stop when the expected gain no longer covers the cost.

> 📒 **Practice.** Workbook, chapter 8: applications 8.6 to 8.8, exercises 8.7 to 8.12.
