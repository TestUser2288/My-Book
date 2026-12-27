## 2.3 Random forests

> 💡 **Intuition.** Ask a single expert to estimate the weight of an ox: they will be wrong, in one direction or the other. Ask a hundred **independent** experts and take the average: errors of opposite signs cancel out, and you land very close to the truth. A random forest is this crowd: hundreds of trees, each trained on a slightly different version of the data, whose predictions are averaged. Each tree is unstable (section 2.2.7); **the average hardly is any more**.

### 2.3.1 Bagging: averaging trees trained on bootstrap samples

The idea is called **bagging** (*bootstrap aggregating*, Breiman, 1996). To build $B$ trees, we repeat $B$ times: (1) draw a **bootstrap sample**: $n$ customers drawn **with replacement** from the training set (some customers appear several times, others never); (2) fit a deep tree on this sample. To predict, we average the $B$ predicted probabilities (or take the majority vote).

How many distinct customers does a bootstrap sample contain? A given customer is **not** drawn at a given draw with probability $1-\frac1n$, so they are **never** drawn over the $n$ draws with probability $\bigl(1-\frac1n\bigr)^n\to e^{-1}\approx0.368$. A bootstrap sample therefore contains, on average, **63.2%** of the distinct customers, and about **36.8%** of the customers are left aside. These "out-of-bag" customers will be useful in 2.3.4.

```python hide
rng = np.random.default_rng(0)
n = len(Xtr)
idx = rng.integers(0, n, n)
NUM("frac_distinct_theory", 1 - np.exp(-1)); NUM("frac_distinct_bootstrap", len(np.unique(idx)) / n)
```
<!--output-->
```text
NUM frac_distinct_theory 0.6321205588285577
NUM frac_distinct_bootstrap 0.6343333333333333
```

A check on our training set: a bootstrap sample contains 63.4% of distinct customers, for a theoretical value of 63.2%.

### 2.3.2 Why averaging reduces variance: the formula

Let $T_1,\dots,T_B$ be $B$ predictions (those of $B$ trees, at a fixed point $x$), with the same variance $\sigma^2$ and pairwise **correlation** $\rho$. Their average has variance

$$\operatorname{Var}\Bigl(\frac1B\sum_{b=1}^BT_b\Bigr)=\frac1{B^2}\Bigl[\underbrace{B\sigma^2}_{\text{variances}}+\underbrace{B(B-1)\rho\sigma^2}_{\text{covariances}}\Bigr]=\rho\,\sigma^2+\frac{1-\rho}{B}\,\sigma^2.$$

> 📐 **Reading the formula.** The second term, $\frac{1-\rho}B\sigma^2$, **vanishes as $B$ increases**: it is the part of the variance that averaging eliminates. The first, $\rho\sigma^2$, **stays**: if the trees are correlated, averaging forever does not remove their common error. Two extreme cases: if the trees were **independent** ($\rho=0$), the variance would be divided by $B$; if they were **identical** ($\rho=1$), averaging would be useless and the variance would stay at $\sigma^2$. Another point is worth noting: averaging does not change the **bias** (it is the average of the biases), which is why we average **deep** trees, with low bias and high variance.

A numerical example with $\sigma^2=1$ and $\rho=0.3$: for $B=1$ the variance is 1; for $B=10$, $0.3+0.07=0.37$; for $B=100$, $0.3+0.007=0.307$; as $B\to\infty$, $0.3$. We have eliminated almost all the "avoidable" variance with about a hundred trees, but never the 30% due to correlation.

Let us see what this gives with real trees. We draw 12 subsamples of 4,500 customers from the training set (12 different "datasets"); on each one we fit 30 bootstrap trees. For 800 customers of the test set, we measure the variance of the prediction of a single tree, then of the average of 5, 15, 30 trees, **from one dataset to another**.

