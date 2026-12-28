## 1.2 Default prediction models

The scorecard of section 1.1 is a **deliberately constrained** model: bins, additive effects, points. Today's data allow far more flexible models, such as gradient-boosted trees (Volume III, section 2.4). This section asks the question a risk committee always asks: **what do we gain by giving up the scorecard, and what do we lose?** We compare three candidates **fixed in advance** on the same test sample, we look at **why** one beats another with the help of the programmed truth, then we deal with two topics specific to credit: **calibration** and **reasons for refusal**.

### 1.2.1 Three candidates

- **"Raw" logistic regression**: the features are taken as they are (age, debt ratio… as numbers), with indicators for missing values and dummies for the categories. It is the first thing a statistician tries (Volume II, section 2.2).
- **The scorecard** of section 1.1: bins, WOE, regression, points.
- **A boosting model** (LightGBM): an ensemble of trees that learns the thresholds and the interactions by itself. We examine two versions of it, free and **monotonic** (we come back to this in 1.2.4).

All three are trained on the same 28,000 loans and measured on the same 12,000 test loans. No tuning was done while looking at the test set; the boosting parameters are those of a modest setting (300 small trees with eight leaves, a learning rate of 0.03, at least 200 loans per leaf), chosen to avoid overfitting, not to win a tenth of a point.

```python hide
from sklearn.linear_model import LogisticRegression
import lightgbm as lgb

def raw(d):
    X = d[["age", "annual_income", "job_tenure", "amount", "term_months", "debt_ratio",
           "incidents_12m", "relationship_years"]].copy()
    for k in ["annual_income", "job_tenure"]:
        X[k + "_missing"] = X[k].isna().astype(int)
    return pd.concat([X, pd.get_dummies(d[["housing", "purpose"]]).astype(int)], axis=1)

Xb_tr, Xb_te = raw(tr), raw(te)
med = Xb_tr.median(); mu_b = Xb_tr.fillna(med).mean(); sd_b = Xb_tr.fillna(med).std()
lr_raw = LogisticRegression(max_iter=3000).fit((Xb_tr.fillna(med) - mu_b) / sd_b, y_tr)
p_raw = lr_raw.predict_proba((Xb_te.fillna(med) - mu_b) / sd_b)[:, 1]
```

The constrained version of boosting requires that risk **can only increase** with the debt ratio and the number of incidents, and **only decrease** with income, job tenure and the length of the relationship, so that the shape of the model remains defensible before an auditor:

```python
constraints = {"debt_ratio": 1, "incidents_12m": 1, "annual_income": -1,
               "job_tenure": -1, "relationship_years": -1}       # +1: risk can only increase
mc = [constraints.get(c, 0) for c in Xb_tr.columns]
gbm = lgb.LGBMClassifier(n_estimators=300, learning_rate=0.03, num_leaves=8, min_child_samples=200, subsample=0.8,
                         subsample_freq=1, colsample_bytree=0.8, monotone_constraints=mc, random_state=0, verbose=-1)
gbm.fit(Xb_tr, y_tr)
```

