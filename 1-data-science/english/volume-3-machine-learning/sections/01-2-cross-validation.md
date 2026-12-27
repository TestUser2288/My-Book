## 1.2 Cross-validation

Setting a test set aside (section 1.1) protects us from optimism, but it is expensive: those customers take no part in training, and the grade we get depends on the **luck of the split**. When we need to **choose** between models or to tune them, we need many reliable evaluations. **Cross-validation** is the standard answer: it uses each observation sometimes for training and sometimes for validation, without ever mixing the two roles in the same evaluation.

### 1.2.1 A single split is not enough

Let us take a small sample of 2,000 customers and measure the AUC of a logistic regression on a 20% validation set (400 customers, 56 of whom left). Let us do it **200 times**, with 200 different random splits. The model, the data and the metric are the same; only the luck of the split changes.

```python hide
sub = X_tr.sample(2000, random_state=0); ysub = y_tr.loc[sub.index]
aucs = []
for s in range(200):
    a, b, ya, yb = train_test_split(sub, ysub, test_size=0.2, stratify=ysub, random_state=s)
    aucs.append(roc_auc_score(yb, logit_model().fit(a, ya).predict_proba(b)[:, 1]))
aucs = np.array(aucs)
print("200 splits: mean", aucs.mean().round(3), "| standard deviation", aucs.std().round(3), "| min", aucs.min().round(3), "| max", aucs.max().round(3), "| central 95%", np.percentile(aucs, [2.5, 97.5]).round(3), "| validation", len(yb), "of whom left", int(yb.sum()))
fig, ax = plt.subplots(figsize=(7.2, 3.4))
ax.hist(aucs, bins=22, color=BLUE, alpha=0.85, edgecolor="white")
ax.axvline(aucs.mean(), color=ORANGE, lw=2); ax.text(aucs.mean() - 0.003, ax.get_ylim()[1] * 0.92, f"mean {aucs.mean():.3f}", color=ORANGE, ha="right")
ax.set_xlabel("AUC measured on the validation set"); ax.set_ylabel("number of splits")
ax.set_title("Same model, same data: 200 different splits"); ax.grid(axis="x", visible=False)
plt.tight_layout(); plt.savefig("figures/ch01-split-variability.png", dpi=200, bbox_inches="tight"); plt.close()
```
<!--output-->
```text
200 splits: mean 0.864 | standard deviation 0.024 | min 0.788 | max 0.914 | central 95% [0.816 0.908] | validation 400 of whom left 56
```

![Distribution of the AUC of the same logistic regression over 200 different random splits of a sample of 2,000 customers.](figures/ch01-split-variability.png)

Depending on the split, the AUC ranges from **0.79 to 0.91**, with a central 95% interval of 0.82 to 0.91. Two analysts using different seeds could publish opposite conclusions about the same model and, given two models that are close, choose the one that luck favored. A single split is a **noisy** measuring instrument. With 56 churners in the validation set, this is no surprise: the measurement rests on a small number of events.

### 1.2.2 $k$-fold cross-validation

The idea: instead of one split, we make $k$ of them, **systematically**, so that each customer is used exactly once for validation.

1. We shuffle the data and cut them into $k$ parts of equal size, the **folds**.
2. For each fold $j=1,\dots,k$: we **train** the model on the other $k-1$ folds, and measure its loss on fold $j$, which was not used for training.
3. We **average** the $k$ measurements:
$$\mathrm{CV}_k=\frac1k\sum_{j=1}^k\ \frac1{|F_j|}\sum_{i\in F_j}\ell\bigl(y_i,\ \hat f^{(-j)}(x_i)\bigr),$$
where $\hat f^{(-j)}$ is the model trained **without** fold $F_j$.

```python hide
fig, ax = plt.subplots(figsize=(9.2, 2.7)); ax.axis("off"); ax.set_xlim(0, 10); ax.set_ylim(0, 5.6)
for j in range(5):
    y0 = 4.4 - j * 0.95
    for f in range(5):
        ax.add_patch(plt.Rectangle((1.4 + f * 1.4, y0), 1.35, 0.7, color=ORANGE if f == j else BLUE, alpha=0.85 if f == j else 0.3))
    ax.text(1.2, y0 + 0.35, f"round {j + 1}", ha="right", va="center", fontsize=9.5, color=INK2)
    ax.text(1.4 + j * 1.4 + 0.675, y0 + 0.35, "validation", ha="center", va="center", color="white", fontsize=8.5, fontweight="bold")
for f in range(5): ax.text(1.4 + f * 1.4 + 0.675, 5.3, f"fold {f + 1}", ha="center", fontsize=9.5, color=INK2)
plt.savefig("figures/ch01-kfold-diagram.png", dpi=200, bbox_inches="tight"); plt.close()
```