```python hide
from sklearn.ensemble import RandomForestClassifier

def experiment(max_features, S=12, B=30, size=4500, seed=11):
    rng = np.random.default_rng(seed)
    test_pts = Xte_o.iloc[:800]
    P = np.zeros((S, B, len(test_pts)))
    for s in range(S):
        sub = rng.choice(len(Xtr_o), size, replace=False)
        for b in range(B):
            bt = rng.choice(sub, size, replace=True)
            t = DecisionTreeClassifier(max_depth=8, min_samples_leaf=5, max_features=max_features, random_state=int(rng.integers(1e9)))
            P[s, b] = t.fit(Xtr_o.iloc[bt], ytr.iloc[bt]).predict_proba(test_pts)[:, 1]
    return P

def summarize(P, sizes=(1, 5, 15, 30)):
    S, B, _ = P.shape
    var1 = P.reshape(S * B, -1).var(0).mean()                       # variance of one tree, across datasets and across trees
    cov = []                                                          # correlation of two trees from the same dataset
    for x in range(P.shape[2]):
        a, c = P[:, 0, x], P[:, 1, x]
        cov.append(np.cov(a, c)[0, 1])
    rho = float(np.mean(cov) / var1)
    measured = {k: float(P[:, :k, :].mean(1).var(0).mean()) for k in sizes}
    theory = {k: rho * var1 + (1 - rho) * var1 / k for k in sizes}
    return var1, rho, measured, theory

P_bag = experiment(None)
v1, rho_bag, mes_bag, th_bag = summarize(P_bag)
NUM("rho_bagging", rho_bag); NUM("var_1_tree", v1); NUM("floor_bag", rho_bag * v1)
for k in (1, 5, 15, 30):
    NUM(f"var_bag_{k}", mes_bag[k]); NUM(f"theo_bag_{k}", th_bag[k])
```
<!--output-->
```text
NUM rho_bagging 0.04571574677673051
NUM var_1_tree 0.03270941540828654
NUM floor_bag 0.0014953353520201146
NUM var_bag_1 0.030599802499028696
NUM theo_bag_1 0.03270941540828654
NUM var_bag_5 0.007094197545463007
NUM theo_bag_5 0.0077381513632734005
NUM var_bag_15 0.003401460710661984
NUM theo_bag_15 0.003576274022437876
NUM var_bag_30 0.002526354593496651
NUM theo_bag_30 0.0025358046872289955
```

```python hide-code
tab = pd.DataFrame({"trees averaged": [1, 5, 15, 30], "measured variance": [mes_bag[k] for k in (1, 5, 15, 30)], "formula ρσ² + (1−ρ)σ²/B": [th_bag[k] for k in (1, 5, 15, 30)]})
print(tab.round(5).to_string(index=False))
```
<!--output-->
```text
 trees averaged  measured variance  formula ρσ² + (1−ρ)σ²/B
              1            0.03060                  0.03271
              5            0.00709                  0.00774
             15            0.00340                  0.00358
             30            0.00253                  0.00254
```

The variance of a single tree is 0.0327; the estimated correlation between two trees from the same dataset is 0.05, which sets a floor $\rho\sigma^2\approx0.0015$. The correlation is modest in absolute terms because a large share of the variance of a deep tree comes from the randomness of the bootstrap itself, which averaging eliminates; but it is the remaining share that matters when $B$ is large. By averaging 30 trees, the measured variance falls to 0.0025, a division by about 12.9; the right-hand column shows that the formula, fed with these two estimates, recovers the measured variances (up to sampling error: only 12 datasets).

```python hide
NUM("ratio_bag", v1 / mes_bag[30])
```
<!--output-->
```text
NUM ratio_bag 12.947278063216942
```

### 2.3.3 The random forest: decorrelating the trees

Bagging has a flaw: if one feature is very predictive (recency, here), **all** the trees use it in their first split, so they look alike: $\rho$ stays high. **Random forests** (Breiman, 2001) add a simple idea: at **each split**, the tree considers only a **randomly drawn subset** of $m$ features out of $p$ (by default $m=\sqrt p$ in classification). A dominant feature is no longer available at every split; the trees are forced to explore other paths, and so to become **decorrelated**. Each individual tree is a little less good (it has fewer choices), but the average is better, because $\rho$ has gone down.