```python hide
p_gbm = gbm.predict_proba(Xb_te)[:, 1]
gbm_free = lgb.LGBMClassifier(n_estimators=300, learning_rate=0.03, num_leaves=8, min_child_samples=200, subsample=0.8,
                              subsample_freq=1, colsample_bytree=0.8, random_state=0, verbose=-1).fit(Xb_tr, y_tr)
p_free = gbm_free.predict_proba(Xb_te)[:, 1]
r_card = -s_te                                       # to compare: a high number = a high risk
# truth: the logistic regression given the TRUE shapes (squared age, kink of the debt ratio)
def true_shapes(X):
    X = X.copy(); X["age_c2"] = (X["age"] - 47) ** 2; X["dti_kink"] = np.maximum(0, X["debt_ratio"] - 0.5); X["linc"] = np.log(X["annual_income"])
    return X
A_tr, A_te = true_shapes(Xb_tr.fillna(med)), true_shapes(Xb_te.fillna(med)); mu_a, sd_a = A_tr.mean(), A_tr.std()
lr_true = LogisticRegression(max_iter=3000).fit((A_tr - mu_a) / sd_a, y_tr)
p_true = lr_true.predict_proba((A_te - mu_a) / sd_a)[:, 1]
models = {"raw logistic": p_raw, "scorecard": r_card, "free boosting": p_free, "monotonic boosting": p_gbm, "logistic, true shapes": p_true}
res = pd.DataFrame({k: [T.auc(y_te, v), T.gini(y_te, v), T.ks(y_te, v)] + list(T.bootstrap_auc(y_te, v, 200)) for k, v in models.items()},
                   index=["AUC", "Gini", "KS", "AUC low", "AUC high"]).T
d_gl = T.bootstrap_auc_diff(y_te, r_card, p_raw, 300, 1)
d_gb = T.bootstrap_auc_diff(y_te, r_card, p_gbm, 300, 1)
```

### 1.2.2 The measured verdict

The measures are those of section 1.3 (AUC, Gini = 2·AUC − 1, KS); here, let us read them in broad strokes.

```python hide-code
print(res[["AUC", "Gini", "KS"]].round(3).to_string())
print("AUC interval (resampling, 95%):")
for k in ["raw logistic", "scorecard", "monotonic boosting"]:
    print(f"  {k:20s} [{res.loc[k, 'AUC low']:.3f}, {res.loc[k, 'AUC high']:.3f}]")
print(f"AUC scorecard - AUC raw logistic: {d_gl[0]:+.4f}  [{d_gl[1][0]:+.4f}, {d_gl[1][1]:+.4f}]")
print(f"AUC scorecard - AUC monotonic boosting: {d_gb[0]:+.4f}  [{d_gb[1][0]:+.4f}, {d_gb[1][1]:+.4f}]")
```
<!--output-->
```text
                         AUC   Gini     KS
raw logistic           0.762  0.524  0.396
scorecard              0.771  0.542  0.406
free boosting          0.772  0.545  0.407
monotonic boosting     0.774  0.547  0.409
logistic, true shapes  0.777  0.555  0.420
AUC interval (resampling, 95%):
  raw logistic         [0.741, 0.779]
  scorecard            [0.751, 0.789]
  monotonic boosting   [0.753, 0.790]
AUC scorecard - AUC raw logistic: +0.0097  [+0.0009, +0.0182]
AUC scorecard - AUC monotonic boosting: -0.0022  [-0.0089, +0.0040]
```

```python hide
print("NUM auc_raw", round(res.loc["raw logistic", "AUC"], 4)); print("NUM auc_card", round(res.loc["scorecard", "AUC"], 4))
print("NUM auc_free", round(res.loc["free boosting", "AUC"], 4)); print("NUM auc_mono", round(res.loc["monotonic boosting", "AUC"], 4))
print("NUM auc_true", round(res.loc["logistic, true shapes", "AUC"], 4))
```
<!--output-->
```text
NUM auc_raw 0.7618
NUM auc_card 0.7712
NUM auc_free 0.7725
NUM auc_mono 0.7737
NUM auc_true 0.7773
```

The table tells a clear story:

- The **scorecard** (AUC 0.771) does **better than the raw logistic regression** (0.762). The gap is small (one point of AUC), but the interval of the **paired** difference (the same applications in both calculations, Volume III, section 1.4) is entirely positive: it is not due to the luck of the test sample.
- **Boosting** (0.774 for the monotonic version, 0.772 for the free one) **does no better than the scorecard**: the difference of 0.002 is within the noise (the paired interval contains zero). Imposing monotonicity costs nothing here; it even helps a tiny bit.
- The logistic regression given the **true shapes** (we are about to see which ones) reaches 0.777: this is the **attainable ceiling** with these features and this sample, the measure of what the best possible models are worth. The scorecard is 0.6 point away from it.

