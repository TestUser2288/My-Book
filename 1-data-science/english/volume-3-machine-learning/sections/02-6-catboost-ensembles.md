## 2.6 ➕ Going further: CatBoost, stacking and blending

> 🧭 **Optional section.** Two ideas for going beyond a single model: a boosting method designed for **categorical features** (CatBoost), and the **combination** of several different models (blending, stacking). In both cases, the main danger is the same, and it is discreet: **leakage** of the target into the features.

### 2.6.1 CatBoost and the trap of target encoding

How can we feed a feature with many levels (the city, the code of a product) to a model? Dummy encoding creates as many columns as there are levels. A tempting idea: replace the level with the **mean of the target** in that level (**target encoding**). City D becomes "0.11", because 11% of the customers of City D left.

The idea is excellent, **but it leaks** if it is computed naively. The mean of City D contains the customer's own answer: for a customer whose city has only a few customers, the encoded value *is* their own label, barely diluted. The model learns "a high value means left" on the training set, where it is true by construction, then fails on new data.

To see it, let us make a feature **with no information at all**: a zone identifier with 1,500 levels, drawn at random, independent of churn. Let us encode it naively with the mean of the target, and fit a logistic model on this single column.

```python hide
from scipy.special import logit as logit_
rng = np.random.default_rng(8)
zone_tr = rng.integers(0, 1500, len(Xtr)); zone_te = rng.integers(0, 1500, len(Xte))
means = pd.Series(ytr.to_numpy()).groupby(zone_tr).mean()
enc_tr = pd.Series(zone_tr).map(means).to_numpy()
enc_te = pd.Series(zone_te).map(means).fillna(ytr.mean()).to_numpy()
naive = LogisticRegression().fit(enc_tr.reshape(-1, 1), ytr)
NUM("auc_te_naive_train", roc_auc_score(ytr, naive.predict_proba(enc_tr.reshape(-1, 1))[:, 1]))
NUM("auc_te_naive_test", roc_auc_score(yte, naive.predict_proba(enc_te.reshape(-1, 1))[:, 1]))
NUM("n_per_zone", len(Xtr) / 1500)
# "ordered" encoding: for each customer, mean over ONLY the customers who come before them in a random order (with a smoothing prior)
order = rng.permutation(len(Xtr)); s = {}; n_ = {}; prior = ytr.mean(); a = 10; enc_ord = np.zeros(len(Xtr))
for i in order:
    z = zone_tr[i]
    enc_ord[i] = (s.get(z, 0.0) + a * prior) / (n_.get(z, 0) + a)
    s[z] = s.get(z, 0.0) + ytr.iloc[i]; n_[z] = n_.get(z, 0) + 1
ord_lr = LogisticRegression().fit(enc_ord.reshape(-1, 1), ytr)
NUM("auc_ord_train", roc_auc_score(ytr, ord_lr.predict_proba(enc_ord.reshape(-1, 1))[:, 1]))
# example by hand: six customers, two cities
dem = pd.DataFrame({"city": list("AAABBB"), "y": [1, 0, 1, 0, 0, 1]})
prev = {}; vals = []
for _, r_ in dem.iterrows():
    h = prev.get(r_.city, []); vals.append((sum(h) + 0.5) / (len(h) + 1)); prev.setdefault(r_.city, []).append(r_.y)
dem["ordered_encoding"] = vals
dem["naive_encoding"] = dem.groupby("city")["y"].transform("mean")
```
<!--output-->
```text
NUM auc_te_naive_train 0.8007282244446481
NUM auc_te_naive_test 0.5049665717714521
NUM n_per_zone 6.0
NUM auc_ord_train 0.5283304753053291
```

With about 6 customers per zone, the model fitted on the naive encoding reaches an AUC of **0.801** on the training set, on a feature that contains *nothing*. On the test set, the AUC falls back to 0.505: chance. This is pure leakage: the customer's label has passed into the feature.