```python hide
P_rf = experiment("sqrt")
v1_rf, rho_rf, mes_rf, th_rf = summarize(P_rf)
NUM("rho_forest", rho_rf); NUM("var_1_tree_forest", v1_rf); NUM("var_forest_30", mes_rf[30]); NUM("floor_forest", rho_rf * v1_rf)
```
<!--output-->
```text
NUM rho_forest 0.03897873048352261
NUM var_1_tree_forest 0.027320359488440915
NUM var_forest_30 0.001144207674333028
NUM floor_forest 0.001064912929212888
```

In the same experiment, but with $m=\sqrt p$ features drawn at each split, the correlation between two trees goes from 0.046 to 0.039 (floor: from 0.0015 to 0.0011), and the variance of the average of 30 trees falls from 0.0025 to 0.0011, a division by more than two, although each tree taken alone has a comparable variance (0.0273 against 0.0327). Decorrelating gains more than what is lost by impoverishing each tree.

### 2.3.4 The out-of-bag error: free validation

Each tree has seen only 63.2% of the customers. For each customer $i$, we can therefore let **only the trees that never saw them** vote, about 37% of the forest: we get an **honest** prediction for this customer, as in cross-validation, but without training a single extra model. This is the **out-of-bag** (OOB) estimate. We use it to tune the hyperparameters of a forest at no cost.

```python hide
forest = RandomForestClassifier(n_estimators=300, min_samples_leaf=5, max_features="sqrt", oob_score=True, n_jobs=1, random_state=0).fit(Xtr_o, ytr)
p_forest = forest.predict_proba(Xte_o)[:, 1]
auc_oob = roc_auc_score(ytr, forest.oob_decision_function_[:, 1])
NUM("auc_oob", auc_oob); NUM("auc_forest_test", roc_auc_score(yte, p_forest)); NUM("logloss_forest", log_loss(yte, np.clip(p_forest, 1e-4, 1 - 1e-4)))
```
<!--output-->
```text
NUM auc_oob 0.8884013014935924
NUM auc_forest_test 0.8963618998322832
NUM logloss_forest 0.2606991545842332
```

```python
from sklearn.ensemble import RandomForestClassifier

forest = RandomForestClassifier(n_estimators=300, min_samples_leaf=5, max_features="sqrt",
                                oob_score=True, n_jobs=1, random_state=0)
forest.fit(Xtr_o, ytr)
print(round(roc_auc_score(yte, forest.predict_proba(Xte_o)[:, 1]), 4))
```
<!--output-->
```text
0.8964
```

A forest of 300 trees gets an AUC of **0.896** on the test set, against 0.885 for the single tree of depth 5 and 0.866 for logistic regression. The out-of-bag estimate, computed **without using the test set**, gives 0.888: it is close to the test value, with a slight pessimism (each customer is evaluated by only about 37% of the trees, that is, by a smaller sub-forest).

### 2.3.5 How many trees? Which settings?

A peculiarity of forests: **adding trees does not cause overfitting**. Performance rises and then levels off, because the error of the average converges to a limit as $B\to\infty$ (this is the law of large numbers applied to trees; the term $\rho\sigma^2$ of the formula is a floor, not a risk). So it is enough to take "enough" trees: more is only slower.