> 🧪 **A result that is not a slogan.** We often read that "tree models beat logistic regression". On this dataset, **that is not the case**: the features are few, the truth is a sum of effects (simple shapes with no interaction), and 28,000 rows do not leave enough to learn fine interactions. On other data (the real dataset of section 1.3, where the effect of payment status is highly nonlinear), boosting wins clearly. **The right approach is to measure**, not to assume.

### 1.2.3 Why the scorecard beats the raw logistic regression: the shapes

Why do the bins help? Because the truth is **not linear**. The data were simulated with a risk whose effect on the log-odds is:

- **U-shaped for age**: $0.0012\,(\text{age}-47)^2$ (multiplied by 1.3 like all the effects in the dataset), which gives a higher risk among the young than among the over-65s, and a minimum around age 47;
- **kinked for the debt ratio**: 1.5 per unit of debt ratio (that is, 0.015 per percentage point), then 3 more per unit **beyond 50%**.

A raw logistic regression cannot represent a U with **a single coefficient**: it fits the best straight line, which **decreases** slowly with age: it says that the oldest are the safest, when they are in fact riskier than the 40–55 group. The scorecard, which gives each bin its own level, follows the curve:

```python hide
a_grid = np.arange(20, 76)
# effects on the log-odds of BAD (centered on the development population)
age_true = 1.3 * 0.0012 * (a_grid - 47) ** 2
bin_age = T.assign_bins(pd.Series(a_grid), "age").map(G.tables["age"]["woe"]).values
age_card = -G.beta["age"] * bin_age
c_age = lr_raw.coef_[0][list(Xb_tr.columns).index("age")] / sd_b["age"]
age_lin = c_age * a_grid
weight_age = tr["age"].value_counts().reindex(a_grid).fillna(0).values
d_grid = np.arange(0.0, 1.0, 0.01)
dti_true = 1.3 * (1.5 * d_grid + 3 * np.maximum(0, d_grid - 0.5))
dti_card = -G.beta["debt_ratio"] * T.assign_bins(pd.Series(d_grid), "debt_ratio").map(G.tables["debt_ratio"]["woe"]).values
c_dti = lr_raw.coef_[0][list(Xb_tr.columns).index("debt_ratio")] / sd_b["debt_ratio"]
dti_lin = c_dti * d_grid
weight_dti = np.histogram(tr["debt_ratio"].clip(0, 0.99), bins=np.r_[d_grid, 1.0])[0]
fig, axs = plt.subplots(1, 2, figsize=(9.4, 3.4))
for ax, g, true, card_, lin, w, title in [(axs[0], a_grid, age_true, age_card, age_lin, weight_age, "Age (years)"),
                                          (axs[1], d_grid, dti_true, dti_card, dti_lin, weight_dti, "Debt ratio")]:
    mu0 = lambda v: v - np.average(v, weights=w)
    ax.plot(g, mu0(true), color=INK, lw=2, label="programmed truth")
    ax.step(g, mu0(card_), color=BLUE, lw=1.8, where="post", label="scorecard (bins)")
    ax.plot(g, mu0(lin), color=ORANGE, lw=1.8, ls="--", label="raw logistic (straight line)")
    ax.set_xlabel(title); ax.set_ylabel("effect on the log-odds of default"); ax.legend(frameon=False, fontsize=8.5)
fig.tight_layout(); fig.savefig("figures/ch01-shapes.png", dpi=200, bbox_inches="tight"); plt.close(fig)
print("NUM c_age", round(float(c_age), 4)); print("NUM c_dti", round(float(c_dti), 3))
```
<!--output-->
```text
NUM c_age -0.0142
NUM c_dti 3.621
```