![5-fold cross-validation: in each round, one fold (orange) is used for validation and the other four (blue) for training.](figures/ch01-kfold-diagram.png)

**Worked by hand.** The extreme case $k=n$ (each observation is a fold of its own) is called **leave-one-out** cross-validation (LOO). Take three order amounts $y=(2,\ 4,\ 9)$ and a very simple "model": predict the **mean of the training data**. The error on the training data is, with $\bar y=5$: $\frac{(2-5)^2+(4-5)^2+(9-5)^2}{3}=\frac{26}{3}\approx8.67$. Now for the LOO validation:

- remove 2 and predict with the mean of (4, 9), that is, 6.5: error $-4.5$;
- remove 4 and predict with the mean of (2, 9), that is, 5.5: error $-1.5$;
- remove 9 and predict with the mean of (2, 4), that is, 3: error $6$.

The LOO squared error is $\frac{20.25+2.25+36}{3}=19.5$, **more than double** the training error (8.67). We see the optimism of section 1.1.2 at work. And there is a pretty formula here: if we remove $y_i$, the mean of the others is $\frac{n\bar y-y_i}{n-1}$, so the error is $y_i-\frac{n\bar y-y_i}{n-1}=\frac{n}{n-1}(y_i-\bar y)$; the LOO error is thus the training error multiplied by $\left(\frac n{n-1}\right)^2=2.25$, and $2.25\times8.67=19.5$. (For linear regression, there is likewise an exact formula that avoids retraining $n$ times: **PRESS**, seen in Volume II, section 1.4.)

```python hide
yv = np.array([2., 4., 9.]); loo = np.array([yv[i] - np.delete(yv, i).mean() for i in range(3)])
print("LOO errors", loo, "| LOO MSE", (loo ** 2).mean(), "| training MSE", round(((yv - yv.mean()) ** 2).mean(), 4), "| factor", (3 / 2) ** 2)
```
<!--output-->
```text
LOO errors [-4.5 -1.5  6. ] | LOO MSE 19.5 | training MSE 8.6667 | factor 2.25
```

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

```python hide
res = {k: [] for k in (2, 5, 10, 20)}; truth = []
for r in range(10):
    sb = X_tr.sample(1000, random_state=100 + r); ys = y_tr.loc[sb.index]; outside = X_tr.drop(sb.index); yh = y_tr.loc[outside.index]
    truth.append(roc_auc_score(yh, logit_model().fit(sb, ys).predict_proba(outside)[:, 1]))
    for k in res:
        res[k].append(cross_val_score(logit_model(), sb, ys, cv=StratifiedKFold(k, shuffle=True, random_state=r), scoring="roc_auc").mean())
tab = pd.DataFrame({"k": list(res), "mean AUC": [np.mean(v) for v in res.values()], "bias": [np.mean(v) - np.mean(truth) for v in res.values()], "std dev": [np.std(v) for v in res.values()]}).round(4)
print("true AUC (models trained on 1000 customers):", np.mean(truth).round(4)); print(tab.to_string(index=False))
```
<!--output-->
```text
true AUC (models trained on 1000 customers): 0.8441
 k  mean AUC    bias  std dev
 2    0.8335 -0.0106   0.0212
 5    0.8454  0.0013   0.0139
10    0.8455  0.0015   0.0145
20    0.8471  0.0030   0.0133
```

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

```python hide
rep = RepeatedStratifiedKFold(n_splits=5, n_repeats=20, random_state=0)
sc_rep = cross_val_score(logit_model(), X_tr, y_tr, cv=rep, scoring="roc_auc").reshape(20, 5)
print("repeated 5x20: standard deviation of the means across repetitions", sc_rep.mean(1).std().round(4), "| mean", sc_rep.mean().round(4))
```
<!--output-->
```text
repeated 5x20: standard deviation of the means across repetitions 0.0007 | mean 0.8606
```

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