```python hide
sizes = [1, 5, 10, 25, 50, 100, 200, 300]
indiv = np.array([t.predict_proba(Xte_o.to_numpy())[:, 1] for t in forest.estimators_])
curve = [(k, roc_auc_score(yte, indiv[:k].mean(0))) for k in sizes]
NUM("auc_1_tree_forest", curve[0][1]); NUM("auc_25_trees", dict(curve)[25]); NUM("auc_300_trees", curve[-1][1])
fig, ax = plt.subplots(figsize=(6.8, 3.7))
ax.plot([k for k, _ in curve], [a for _, a in curve], color=BLUE, lw=2.2, marker="o", ms=4)
ax.set_xscale("log"); ax.set_xlabel("number of trees in the forest (log scale)"); ax.set_ylabel("AUC on the test set"); ax.set_title("Performance levels off: adding trees does not cause overfitting")
style.save(fig, "ch02-forest-n-trees.png")
# tuning max_features with the out-of-bag error
rows = []
for mf in (0.05, 0.1, 0.2, 0.4, 0.7, 1.0):
    f = RandomForestClassifier(n_estimators=120, min_samples_leaf=5, max_features=mf, oob_score=True, n_jobs=1, random_state=0).fit(Xtr_o, ytr)
    rows.append({"max_features (fraction)": mf, "OOB AUC": roc_auc_score(ytr, f.oob_decision_function_[:, 1]), "test AUC": roc_auc_score(yte, f.predict_proba(Xte_o)[:, 1])})
mf_tab = pd.DataFrame(rows)
mf_opt = mf_tab.loc[mf_tab["OOB AUC"].idxmax()]
NUM("mf_opt", mf_opt["max_features (fraction)"]); NUM("auc_oob_mf_opt", mf_opt["OOB AUC"]); NUM("auc_test_mf_opt", mf_opt["test AUC"])
NUM("auc_oob_mf_1", mf_tab["OOB AUC"].iloc[-1]); NUM("auc_oob_mf_005", mf_tab["OOB AUC"].iloc[0])
```
<!--output-->
```text
NUM auc_1_tree_forest 0.7517846962355366
NUM auc_25_trees 0.8906815416680866
NUM auc_300_trees 0.8963618998322832
figure: ch02-forest-n-trees.png
NUM mf_opt 0.7
NUM auc_oob_mf_opt 0.8854084511997171
NUM auc_test_mf_opt 0.8944802667995384
NUM auc_oob_mf_1 0.8825559115363975
NUM auc_oob_mf_005 0.8700589590996557
```

![AUC of a forest on the test set by number of trees: it rises quickly, then forms a plateau.](figures/ch02-forest-n-trees.png)

With a single tree of the forest, the AUC is 0.752; with 25 trees, 0.891; with 300, 0.896. Beyond a few dozen trees, the gain becomes marginal.

The settings that really matter lie elsewhere: the **depth** or the **minimum leaf size** (the bias-variance tradeoff of each tree), and above all `max_features`, the fraction of features examined at each split. Here is its effect, measured with the out-of-bag error (so without touching the test set):

```python hide-code
print(mf_tab.round(4).to_string(index=False))
```
<!--output-->
```text
 max_features (fraction)  OOB AUC  test AUC
                    0.05   0.8701    0.8814
                    0.10   0.8821    0.8925
                    0.20   0.8848    0.8967
                    0.40   0.8852    0.8948
                    0.70   0.8854    0.8945
                    1.00   0.8826    0.8942
```

The out-of-bag AUC is highest for a fraction of 0.70 of the features (0.885), against 0.883 when we examine them all (this is pure bagging) and 0.870 when we examine almost none. Too few features: each tree is too poor; too many: the trees look alike. The peak lies in between, and it is not very marked: of all models, forests are **the most tolerant of poor settings**.

### 2.3.6 Which features matter? Importance and its traps

A forest cannot be read like a tree, but we can ask it **which features it uses the most**. Two measures compete.

- **Impurity importance** (*mean decrease in impurity*, MDI) adds up, for each feature, the decreases in impurity over all the splits where it is used. It is free (computed during training), but it is **biased**: it favors features with **many distinct values** (a continuous feature offers many more possible thresholds, so many more opportunities to find a split that improves the training impurity *by chance*) and it is computed **on the training set**, so it also rewards what the forest has memorized.
- **Permutation importance** randomly shuffles the values of **one** feature on **unseen** data (the test set) and measures the **drop in performance**: if the model collapses, the feature matters; if nothing changes, it does not.

To see the bias, we add two **pure noise** features to the dataset: one continuous (drawn from a normal distribution), the other an "identifier" with 2,000 integer values. They contain no information about churn.