![Effect of age and of the debt ratio on the log-odds of default, centered on the population: the programmed truth (black), the scorecard that follows its shape (blue), the straight line of the raw logistic regression (dashed orange) that misses the U and the kink.](figures/ch01-shapes.png)

The orange line is the best linear approximation, and it is **wrong in the places that matter**: it underestimates the risk of the very young, the oldest and the heavily indebted, who are precisely the ones we want to spot. The scorecard follows the U of age and the kink of the debt ratio in steps. Boosting, for its part, discovers them on its own through the thresholds of its trees.

⚠️ **Do not remember "the scorecard beats logistic regression", but "shapes matter".** A logistic regression to which we add a quadratic term in age and a kink in the debt ratio (the "true shapes" row of the table) does at least as well as the scorecard, without bins. The advantage of the scorecard lies elsewhere: **it finds the shapes without our having to guess them**, handles missing values properly and stays readable.

### 1.2.4 Monotonic boosting

A free gradient-boosted tree model can produce **non-monotonic** effects where economics allows none: for example a risk that *falls* when the debt ratio goes from 55% to 60%, a mere accident of a sparse sample. For a credit model, this is a **governance** problem: we cannot explain it, and a customer could improve their score by making their application worse. Monotonicity constraints forbid every tree from reversing the direction of a feature: the score function is then **monotonic** in each constrained feature.

The code in 1.2.1 shows how it is done: a list of signs, one per column. Its cost in performance is zero here. In other situations, it can be a few thousandths of AUC; **that is the price of a defensible model**. To understand the contributions in a model of this type, the methods of Volume III (section 5.3, permutation importance, SHAP) apply without change; in credit, people often prefer **reasons for refusal** based on the scorecard (1.2.6) or on contributions by feature.

### 1.2.5 Calibrating: a probability is not a rank

A score that ranks well can announce wrong probabilities. Yet credit **uses the probabilities**: to set a price, to compute the expected loss, for regulatory capital. **Calibration** (Volume III, section 5.2) checks that a group of applications announced at 3% does produce about 3% defaults. Let us group the test applications into ten groups of equal size, by the probability the scorecard announces:

```python hide-code
pp = G.predicted_pd(te)
dec = pd.DataFrame({"announced_pd": pp, "default": y_te, "group": pd.qcut(pp, 10, labels=False) + 1})
cal = dec.groupby("group").agg(n=("default", "size"), announced=("announced_pd", "mean"), observed=("default", "mean")).round(4)
print(cal.to_string())
```
<!--output-->
```text
          n  announced  observed
group                           
1      1200     0.0094    0.0108
2      1200     0.0151    0.0167
3      1201     0.0200    0.0216
4      1199     0.0253    0.0192
5      1200     0.0314    0.0242
6      1200     0.0395    0.0500
7      1200     0.0501    0.0500
8      1200     0.0670    0.0633
9      1200     0.0995    0.1117
10     1200     0.2356    0.2292
```

```python hide
print("NUM pd_mean_te", round(float(pp.mean()), 4)); print("NUM pd_dec1_ann", float(cal.loc[1, "announced"])); print("NUM pd_dec1_obs", float(cal.loc[1, "observed"]))
print("NUM pd_dec10_ann", float(cal.loc[10, "announced"])); print("NUM pd_dec10_obs", float(cal.loc[10, "observed"]))
```
<!--output-->
```text
NUM pd_mean_te 0.0593
NUM pd_dec1_ann 0.0094
NUM pd_dec1_obs 0.0108
NUM pd_dec10_ann 0.2356
NUM pd_dec10_obs 0.2292
```

The scorecard is **well calibrated**: the mean announced probability (5.9%) is that of the observed default rate (6.0%) and, group by group, the gaps stay within two standard deviations (the tenth group announces 23.6% and observes 22.9%). This is no accident: a logistic regression **is calibrated on average by construction** on its development sample. This property is lost when the population changes (section 1.3); boosting, by contrast, is not calibrated by construction and often needs recalibration (logistic or isotonic regression on its output, Volume III, section 5.2).