**CatBoost's solution: ordered encoding.** We put the customers in a **random order** and encode each customer with the mean of the target over **only the customers who come before them** in this order, with a small prior for smoothing:

$$\text{enc}_i=\frac{\sum_{j<i,\ x_j=x_i}y_j+a\,p}{\#\{j<i:\ x_j=x_i\}+a},$$

where $p$ is the overall mean of the target and $a$ the weight of the prior. So a customer's label **never** enters their own value. An example by hand: six customers from two cities, $a=1$ and $p=0.5$.

```python hide-code
print(dem.round(3).to_string(index=False))
```
<!--output-->
```text
city  y  ordered_encoding  naive_encoding
   A  1             0.500           0.667
   A  0             0.750           0.667
   A  1             0.500           0.667
   B  0             0.500           0.333
   B  0             0.250           0.333
   B  1             0.167           0.333
```

For city A, the first customer has no history: $\frac{0+0.5}{0+1}=0.5$; the second sees a single predecessor, who left ($y=1$): $\frac{1+0.5}{1+1}=0.75$; the third sees two predecessors, one who left and one who stayed: $\frac{1+0.5}{2+1}=0.5$. Naive encoding would have given $0.667$ to all the customers of city A, including those who contributed to this 0.667. On our noise feature, ordered encoding brings the training AUC down to 0.528: the model has almost nothing left to memorize, which is the right answer.

**CatBoost** (Prokhorenkova et al., 2018) turns this idea into a principle: ordered encoding of the categories, but also **ordered boosting** (a customer's pseudo-residuals are computed with a model that has not seen them), and **symmetric** trees (*oblivious trees*, the same question at every node of a level), faster and less prone to overfitting. In practice, we pass it the categorical columns as they are:

```python
from catboost import CatBoostClassifier

Xtr_cb, Xte_cb = Xtr.copy(), Xte.copy()
Xtr_cb[cat], Xte_cb[cat] = Xtr_cb[cat].fillna("missing"), Xte_cb[cat].fillna("missing")
catb = CatBoostClassifier(iterations=300, learning_rate=0.08, depth=6, cat_features=cat, random_seed=0, verbose=False, thread_count=1)
catb.fit(Xtr_cb, ytr)
print(round(roc_auc_score(yte, catb.predict_proba(Xte_cb)[:, 1]), 4))
```
<!--output-->
```text
0.9046
```

```python hide
Xtr_cb, Xte_cb = Xtr.copy(), Xte.copy()
Xtr_cb[cat], Xte_cb[cat] = Xtr_cb[cat].fillna("missing"), Xte_cb[cat].fillna("missing")
from catboost import CatBoostClassifier
catb = CatBoostClassifier(iterations=300, learning_rate=0.08, depth=6, cat_features=cat, random_seed=0, verbose=False, thread_count=1).fit(Xtr_cb, ytr)
p_cb = catb.predict_proba(Xte_cb)[:, 1]
NUM("auc_catboost", roc_auc_score(yte, p_cb)); NUM("auc_boost_ref", roc_auc_score(yte, test_p["gradient boosting"]))
```
<!--output-->
```text
NUM auc_catboost 0.9046344538705182
NUM auc_boost_ref 0.9025142780303917
```

CatBoost gets a test AUC of 0.905, to be compared with 0.903 for the boosting of section 2.4: on these data, with few categories, the two are equivalent. CatBoost shines above all when categorical features are numerous or have a very large number of levels, and its default configuration has a reputation for robustness.

### 2.6.2 Combining models: blending

The models of section 2.4 do not all make mistakes on the same customers. **Combining** their predictions can therefore do better than the best of them. The simplest method is **blending**: an **average** of the predicted probabilities, possibly weighted.

Why does it work? By the same formula as in 2.3.2: the variance of the average of predictions, $\rho\sigma^2+\frac{1-\rho}B\sigma^2$, drops markedly only if the predictions are **weakly correlated**. Averaging three almost identical models is useless; averaging three models from **different families** (a linear model, a forest, a boosting model) brings something.

One essential rule: the predictions used to **choose** the weights must not be predictions **made on the training data** of the model, which are too good to be true. We use **out-of-fold** (OOF) predictions: for each customer, the prediction of a model trained without them, by cross-validation.

```python hide
from sklearn.model_selection import cross_val_predict
bases = {
    "logistic regression": (make_pipeline(pre_lin, LogisticRegression(C=0.3, max_iter=1000)), Xtr, Xte),
    "random forest": (RandomForestClassifier(n_estimators=150, min_samples_leaf=5, max_features="sqrt", n_jobs=1, random_state=0), Xtr_o, Xte_o),
    "gradient boosting": (HistGradientBoostingClassifier(learning_rate=0.05, max_iter=300, early_stopping=True, validation_fraction=0.15, n_iter_no_change=20,
                                                          categorical_features="from_dtype", random_state=0), Xtr_c, Xte_c),
}
oof = np.column_stack([cross_val_predict(m, A, ytr, cv=cv5, method="predict_proba")[:, 1] for m, A, _ in bases.values()])
pte = np.column_stack([test_p[k] for k in bases])
cor = np.corrcoef(oof.T)
NUM("cor_lr_forest", cor[0, 1]); NUM("cor_lr_boost", cor[0, 2]); NUM("cor_forest_boost", cor[1, 2])
simple_mean = pte.mean(1)
NUM("auc_blend_3", roc_auc_score(yte, simple_mean))
NUM("auc_blend_forest_boost", roc_auc_score(yte, pte[:, 1:].mean(1)))
NUM("auc_oof_blend", roc_auc_score(ytr, oof.mean(1)))
```
<!--output-->
```text
NUM cor_lr_forest 0.8809587794627431
NUM cor_lr_boost 0.8261617428643281
NUM cor_forest_boost 0.9242796166100327
NUM auc_blend_3 0.9003508144993503
NUM auc_blend_forest_boost 0.9043351240929157
NUM auc_oof_blend 0.8901172432356369
```

The correlations between the out-of-fold predictions are 0.88 (logistic regression and forest), 0.83 (logistic regression and boosting) and 0.92 (forest and boosting). The simple average of the three models gets a test AUC of **0.900**, against 0.903 for boosting alone: **the blend is a little less good than its best member**, because the linear model, clearly weaker, dilutes the others. The average of forest + boosting only gets 0.904, slightly above. Average models of **comparable quality**, or weight them (this is what stacking does). These correlations, all high, also explain why the gain is so modest: these models are largely wrong on the same customers.

### 2.6.3 Stacking: letting a model learn how to combine

**Stacking** takes the idea further: instead of fixing the weights of the blend, we **learn** them with a **meta-model** (often a logistic regression), whose input features are the predictions of the base models. We go from "equal average" to "give boosting three times as much weight as the forest, and a small weight to the linear model". The condition for validity is that of blending, and the trap is a sly one: **the meta-model must be trained on out-of-fold predictions.**

```python
# oof: one column per base model, OUT-OF-FOLD predictions (computed above with cross_val_predict)
meta = LogisticRegression().fit(logit_(np.clip(oof, 1e-4, 1 - 1e-4)), ytr)
print(meta.coef_.round(2))
```
<!--output-->
```text
[[0.09 0.47 0.57]]
```

(`oof` was computed above: for each customer, the prediction of each base model trained **without them**, by five-fold cross-validation. The test predictions are obtained by retraining each model on the whole training set.)

```python hide
lg_ = lambda P: logit_(np.clip(P, 1e-4, 1 - 1e-4))
meta_ok = LogisticRegression().fit(lg_(oof), ytr)
NUM("auc_stack_ok", roc_auc_score(yte, meta_ok.predict_proba(lg_(pte))[:, 1]))
for k, v in zip(("lr", "forest", "boost"), meta_ok.coef_[0]): NUM(f"coef_ok_{k}", v)
# the FAULTY version: meta-model trained on predictions made on the training data themselves
ptr_insample = np.column_stack([m.fit(A, ytr).predict_proba(A)[:, 1] for m, A, _ in bases.values()])
meta_naive = LogisticRegression().fit(lg_(ptr_insample), ytr)
NUM("auc_stack_naive", roc_auc_score(yte, meta_naive.predict_proba(lg_(pte))[:, 1]))
for k, v in zip(("lr", "forest", "boost"), meta_naive.coef_[0]): NUM(f"coef_naive_{k}", v)
NUM("auc_forest_insample", roc_auc_score(ytr, ptr_insample[:, 1]))
rng = np.random.default_rng(42); yv_ = yte.to_numpy(); n_t = len(yv_); pk = meta_ok.predict_proba(lg_(pte))[:, 1]; pb = test_p["gradient boosting"]
d = [roc_auc_score(yv_[i], pk[i]) - roc_auc_score(yv_[i], pb[i]) for i in (rng.integers(0, n_t, n_t) for _ in range(400))]
NUM("stack_vs_boost_m", np.mean(d)); NUM("stack_vs_boost_lo", np.percentile(d, 2.5)); NUM("stack_vs_boost_hi", np.percentile(d, 97.5))
```
<!--output-->
```text
NUM auc_stack_ok 0.9044916965919693
NUM coef_ok_lr 0.09060248579237268
NUM coef_ok_forest 0.46522052375650286
NUM coef_ok_boost 0.567389814837675
NUM auc_stack_naive 0.8825236539600408
NUM coef_naive_lr -1.6739287868052057
NUM coef_naive_forest 5.64424169565157
NUM coef_naive_boost -0.1206757556335855
NUM auc_forest_insample 0.9855464710444675
NUM stack_vs_boost_m 0.002083321243169975
NUM stack_vs_boost_lo -0.0007968744304916119
NUM stack_vs_boost_hi 0.00487755024670674
```

The coefficients learned on out-of-fold predictions are 0.09 (logistic regression), 0.47 (forest) and 0.57 (boosting); the test AUC of the stack is **0.904**. What happens if we make the mistake and train the meta-model on the predictions that each model makes **on its own training data**? The forest, which has seen these customers, is almost perfect there (AUC 0.986 on the training set); the meta-model concludes that the forest is an oracle and gives it an enormous weight (coefficients −1.67, 5.64, −0.12). Result on the test set: 0.883 instead of 0.904. The cost of a faulty meta-model is not always spectacular, but it generally goes in the wrong direction, and it **distorts the evaluation** if the meta-model too is evaluated on data already seen.

### 2.6.4 When is it worth it?

The gain of the stack over the best single model is 0.002 of AUC here, with a 95% interval of [−0.001, 0.005] (paired bootstrap on the test set). None of these combinations brings more than a marginal gain, and this is typical: on tabular data of this size, **well-tuned boosting captures most of what there is**. In prediction competitions, where people fight for the third decimal place, stacking is systematic. In a company, each additional model is a **cost**: more code, more dependencies, more breakdowns, more difficulty explaining. The honest question is not "can we gain 0.002?" but "does this gain justify the complexity, given the decision we make with the prediction?"

> ✅ **Key takeaways.**
> - Naive **target encoding** **leaks**: the customer's label enters their own feature (on pure noise, it "learns" the label). **CatBoost** avoids this with **ordered encoding** (only the customers who come before are used).
> - **Blending** averages models; it works only if their errors are **weakly correlated**.
> - **Stacking** learns the combination with a meta-model, which must be trained on **out-of-fold** predictions, never on predictions made on the training data.
> - The gains are often slim; compare them with their **complexity cost**.

> 📒 **Practice.** Workbook, chapter 2: application 2.10 (ordered encoding and stacking without leakage), exercise 2.12 (blending and correlated errors).