```python hide
from sklearn.inspection import permutation_importance
rb = np.random.default_rng(5)
Xtr_b, Xte_b = Xtr_o.copy(), Xte_o.copy()
for name, f in (("noise_continuous", lambda k: rb.normal(size=k)), ("noise_identifier", lambda k: rb.integers(0, 2000, k).astype(float))):
    Xtr_b[name], Xte_b[name] = f(len(Xtr_b)), f(len(Xte_b))
fb = RandomForestClassifier(n_estimators=150, min_samples_leaf=5, max_features="sqrt", n_jobs=1, random_state=0).fit(Xtr_b, ytr)
imp_mdi = pd.Series(fb.feature_importances_, index=Xtr_b.columns)
pi = permutation_importance(fb, Xte_b, yte, scoring="roc_auc", n_repeats=3, random_state=0, n_jobs=1)
imp_perm = pd.Series(pi.importances_mean, index=Xtr_b.columns)
rank_mdi = imp_mdi.rank(ascending=False); rank_perm = imp_perm.rank(ascending=False)
NUM("rank_mdi_noise_cont", rank_mdi["noise_continuous"]); NUM("rank_mdi_noise_id", rank_mdi["noise_identifier"])
NUM("mdi_noise_id", imp_mdi["noise_identifier"]); NUM("perm_noise_id", imp_perm["noise_identifier"]); NUM("perm_noise_cont", imp_perm["noise_continuous"])
NUM("n_features_with_noise", Xtr_b.shape[1])
noise = ["noise_continuous", "noise_identifier"]
shown_order = list(imp_mdi.drop(noise).sort_values(ascending=False).head(8).index) + noise          # same features, same order, in both panels
fig, axs = plt.subplots(1, 2, figsize=(10.4, 4.3), sharey=True)
for ax, series, title in ((axs[0], imp_mdi, "Impurity importance (training set)"), (axs[1], imp_perm, "Permutation importance (test set)")):
    v = series[shown_order][::-1]
    cols = [ORANGE if "noise" in k else BLUE for k in v.index]
    ax.barh(range(len(v)), v.values, color=cols); ax.set_yticks(range(len(v))); ax.set_yticklabels(v.index, fontsize=8.5); ax.set_title(title, fontsize=10.5)
axs[0].set_xlabel("share of the decrease in impurity"); axs[1].set_xlabel("drop in AUC when the feature is shuffled")
style.save(fig, "ch02-forest-importances.png")
```
<!--output-->
```text
NUM rank_mdi_noise_cont 11.0
NUM rank_mdi_noise_id 12.0
NUM mdi_noise_id 0.035808656857798875
NUM perm_noise_id 5.8023926119902626e-05
NUM perm_noise_cont -0.0005044090508728635
NUM n_features_with_noise 47
figure: ch02-forest-importances.png
```

![The eight most important features according to impurity and the two pure noise features (in orange) added to the table, with two measures of importance. Impurity importance (left) gives importance to the noise; permutation importance on the test set (right) brings it back to zero.](figures/ch02-forest-importances.png)

Among the 47 columns, impurity importance ranks the continuous noise feature **11th** and the random identifier **12th**, that is, among the first columns, ahead of features that carry real information: the identifier, with no information at all, receives an importance of 0.0358. Permutation importance gives −0.0005 and 0.0001 to the two noise features: **zero, or nearly so**, which is the right answer.

> ⚠️ **Two precautions.** (1) Never rely on impurity importance to compare features of different types (continuous against categories with few levels): prefer permutation importance, computed on test data. (2) When two features are **strongly correlated**, the forest splits the importance between them (and permutation underestimates each one, because the other "compensates"): importance says *what the model uses*, not *what causes the phenomenon*. Section 5.3 will take up interpretation more completely (Shapley values, PDP).

> ✅ **Key takeaways.**
> - **Bagging** averages deep trees trained on bootstrap samples; the variance of the average is $\rho\sigma^2+\frac{1-\rho}B\sigma^2$: it falls with $B$ but cannot go below $\rho\sigma^2$.
> - The **random forest** lowers $\rho$ by leaving only a subset of the features available at each split: the trees look less alike, the average is better.
> - The **out-of-bag error** (63.2% / 36.8% of the customers) is free validation. **Adding trees does not cause overfitting.**
> - The settings that matter: depth or leaf size, `max_features`. A forest is robust and needs little tuning.
> - **Impurity** importance is biased (features with many values); prefer **permutation** importance, measured on unseen data.

> 📒 **Practice.** Workbook, chapter 2: applications 2.4 (bagging written by hand) and 2.5 (importances and noise features), exercises 2.7 to 2.8.