### 1.2.6 Explaining a refusal: the reasons

In many jurisdictions, a declined customer is entitled to know **the main reasons** for the decision, and the lender must be able to produce them (we will come back to regulation in chapter 4; the exact right depends on the country and the period, to be checked). The scorecard answers this naturally: the **reasons for refusal** (*reason codes*) are the features on which the application **loses the most points** compared with the best possible case of each feature.

```python
def reasons(i, k=3):
    """The k features where application te.iloc[i] loses the most points, compared with the best bin of the feature."""
    loss = {}
    for v in T.FEATURES:
        rows_v = pts[pts.feature == v]
        b = T.assign_bins(te.iloc[[i]][v], v).iloc[0]
        loss[v] = rows_v.points.max() - float(rows_v[rows_v.bin == b].points.iloc[0])
    return pd.Series(loss).sort_values(ascending=False).head(k).round(1)

print(reasons(three["risky"]))
```
<!--output-->
```text
age                   30.1
relationship_years    23.4
job_tenure            22.8
dtype: float64
```

```python hide
m_ = reasons(three["risky"]); print("NUM reason1", m_.index[0], m_.iloc[0]); print("NUM reason2", m_.index[1], m_.iloc[1]); print("NUM reason3", m_.index[2], m_.iloc[2])
```
<!--output-->
```text
NUM reason1 age 30.1
NUM reason2 relationship_years 23.4
NUM reason3 job_tenure 22.8
```

For this very risky application, the three reasons are age (30 points lost compared with the best age bin), the length of the relationship (23 points) and job tenure (23 points). Notice that **a reason is not advice**: a 24-year-old customer cannot "fix" their age. The rules of some countries in fact forbid using certain features (sex, for example) in the decision; age itself is sometimes restricted. The question of **which features we are allowed to use**, and of what to do with those that act as a proxy for forbidden ones, belongs to Volume III (section 5.4, fairness) and to the local legal framework.

### 1.2.7 Choosing

The risk committee does not choose on the AUC alone. Here are the criteria that count, in the order they come up in practice:

| Criterion | Scorecard | Monotonic boosting | Free boosting |
|---|---|---|---|
| Ranking power (measured here) | 0.771 | 0.774 | 0.772 |
| Explaining a refusal | direct (points) | through contributions | through contributions |
| Guaranteed monotonicity | yes, if the bins are monotonic | yes (constraints) | no |
| Stability when the population changes | good (wide bins) | average | more fragile |
| Monitoring and validation | standard tools (PSI, tables) | standard tools + explainability | heavier |
| Handling of missing values | separate bin, readable | native | native |

In practice, many banks keep a **scorecard as the baseline model** and set it against a more flexible model, the **challenger**: if the gap in performance is small, as here, they keep the scorecard; if it is large and stable, they adopt the challenger **with its safeguards**. This is the logic of **rigorous evaluation** from Volume III: we do not bow to sophistication without having measured it, with its uncertainty.

> ✅ **Key takeaways.**
> - On our data, three candidates rank almost equally well: the **shape of the effects** matters more than the algorithm. The scorecard beats the raw logistic regression (+0.010 of AUC, positive paired interval) because the truth is not linear; it loses nothing against boosting (a gap of 0.002, within the noise).
> - The **ceiling** (the logistic regression with the true shapes) is 0.777: it places the candidates on the scale of what is attainable.
> - A credit model must be **monotonic** when economics demands it: here, monotonicity constraints cost nothing.
> - A score must be **calibrated**: the scorecard is so by construction on its own sample, not necessarily elsewhere.
> - The **reasons for refusal** can be read in the points lost; they explain, they do not prescribe.

> 📒 **Practice.** Workbook, chapter 1: application 1.3, exercises 1.4 and 1.5.