```python hide
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error
rng = np.random.default_rng(7); T = 144; t = np.arange(T)
noise = np.zeros(T)
for i in range(1, T): noise[i] = 0.8 * noise[i - 1] + rng.normal(0, 2)
series = 100 + 0.5 * t + 8 * np.sin(2 * np.pi * t / 12) + noise
ds = pd.DataFrame({"y": series})
for l in (1, 2, 3, 12): ds[f"l{l}"] = ds.y.shift(l)
ds["month"] = t % 12; ds = ds.dropna().reset_index(drop=True)
Xs, ys = ds.drop(columns="y"), ds.y
mod = lambda: RandomForestRegressor(100, min_samples_leaf=2, random_state=0, n_jobs=1)
rmse = lambda u, v: np.sqrt(mean_squared_error(u, v))
cv_rand = -cross_val_score(mod(), Xs, ys, cv=KFold(5, shuffle=True, random_state=0), scoring="neg_root_mean_squared_error").mean()
cv_temp = -cross_val_score(mod(), Xs, ys, cv=TimeSeriesSplit(5), scoring="neg_root_mean_squared_error").mean()
n = len(ds); end = n - 24; future = rmse(ys[end:], mod().fit(Xs[:end], ys[:end]).predict(Xs[end:]))
print("RMSE: random CV", round(cv_rand, 2), "| temporal CV", round(cv_temp, 2), "| true future (last 24 months)", round(future, 2))
fig, ax = plt.subplots(1, 2, figsize=(10.5, 3.1)); 
for a_ in ax: a_.axis("off"); a_.set_xlim(0, 10); a_.set_ylim(0, 5.6)
ax[0].set_title("Random folds: the future helps predict the past", fontsize=10)
rng2 = np.random.default_rng(3); assign = rng2.integers(0, 5, 20)
for j in range(3):
    for p in range(20):
        ax[0].add_patch(plt.Rectangle((0.3 + p * 0.46, 4.2 - j * 1.3), 0.4, 0.8, color=ORANGE if assign[p] == j else BLUE, alpha=0.85 if assign[p] == j else 0.3))
    ax[0].text(0.2, 4.6 - j * 1.3, f"round {j + 1}", ha="right", fontsize=9, va="center", color=INK2)
ax[1].set_title("Temporal folds: we validate only on the future", fontsize=10)
for j, lim in enumerate([8, 12, 16]):
    for p in range(20):
        c = BLUE if p < lim else (ORANGE if p < lim + 4 else MUTED)
        ax[1].add_patch(plt.Rectangle((0.3 + p * 0.46, 4.2 - j * 1.3), 0.4, 0.8, color=c, alpha=0.85 if c == ORANGE else 0.3 if c == BLUE else 0.12))
    ax[1].text(0.2, 4.6 - j * 1.3, f"round {j + 1}", ha="right", fontsize=9, va="center", color=INK2)
ax[1].text(5, 0.1, "time →  (blue: training, orange: validation, gray: not used)", ha="center", fontsize=8.5, color=INK2)
plt.tight_layout(); plt.savefig("figures/ch01-cv-schemes.png", dpi=200, bbox_inches="tight"); plt.close()
```
<!--output-->
```text
RMSE: random CV 3.51 | temporal CV 7.31 | true future (last 24 months) 6.75
```

![Two ways of splitting a time series: random folds (left, the model sees months that come after those it has to predict) and temporal folds (right, training always comes before validation).](figures/ch01-cv-schemes.png)

**Random** cross-validation announces an error of **3.5**: it is almost twice too optimistic. **Temporal** validation announces 7.3, close to the error actually observed on the last 24 months (6.75). The reason is simple: when the months are shuffled, the model trains on months that are **neighbors** of the month to predict (the month before and the month after look alike), which it will never be able to do in production, where the future is unknown. This is **temporal leakage**.

> ⚠️ **Decision rule.** Before choosing a cross-validation scheme, ask the question: *"in production, what will be known about what surrounds me?"* If the future is not known, the validation must respect the order of time; if the rows of the same entity arrive together, they must stay together.

### 1.2.4 How far can we trust the estimate?

Cross-validation gives a **number**, not a certainty. Two sources of noise are mixed in it: the splitting (which repetition reduces) and, above all, **the sample itself**, that is, the fact that we observed these 9,000 customers and not others. The second source is the more important one, and no amount of computation can reduce it.

It is tempting to compute a standard error from the $k$ fold scores: $\hat\sigma/\sqrt k$. **This is not valid.** The $k$ models are trained on data that overlap almost entirely: the $k$ measurements are not independent, and the formula assumes that they are. A theoretical result (Bengio and Grandvalet, 2004) even shows that **there is no universal unbiased estimator** of the variance of cross-validation. Let us check numerically. We cut our 9,000 customers into 12 disjoint blocks of 750; on each one, we run a 5-fold validation. The 12 estimates are independent: their scatter is the **true** uncertainty of a cross-validation on 750 customers.

```python hide
idx = np.random.default_rng(0).permutation(len(X_tr)); est = []; naive_se = []
for k in range(12):
    ii = idx[k * 750:(k + 1) * 750]
    sc = cross_val_score(logit_model(), X_tr.iloc[ii], y_tr.iloc[ii], cv=StratifiedKFold(5, shuffle=True, random_state=0), scoring="roc_auc")
    est.append(sc.mean()); naive_se.append(sc.std(ddof=1) / np.sqrt(5))
print("12 blocks of 750: true standard deviation of the estimates", np.std(est, ddof=1).round(4), "| mean 'naive' standard error", np.mean(naive_se).round(4), "| mean of the estimates", np.mean(est).round(4))
```
<!--output-->
```text
12 blocks of 750: true standard deviation of the estimates 0.0145 | mean 'naive' standard error 0.0215 | mean of the estimates 0.8296
```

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
