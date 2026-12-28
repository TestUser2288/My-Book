# Chapter 1: Credit Risk and Scoring — exercises and applications

> 🧭 **This workbook chapter** goes with chapter 1 of the book. It contains **eight guided applications** (small studies that you redo on the volume's data) and **fourteen exercises** of increasing difficulty (⭐ calculation by hand, ⭐⭐ calculation then code, ⭐⭐⭐ a more open study), all **solved** at the end of the chapter. The data are **simulated** (generator `build/risk_data5.py`, programmed truth in its docstring), except for the real dataset `credit_default.csv` (UCI, CC0). The file is **self-contained**: a single cell reloads everything.

```python
import sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import tools_ch01 as T
import risk_data5
from sklearn.linear_model import LogisticRegression
import statsmodels.api as sm

tr, te = T.load_loans()                           # 28,000 development loans, 12,000 test loans (fixed seed)
y_tr, y_te = tr["default_12m"].values, te["default_12m"].values
print(len(tr), len(te), round(y_tr.mean(), 4), round(y_te.mean(), 4))
```
<!--output-->
```text
28000 12000 0.0597 0.0597
```

## Applications

### Application 1.1 — Building the full scorecard (section 1.1)

**Goal.** Redo the book's scorecard step by step: WOE tables, regression, points, card, score of each test application, and check the PDO property.

**Step 1: the WOE tables and the IV.** `T.woe_tables` applies the bins of `T.EDGES` (edges chosen by hand) and computes, for each feature, counts, default rates, WOE (smoothed by half an observation) and IV.

```python
tables = T.woe_tables(tr)
iv = pd.Series({v: t["iv"].sum() for v, t in tables.items()}).sort_values(ascending=False)
print(iv.round(3).to_string())
print(tables["annual_income"][["count", "default_rate", "woe", "iv"]].round(3).to_string())
```
<!--output-->
```text
debt_ratio            0.403
job_tenure            0.258
incidents_12m         0.240
annual_income         0.236
age                   0.145
amount                0.071
housing               0.054
relationship_years    0.051
term_months           0.029
purpose               0.015
                count  default_rate    woe     iv
bin                                              
1: <20000        3963         0.117 -0.731  0.105
2: 20000-26000   4594         0.072 -0.208  0.008
3: 26000-32000   4800         0.058  0.036  0.000
4: 32000-40000   5041         0.051  0.163  0.004
5: 40000-50000   4004         0.034  0.574  0.037
6: 50000+        4200         0.025  0.884  0.081
missing          1398         0.069 -0.153  0.001
```

**Step 2: the regression on the WOEs.** We predict "good" (1 − default) from the WOEs; coefficients close to 1 correspond to nearly independent features.

```python
W_tr = T.to_woe(tr, tables)
lr = LogisticRegression(max_iter=2000).fit(W_tr, 1 - y_tr)
print(pd.Series(lr.coef_[0], index=W_tr.columns).round(2).to_string())
print("intercept:", round(float(lr.intercept_[0]), 3))
```
<!--output-->
```text
age                   0.85
debt_ratio            0.72
job_tenure            0.80
annual_income         0.65
amount                0.25
term_months           0.35
incidents_12m         0.85
relationship_years    1.04
housing               1.01
purpose               0.98
intercept: 2.746
```

**Step 3: the scorecard.** The class `T.Scorecard` redoes both steps and converts to points (base of 600 for odds of 50 to 1, PDO of 20).

```python
G = T.Scorecard(tr, base=600, base_odds=50, pdo=20)
card = G.points_table()
print("factor", round(G.factor, 2), " offset", round(G.offset, 2), " rows in the card:", len(card))
print(card[card.feature.isin(["annual_income", "housing", "purpose"])].drop(columns="feature").to_string(index=False))
```
<!--output-->
```text
factor 28.85  offset 487.12  rows in the card: 50
           bin  count  default_rate    woe  points
     1: <20000   3963        0.1166 -0.731    42.9
2: 20000-26000   4594        0.0725 -0.208    52.7
3: 26000-32000   4800        0.0577  0.036    57.3
4: 32000-40000   5041        0.0512  0.163    59.7
5: 40000-50000   4004        0.0345  0.574    67.4
     6: 50000+   4200        0.0255  0.884    73.3
       missing   1398        0.0687 -0.153    53.8
          free   5700        0.0744 -0.236    49.7
         lease  11747        0.0668 -0.120    53.1
           own  10553        0.0438  0.326    66.2
          auto  11071        0.0557  0.073    58.7
      personal   9900        0.0690 -0.155    52.3
    renovation   7029        0.0528  0.130    60.3
```

**Step 4: scores and performance on the test set.** A high score signals a safe application: for the AUC, we switch to risk by changing the sign.

```python
s_te = G.score(te)
print("AUC", round(T.auc(y_te, -s_te), 4), " Gini", round(T.gini(y_te, -s_te), 4), " KS", round(T.ks(y_te, -s_te), 4))
print("score: min", round(s_te.min()), " median", round(np.median(s_te)), " max", round(s_te.max()))
```
<!--output-->
```text
AUC 0.7712  Gini 0.5425  KS 0.4058
score: min 442  median 583  max 659
```

**Step 5: checking the PDO.** If the scaling is right, the observed log-odds are an affine function of the score with slope $1/\text{factor}$: let us group the test set into twenty score bands, compute the observed log-odds (goods against bads) and run a regression.

```python
g = pd.DataFrame({"s": s_te, "y": y_te}); g["q"] = pd.qcut(g["s"], 20, labels=False)
t = g.groupby("q").agg(s=("s", "mean"), bads=("y", "sum"), n=("y", "size"))
t["log_odds"] = np.log((t["n"] - t["bads"] + 0.5) / (t["bads"] + 0.5))
slope = np.polyfit(t["s"], t["log_odds"], 1)[0]
print("observed slope", round(slope, 4), " expected slope 1/factor =", round(1 / G.factor, 4))
print("points to double the odds, observed:", round(np.log(2) / slope, 1), "(target PDO: 20)")
```
<!--output-->
```text
observed slope 0.0336  expected slope 1/factor = 0.0347
points to double the odds, observed: 20.7 (target PDO: 20)
```

*Your turn.* (a) Redo the scorecard with a base of 650 points for odds of 30 to 1 and a PDO of 40: does the performance change? (b) Remove the three features with the lowest IV: what does the AUC lose?

### Application 1.2 — Reject inference (section 1.1.7)

**Goal.** Measure the bias of a scorecard built only on accepted applicants, then test a correction by **parceling** (labels imputed to the declined), comparing it with what full observation would have given (which we have here, by construction).

**Step 1: the acceptance policy.** We decline debt ratios above 50% and customers with more than one incident.

```python
def accepted(d):
    return (d["debt_ratio"] <= 0.5) & (d["incidents_12m"] <= 1)
ok = accepted(tr)
print("share accepted:", round(ok.mean(), 3), " default rate, accepted:", round(tr.loc[ok, "default_12m"].mean(), 4),
      " default rate, declined (unknown in practice):", round(tr.loc[~ok, "default_12m"].mean(), 4))
```
<!--output-->
```text
share accepted: 0.885  default rate, accepted: 0.0449  default rate, declined (unknown in practice): 0.1738
```

**Step 2: a scorecard on accepted applicants only**, measured on all the applicants of the test set.

```python
Ga = T.Scorecard(tr[ok])
def results(G_, name):
    return {"scorecard": name, "AUC (all)": round(T.auc(y_te, -G_.score(te)), 4), "announced PD": round(float(G_.predicted_pd(te).mean()), 4)}
res = [results(T.Scorecard(tr), "all applicants (oracle)"), results(Ga, "accepted only")]
```

**Step 3: parceling.** We score the declined applicants with the scorecard of the accepted ones, we impute to them a label drawn at random with probability $\min(1,\ m\times\text{announced PD})$, where $m$ is a prudence coefficient (we test 1 and 2), then we rebuild the scorecard on accepted + labeled declined applicants.

```python
rng = np.random.default_rng(0)
p_rej = Ga.predicted_pd(tr[~ok])
for m in (1, 2):
    aug = tr.copy()
    aug.loc[~ok, "default_12m"] = (rng.random((~ok).sum()) < np.minimum(1, m * p_rej)).astype(int)
    res.append(results(T.Scorecard(aug), f"parceling, coefficient {m}"))
print(pd.DataFrame(res).to_string(index=False)); print("actual default rate of the test set:", round(y_te.mean(), 4))
```
<!--output-->
```text
               scorecard  AUC (all)  announced PD
 all applicants (oracle)     0.7712        0.0593
           accepted only     0.7156        0.0439
parceling, coefficient 1     0.7198        0.0439
parceling, coefficient 2     0.7634        0.0494
actual default rate of the test set: 0.0597
```

*Your turn.* Which value of $m$ brings the announced PD closest to the actual default rate? Why can't you choose it this way in practice?

### Application 1.3 — Three models, one verdict (section 1.2)

**Goal.** Compare the scorecard, the raw logistic regression and monotonic boosting, with uncertainty, calibration and reasons for refusal.

**Step 1: the three models** (same data, no tuning on the test set).

```python
import lightgbm as lgb
def raw(d):
    X = d[["age", "annual_income", "job_tenure", "amount", "term_months", "debt_ratio", "incidents_12m", "relationship_years"]].copy()
    for k in ["annual_income", "job_tenure"]:
        X[k + "_missing"] = X[k].isna().astype(int)
    return pd.concat([X, pd.get_dummies(d[["housing", "purpose"]]).astype(int)], axis=1)
Xb_tr, Xb_te = raw(tr), raw(te)
med = Xb_tr.median(); mu, sd = Xb_tr.fillna(med).mean(), Xb_tr.fillna(med).std()
p_lr = LogisticRegression(max_iter=3000).fit((Xb_tr.fillna(med) - mu) / sd, y_tr).predict_proba((Xb_te.fillna(med) - mu) / sd)[:, 1]
signs = {"debt_ratio": 1, "incidents_12m": 1, "annual_income": -1, "job_tenure": -1, "relationship_years": -1}
gbm = lgb.LGBMClassifier(n_estimators=300, learning_rate=0.03, num_leaves=8, min_child_samples=200, subsample=0.8, subsample_freq=1,
                         colsample_bytree=0.8, monotone_constraints=[signs.get(c, 0) for c in Xb_tr.columns], random_state=0, verbose=-1).fit(Xb_tr, y_tr)
p_gbm = gbm.predict_proba(Xb_te)[:, 1]
r_card = -T.Scorecard(tr).score(te)
print({k: round(T.auc(y_te, v), 4) for k, v in {"logistic": p_lr, "scorecard": r_card, "monotonic boosting": p_gbm}.items()})
```
<!--output-->
```text
{'logistic': 0.7618, 'scorecard': 0.7712, 'monotonic boosting': 0.7737}
```

**Step 2: separate and paired intervals.**

```python
for name, v in {"logistic": p_lr, "scorecard": r_card, "monotonic boosting": p_gbm}.items():
    print(name, np.round(T.bootstrap_auc(y_te, v, 300), 3))
for a, b, na, nb in [(r_card, p_lr, "scorecard", "logistic"), (r_card, p_gbm, "scorecard", "boosting")]:
    m_, ci = T.bootstrap_auc_diff(y_te, a, b, 300, 1)
    print(f"AUC {na} - AUC {nb}: {m_:+.4f}  [{ci[0]:+.4f}, {ci[1]:+.4f}]")
```
<!--output-->
```text
logistic [0.743 0.78 ]
scorecard [0.751 0.791]
monotonic boosting [0.754 0.791]
AUC scorecard - AUC logistic: +0.0097  [+0.0009, +0.0182]
AUC scorecard - AUC boosting: -0.0022  [-0.0089, +0.0040]
```

**Step 3: calibration by decile** (probabilities announced by boosting and by the logistic regression, against the observed default rate), and the Brier score.

```python
from sklearn.metrics import brier_score_loss
cal = pd.DataFrame({"logistic": p_lr, "boosting": p_gbm, "default": y_te})
cal["group"] = pd.qcut(cal["boosting"], 10, labels=False) + 1
print(cal.groupby("group").mean().round(4).to_string())
print({k: round(brier_score_loss(y_te, v), 5) for k, v in {"logistic": p_lr, "boosting": p_gbm}.items()})
```
<!--output-->
```text
       logistic  boosting  default
group                             
1        0.0082    0.0075   0.0092
2        0.0146    0.0130   0.0192
3        0.0205    0.0177   0.0175
4        0.0271    0.0231   0.0225
5        0.0346    0.0296   0.0258
6        0.0431    0.0379   0.0450
7        0.0554    0.0493   0.0508
8        0.0716    0.0665   0.0675
9        0.1036    0.1004   0.1000
10       0.2185    0.2523   0.2392
{'logistic': 0.05041, 'boosting': 0.04997}
```

*Your turn.* (a) Recalibrate the boosting model with a logistic regression on its output (Volume III, section 5.2) on a separate sample, and compare the Brier scores. (b) Impose monotonicity in age on the boosting model too: what happens, and why is it a mistake?

### Application 1.4 — Performance, cutoff and stability (section 1.3)

**Goal.** Choose an acceptance cutoff **by profit**, compute a PSI and see that the binomial test rejects a correct PD when defaults are correlated.

**Step 1: the profit of a cutoff.** Assumptions of the exercise (illustrative): a good loan brings in a margin of \$450, a default costs a net loss of \$4,000. For each score cutoff, the expected profit is the sum, over the accepted applications, of the margin on the goods minus the loss on the bads.

```python
G = T.Scorecard(tr); s_te = G.score(te)
cutoffs = np.arange(500, 640, 10)
profit = [(450 * ((y_te == 0) & (s_te >= c)).sum() - 4000 * ((y_te == 1) & (s_te >= c)).sum()) / 1e3 for c in cutoffs]
tab = pd.DataFrame({"cutoff": cutoffs, "accepted (%)": [100 * (s_te >= c).mean() for c in cutoffs], "profit ($ thousand)": profit}).round(1)
print(tab.to_string(index=False))
print("best cutoff:", int(cutoffs[int(np.argmax(profit))]), "points")
```
<!--output-->
```text
 cutoff  accepted (%)  profit ($ thousand)
    500          98.9               2457.9
    510          98.0               2570.4
    520          96.8               2716.0
    530          94.7               2810.9
    540          91.2               2893.4
    550          85.7               2920.8
    560          78.3               2923.4
    570          67.6               2703.9
    580          53.9               2328.6
    590          39.0               1745.6
    600          24.3               1112.4
    610          12.5                599.4
    620           5.2                256.4
    630           1.7                 86.4
best cutoff: 560 points
```

**Step 2: the PSI.** Let us simulate a new population, younger and more indebted (a weighted draw from the test set), and compare.

```python
w = np.exp(1.2 * (te["age"] < 30) + 0.8 * (te["debt_ratio"] > 0.4)); w = w / w.sum()
nv = te.sample(6000, replace=True, weights=w, random_state=3)
print("PSI score:", round(T.psi(G.score(tr), G.score(nv), 10), 3), " PSI age:", round(T.psi(tr["age"], nv["age"], 10), 3),
      " observed default:", round(nv["default_12m"].mean(), 4), " announced PD:", round(float(G.predicted_pd(nv).mean()), 4))
```
<!--output-->
```text
PSI score: 0.129  PSI age: 0.246  observed default: 0.0893  announced PD: 0.0873
```

**Step 3: the binomial test and correlation.** We simulate a portfolio of 20,000 loans whose **true** PD is 3%, with a common factor (asset correlation $\rho$, Vasicek model): the conditional PD is

$$\Phi\bigl((\Phi^{-1}(0.03)-\sqrt\rho\,Z)/\sqrt{1-\rho}\bigr),$$

with $Z$ Gaussian. We count the rejections of the binomial test at the 5% level.

```python
from scipy.stats import binomtest, norm
rng = np.random.default_rng(0)
for rho in (0.0, 0.01, 0.03):
    rej = 0
    for _ in range(1000):
        pc = norm.cdf((norm.ppf(0.03) - np.sqrt(rho) * rng.normal()) / np.sqrt(1 - rho))
        rej += binomtest(int(rng.binomial(20000, pc)), 20000, 0.03).pvalue < 0.05
    print(f"correlation {rho:.2f}: the test wrongly rejects {rej / 1000:.1%} of the portfolios")
```
<!--output-->
```text
correlation 0.00: the test wrongly rejects 5.1% of the portfolios
correlation 0.01: the test wrongly rejects 73.4% of the portfolios
correlation 0.03: the test wrongly rejects 84.4% of the portfolios
```

*Your turn.* Plot the profit against the cutoff (with a step of 2 points) if the loss on a default goes from \$4,000 to \$6,000: does the optimal cutoff go up or down?

### Application 1.5 — WOE, IV and monotonic merging (section 1.4)

**Goal.** Learn to look at a binning: monotonic merging, development IV against test IV, effect of a forced binning on performance.

**Step 1: monotonic merging** on four features (expected direction: the risk decreases with the feature).

```python
for name in ("annual_income", "relationship_years", "job_tenure", "age"):
    b, n, m = T.monotonic_merge(tr[name], y_tr, 10, -1)
    print(f"{name:20s} {len(b):2d} bins, IV {T.partition_iv(n, m):.3f}, rate (%) {np.round(100 * m / n, 1)}")
```
<!--output-->
```text
annual_income         9 bins, IV 0.267, rate (%) [13.2  8.1  7.6  5.7  5.7  4.4  3.7  3.1  2.2]
relationship_years    9 bins, IV 0.054, rate (%) [8.2 7.  6.7 6.3 6.  5.5 5.3 4.6 3.5]
job_tenure            7 bins, IV 0.262, rate (%) [10.2  8.6  6.6  5.3  4.6  3.2  2.8]
age                   5 bins, IV 0.127, rate (%) [13.4  6.3  5.8  5.1  5. ]
```

**Step 2: noise.** The IV of a feature with no link at all to default grows with the number of bins; on the test set, it should not.

```python
rng = np.random.default_rng(0)
noise_tr, noise_te = rng.normal(size=len(tr)), rng.normal(size=len(te))
def iv_dev_test(x, y, x2, y2, k):
    q = np.unique(np.quantile(x, np.linspace(0, 1, k + 1)[1:-1])); i = np.searchsorted(q, x, side="right")
    n = np.bincount(i, minlength=len(q) + 1); m = np.bincount(i, weights=y, minlength=len(q) + 1)
    g = n - m; pg = (g + .5) / (g.sum() + .5 * len(n)); pb = (m + .5) / (m.sum() + .5 * len(n)); woe = np.log(pg / pb)
    j = np.searchsorted(q, x2, side="right"); n2 = np.bincount(j, minlength=len(q) + 1); m2 = np.bincount(j, weights=y2, minlength=len(q) + 1); g2 = n2 - m2
    return round(T.partition_iv(n, m), 4), round(float(((g2 / g2.sum() - m2 / m2.sum()) * woe).sum()), 4)
for k in (3, 10, 30, 100):
    print(k, "bins (noise): development IV, test IV =", iv_dev_test(noise_tr, y_tr, noise_te, y_te, k))
```
<!--output-->
```text
3 bins (noise): development IV, test IV = (0.0001, 0.0008)
10 bins (noise): development IV, test IV = (0.0022, 0.0008)
30 bins (noise): development IV, test IV = (0.0194, -0.0025)
100 bins (noise): development IV, test IV = (0.0553, -0.0155)
```

**Step 3: does forcing age to be monotonic cost performance?** We replace the age bins with those of the monotonic merging (lower edges returned by `monotonic_merge`) and recompute the test AUC. The edges of the module are **restored** afterwards.

```python
import copy
E0 = copy.deepcopy(T.EDGES)
b_age, _, _ = T.monotonic_merge(tr["age"], y_tr, 10, -1)
base = T.auc(y_te, -T.Scorecard(tr).score(te))
T.EDGES["age"] = list(b_age) + [np.inf]
forced = T.auc(y_te, -T.Scorecard(tr).score(te))
T.EDGES.clear(); T.EDGES.update(E0)
print("age edges forced to be monotonic:", np.round(b_age[1:], 0), "\ntest AUC, hand-made bins:", round(base, 4), " monotonic bins:", round(forced, 4))
```
<!--output-->
```text
age edges forced to be monotonic: [26. 32. 36. 39.] 
test AUC, hand-made bins: 0.7712  monotonic bins: 0.7668
```

*Your turn.* Make the same comparison for income (where monotonicity is justified) and for the debt ratio.

### Application 1.6 — LGD and CCF (section 1.5)

**Goal.** Model the LGD (four models) and the CCF, then compute an exposure.

**Step 1: the distribution and the segments.**

```python
lg = pd.read_csv("data/recoveries.csv")
print(lg["realized_lgd"].describe().round(3).to_string())
print(lg.groupby("security")["realized_lgd"].agg(["mean", "count"]).round(3).to_string())
print("zero losses:", round((lg["realized_lgd"] == 0).mean(), 3), " losses > 95%:", round((lg["realized_lgd"] > 0.95).mean(), 3))
```
<!--output-->
```text
count    6000.000
mean        0.459
std         0.342
min         0.000
25%         0.124
50%         0.450
75%         0.772
max         1.000
                     mean  count
security                        
none                0.609   2993
personal_guarantee  0.269   1852
pledge              0.373   1155
zero losses: 0.12  losses > 95%: 0.091
```

**Step 2: four models** (mean, linear, fractional, two steps), on 70% of the loans, judged on 30%.

```python
from sklearn.model_selection import train_test_split
ltr, lte = train_test_split(lg, test_size=0.3, random_state=1)
def design(d): return pd.get_dummies(d[["security", "purpose"]], drop_first=True).astype(float).assign(ead=np.log(d["ead"]) - 9)
Xl = sm.add_constant(design(ltr)); Xt = sm.add_constant(design(lte)).reindex(columns=Xl.columns); yl = lte["realized_lgd"].values
p_ols = np.clip(sm.OLS(ltr["realized_lgd"], Xl).fit().predict(Xt), 0, 1)
p_fr = sm.GLM(ltr["realized_lgd"], Xl, family=sm.families.Binomial()).fit().predict(Xt)
pz = sm.Logit((ltr["realized_lgd"] == 0).astype(int), Xl).fit(disp=0).predict(Xt)
pos = ltr[ltr["realized_lgd"] > 0]
p_2 = (1 - pz) * sm.GLM(pos["realized_lgd"], Xl.loc[pos.index], family=sm.families.Binomial()).fit().predict(Xt)
r2 = lambda p: 1 - np.sum((p - yl) ** 2) / np.sum((yl - yl.mean()) ** 2)
for name, p in [("mean", np.full(len(yl), ltr["realized_lgd"].mean())), ("linear", p_ols), ("fractional", p_fr), ("two steps", p_2)]:
    print(f"{name:12s} absolute error {np.mean(np.abs(p - yl)):.4f}   R² {r2(np.asarray(p)):.4f}")
```
<!--output-->
```text
mean         absolute error 0.3063   R² -0.0003
linear       absolute error 0.2591   R² 0.2165
fractional   absolute error 0.2591   R² 0.2163
two steps    absolute error 0.2591   R² 0.2163
```

**Step 3: the CCF and the exposure.**

```python
rv = pd.read_csv("data/revolving_defaults.csv"); rv["util"] = rv["drawn_12m_before"] / rv["limit"]
print(rv.groupby(pd.qcut(rv["util"], 5))["observed_ccf"].mean().round(3).to_string())
ccf = rv["observed_ccf"].mean()
ead = rv["drawn_12m_before"] + ccf * (rv["limit"] - rv["drawn_12m_before"])
print(f"mean CCF {ccf:.3f} | actual EAD ${rv['ead'].sum() / 1e6:.1f}M | EAD by CCF ${ead.sum() / 1e6:.1f}M | drawn amounts only ${rv['drawn_12m_before'].sum() / 1e6:.1f}M")
```
<!--output-->
```text
util
(0.00441, 0.214]    0.495
(0.214, 0.328]      0.443
(0.328, 0.441]      0.414
(0.441, 0.577]      0.357
(0.577, 0.966]      0.299
mean CCF 0.402 | actual EAD $23.8M | EAD by CCF $23.4M | drawn amounts only $14.5M
```

*Your turn.* Estimate an LGD by **segment** (security × purpose) and compare its error with that of the models: what do you conclude about the value of more complicated models?

### Application 1.7 — IFRS 9 expected loss (section 1.5)

**Goal.** Compute the stages and the expected loss of a portfolio, check one loan by hand, then measure the sensitivity to the transfer rules and to the scenarios.

**Step 1: stages and expected loss by stage.**

```python
pf = pd.read_csv("data/ifrs9_portfolio.csv")
pf["stage"] = T.ifrs9_stage(pf); pf["ecl"] = T.ifrs9_ecl(pf, pf["stage"].values)
t = pf.groupby("stage").agg(loans=("ead", "size"), ead_M=("ead", lambda s: s.sum() / 1e6), ecl_M=("ecl", lambda s: s.sum() / 1e6))
t["coverage_%"] = 100 * t["ecl_M"] / t["ead_M"]
print(t.round(2).to_string()); print("total ECL ($M):", round(t["ecl_M"].sum(), 2))
```
<!--output-->
```text
       loans   ead_M  ecl_M  coverage_%
stage                                  
1      16607  251.65   2.92        1.16
2       2923   43.43   1.78        4.09
3        470    7.32   2.89       39.48
total ECL ($M): 7.59
```

**Step 2: checking one loan by hand.** Let us take a stage 2 loan and recompute its lifetime loss: the sum over the years $t$ of

$$(1-h)^{t-1}h\times\text{LGD}\times\text{EAD}_t/(1+r)^{t-0.5},\qquad\text{with }\text{EAD}_t=\text{EAD}\,(1-(t-0.5)/T)$$

and a pro rata share for the last year.

```python
p1 = pf[pf["stage"] == 2].iloc[0]
h, lgd, E, r, M_ = p1["current_pd"], p1["estimated_lgd"], p1["ead"], p1["effective_rate"], p1["residual_maturity"]     # M_: maturity T
tot = 0.0
for t_ in range(1, int(np.ceil(M_)) + 1):
    frac = min(1, M_ - (t_ - 1)); e_t = E * max(0, 1 - (t_ - 0.5) / M_)
    tot += (1 - h) ** (t_ - 1) * h * frac * lgd * e_t / (1 + r) ** (t_ - 0.5)
print("by hand:", round(tot, 2), "| function:", round(float(p1["ecl"]), 2), "| (h, LGD, EAD, r, T) =", tuple(float(v) for v in (h, lgd, E, r, M_)))
```
<!--output-->
```text
by hand: 49.18 | function: 49.18 | (h, LGD, EAD, r, T) = (0.04207, 0.243, 7610.0, 0.0342, 1.4)
```

**Step 3: sensitivity to the threshold for a significant increase in risk.**

```python
rows = []
for threshold in (2.0, 2.5, 3.0, 4.0):
    st = T.ifrs9_stage(pf, ratio_threshold=threshold)
    rows.append((threshold, int((st == 2).sum()), T.ifrs9_ecl(pf, st).sum() / 1e6))
print(pd.DataFrame(rows, columns=["PD ratio threshold", "loans in stage 2", "ECL ($M)"]).round(2).to_string(index=False))
```
<!--output-->
```text
 PD ratio threshold  loans in stage 2  ECL ($M)
                2.0              4431      7.90
                2.5              2923      7.59
                3.0              2174      7.40
                4.0              1489      7.23
```

**Step 4: scenarios.** We translate three macroeconomic scenarios into PD multipliers with a regression of the logit of the default rate on the economy (80 quarters of historical data).

```python
mac = pd.read_csv("data/macro_default_rates.csv"); mac["logit"] = np.log(mac["default_rate"] / (1 - mac["default_rate"]))
mod = sm.OLS(mac["logit"], sm.add_constant(mac[["gdp_growth", "unemployment", "housing_change"]])).fit()
sc = {"central": (1.4, 8.2, 0.6), "adverse": (-1.0, 9.5, -2.5), "favorable": (2.4, 7.4, 2.5)}; weights = {"central": .5, "adverse": .3, "favorable": .2}
rates = {k: 1 / (1 + np.exp(-(mod.params["const"] + v[0] * mod.params["gdp_growth"] + v[1] * mod.params["unemployment"] + v[2] * mod.params["housing_change"]))) for k, v in sc.items()}
ecl = {k: T.ifrs9_ecl(pf, pf["stage"].values, mult=rates[k] / rates["central"]).sum() / 1e6 for k in sc}
for k in sc: print(f"{k:12s} default rate {100 * rates[k]:5.2f}%   ECL ${ecl[k]:.2f}M")
print(f"weighted ECL: ${sum(weights[k] * ecl[k] for k in sc):.2f}M")
```
<!--output-->
```text
central      default rate  2.61%   ECL $7.59M
adverse      default rate 10.51%   ECL $19.89M
favorable    default rate  1.29%   ECL $5.27M
weighted ECL: $10.82M
```

*Your turn.* What does the weighted ECL become with weights of 40 / 40 / 20? And what if the adverse scenario tips into stage 2 all the loans at least 15 days past due (use `past_due_2=15`)?

### Application 1.8 — Migration matrix (section 1.6)

**Goal.** Estimate the transition matrix, measure its uncertainty, see the effect of the economy, compute PDs over several years and check by simulation.

**Step 1: the counts and the cohort matrix.**

```python
panel = pd.read_csv("data/ratings_panel.csv"); P_true = risk_data5.true_matrix()
N = T.count_transitions(panel); M = T.cohort_matrix(N)
print(pd.DataFrame(N, index=range(1, 8), columns=["withdrawn"] + list(range(1, 8)) + ["default"]).to_string())
print("estimated PD (%):", np.round(100 * M[:, 7], 2), "\ntrue PD      (%):", np.round(100 * P_true[:, 7], 2))
```
<!--output-->
```text
   withdrawn     1     2     3     4     5     6    7  default
1         96  2150   205    29     1     2     0    0        1
2        280   254  5669   447    91    31    16    6        6
3        404    55   605  8401   625   174    46   26       23
4        390    26    91   653  7770   650   163   75       55
5        215     2     8    56   416  4179   439  141      109
6        115     0     5     3    44   174  1977  279      186
7         37     0     0     0     5    20    87  702      387
estimated PD (%): [ 0.04  0.09  0.23  0.58  2.04  6.97 32.22] 
true PD      (%): [ 0.1  0.1  0.2  0.5  1.7  5.9 28.3]
```

**Step 2: a confidence interval by bootstrapping the borrowers.**

```python
C = np.zeros((5000, 7, 9), dtype=np.int32)
np.add.at(C, (panel["borrower_id"].values - 1, panel["start_rating"].values - 1, panel["end_rating"].values), 1)
rng = np.random.default_rng(0)
sim = []
for _ in range(200):
    Nb = C[rng.integers(0, 5000, 5000)].sum(axis=0); sim.append((Nb[:, 8] / Nb[:, 1:].sum(axis=1)))
lo, hi = np.percentile(sim, [2.5, 97.5], axis=0)
print(pd.DataFrame({"estimated PD": M[:, 7], "low": lo, "high": hi}, index=range(1, 8)).round(4).to_string())
```
<!--output-->
```text
   estimated PD     low    high
1        0.0004  0.0000  0.0013
2        0.0009  0.0003  0.0020
3        0.0023  0.0015  0.0033
4        0.0058  0.0044  0.0074
5        0.0204  0.0167  0.0245
6        0.0697  0.0614  0.0800
7        0.3222  0.2941  0.3462
```

**Step 3: calm against recession.**

```python
calm = T.cohort_matrix(T.count_transitions(panel, [0, 1, 2, 3, 8, 9])); rec = T.cohort_matrix(T.count_transitions(panel, [5, 6]))
print(pd.DataFrame({"calm PD (%)": 100 * calm[:, 7], "recession PD (%)": 100 * rec[:, 7]}, index=range(1, 8)).round(2).to_string())
```
<!--output-->
```text
   calm PD (%)  recession PD (%)
1         0.07              0.00
2         0.08              0.08
3         0.13              0.49
4         0.45              1.11
5         1.39              4.71
6         4.95             14.07
7        24.49             51.55
```

**Step 4: 5-year PD, by matrix power and by simulation.** We simulate 20,000 paths per starting rating with the estimated matrix and count the defaults within five years.

```python
M_abs = np.vstack([M, np.r_[np.zeros(7), 1.0]]); PD_5 = np.linalg.matrix_power(M_abs, 5)[:7, 7]
rng = np.random.default_rng(1); cum = np.cumsum(M_abs, axis=1); sim5 = []
for rating in range(7):
    state = np.full(20000, rating)
    for _ in range(5):
        state = (rng.random(20000)[:, None] > cum[state]).sum(axis=1).clip(max=7)
    sim5.append((state == 7).mean())
print(pd.DataFrame({"matrix power": PD_5, "simulation": sim5}, index=range(1, 8)).round(4).to_string())
```
<!--output-->
```text
   matrix power  simulation
1        0.0037      0.0028
2        0.0120      0.0118
3        0.0270      0.0282
4        0.0649      0.0663
5        0.1696      0.1699
6        0.3926      0.3944
7        0.7648      0.7607
```

*Your turn.* Estimate the matrix on the **first five years** only, then predict the defaults observed in the two recession years that follow (years 5 and 6): how badly is the prediction misled by the economy?

## Exercises

### Exercise 1.1 ⭐ — Points scale (section 1.1.5)
A lender sets a score of **650 points for odds of 30 to 1** and a **PDO of 40**. (a) Compute the factor and the offset. (b) What score corresponds to odds of 120 to 1? (c) What probability of default corresponds to a score of 600?

### Exercise 1.2 ⭐ — WOE and IV by hand (section 1.1.4)
A feature has three bins. Bin A: 4,000 goods, 40 bads; bin B: 5,000 goods, 150 bads; bin C: 1,000 goods, 110 bads. Compute the WOE of each bin and the IV of the feature (without smoothing). What do you conclude about the usual reading of the IV?

### Exercise 1.3 ⭐⭐ — Windows and data leakage (section 1.1.2)
(a) Classify as "allowed" or "forbidden" for an origination score: age at application, the number of late payments on the loan in its first six months, declared income, the number of payment incidents in the twelve months before the application, the account balance six months after origination, the purpose of the loan. (b) A loan is observed for only six months instead of twelve: if the risk of default is spread uniformly over the twelve months, what default rate do we measure? Check by simulation.

### Exercise 1.4 ⭐ — Expected loss and minimum rate (section 1.5)
A loan of \$8,000 has a one-year PD of 4% and an LGD of 50%. (a) What is its expected loss over the year? (b) By how many percentage points must the refinancing cost be increased to cover it, at constant exposure? (c) If the actual LGD is 61% (a loan with no security), what does the increase become?

### Exercise 1.5 ⭐⭐ — Monotonicity constraints (section 1.2.4)
Train a free boosting model and a monotonic one (see application 1.3), then compute, on a grid of debt ratios from 0.05 to 0.95, the predicted probability for a "median" application by varying only this ratio. Count the **reversals** (places where the probability falls when the ratio rises) for each model.

### Exercise 1.6 ⭐ — AUC by counting (section 1.3.1)
Eight applications, with their risk score and their outcome: (0.95, B), (0.85, G), (0.70, B), (0.65, G), (0.55, B), (0.40, G), (0.30, G), (0.10, G) (B = bad, G = good). Compute the AUC by counting pairs, the Gini, then the KS by hand.

### Exercise 1.7 ⭐⭐ — The Gini does not depend on the proportion of bads (section 1.3.2)
Simulate Gaussian scores (mean 0 for the goods, 1 for the bads, standard deviation 1) with a proportion of bads $\pi=2\%$ then $30\%$. Compute the AUC, then the accuracy ratio from the area under the CAP, and compare with $2\,\text{AUC}-1$.

### Exercise 1.8 ⭐⭐ — PSI by hand (section 1.3.6)
The distribution of the score over four classes was (30%, 30%, 25%, 15%) at development and is (20%, 25%, 30%, 25%) today. Compute the PSI and interpret it with the usual benchmarks. Which class contributes the most?

### Exercise 1.9 ⭐ — IV with a bin that has no bads (section 1.4.4)
A bin contains 300 goods and 0 bads; the sample has 20,000 goods and 400 bads. What is its WOE without smoothing? With a smoothing of half an observation per bin (the feature has five bins)? What rule should we adopt?

### Exercise 1.10 ⭐⭐ — IV of a noise feature (section 1.4.2)
Repeat 30 times the experiment of a pure noise feature cut into 50 equal-count bins. Give the mean and the maximum of the development IV. From this result, propose a **threshold** below which the IV of a 50-bin feature proves nothing.

### Exercise 1.11 ⭐ — Expected loss of a loan (section 1.5.4)
A loan of \$20,000 has an annual PD of 2%, an LGD of 40%, a residual maturity of 3 years and an effective rate of 5%. (a) 12-month expected loss (stage 1) with mid-year discounting. (b) Lifetime loss (stage 2) with a linearly amortizing exposure ($\text{EAD}_t=\text{EAD}\,(1-(t-0.5)/T)$) and mid-year discounting. (c) Ratio of the two.

### Exercise 1.12 ⭐⭐ — The cliff effect (section 1.5.4)
On `ifrs9_portfolio.csv`, vary the **past-due threshold of stage 2** (15, 30, 45, 60 days, with the PD ratio at 2.5) and measure the number of loans in stage 2 and the total expected loss. How sensitive is the provision to this convention?

### Exercise 1.13 ⭐ — A three-state matrix (section 1.6.4)
Three states: A (healthy), B (on watch), D (absorbing default). Each year: A→A 0.90, A→B 0.08, A→D 0.02; B→A 0.10, B→B 0.75, B→D 0.15. Compute by hand the 2-year then the 3-year PD of A and of B, and check with `numpy`.

### Exercise 1.14 ⭐⭐⭐ — Chapman–Kolmogorov and the economy (section 1.6.5)
On `ratings_panel.csv`, compare, for each starting rating, the observed probability of default **within two years** (rating at the start of year $t$, default before the end of $t+1$, observed directly on the borrowers followed for two years) with the one given by $P^2$ of the estimated matrix. Why is the gap not zero? Start again, computing $P^2$ with separate *calm* and *recession* matrices and weighting by the frequency of these years.

## Solutions

### Solution 1.1
(a) $\text{factor}=40/\ln2=57.71$; $\text{offset}=650-57.71\times\ln30=650-196.28=453.72$. (b) $453.72+57.71\times\ln120=453.72+276.28=730$: we can check it without a calculation, since $120=30\times4$ is two doublings of the odds, that is, $650+2\times40=730$. (c) $\text{odds}=\exp((600-453.72)/57.71)=\exp(2.535)=12.6$; $\text{PD}=1/(1+12.6)=7.3\%$.

```python
f = 40 / np.log(2); d = 650 - f * np.log(30)
print(round(f, 2), round(d, 2), round(d + f * np.log(120), 1), round(1 / (1 + np.exp((600 - d) / f)), 4))
```
<!--output-->
```text
57.71 453.72 730.0 0.0735
```

### Solution 1.2
Totals: 10,000 goods, 300 bads.

- Bin A: $g=0.40$, $b=40/300=0.1333$, WOE $=\ln(0.40/0.1333)=\ln3=1.099$.
- Bin B: $g=0.50$, $b=0.50$, WOE $=0$.
- Bin C: $g=0.10$, $b=110/300=0.3667$, WOE $=\ln(0.2727)=-1.299$.

$$\text{IV}=(0.40-0.1333)\times1.099+0+(0.10-0.3667)\times(-1.299)=0.293+0.346=0.639.$$

Above 0.5: the reading is "suspicious" or, here, simply a **very** discriminating feature; we first check whether it is known on the application date.

```python
n = np.array([[4000, 40], [5000, 150], [1000, 110]]); g = n[:, 0] / n[:, 0].sum(); b = n[:, 1] / n[:, 1].sum()
print(np.round(np.log(g / b), 3), round(float(((g - b) * np.log(g / b)).sum()), 3))
```
<!--output-->
```text
[ 1.099  0.    -1.299] 0.639
```

### Solution 1.3
(a) **Allowed**: age at application, declared income, incidents in the twelve months **before** the application, purpose. **Forbidden**: late payments on the loan in its first six months and the account balance six months after origination (both later than the application). (b) If default is spread uniformly over the twelve months, observing six months reveals only **half** of the defaults: we measure about $0.5\times$ the true rate; with a rate of 6%, we read 3%, and we take for "goods" some loans that will default later.

```python
rng = np.random.default_rng(0); n = 200000
moment = np.where(rng.random(n) < 0.06, rng.uniform(0, 12, n), np.inf)           # date of default (months), ∞ = no default
print("rate over 12 months:", round(float((moment <= 12).mean()), 4), " rate over 6 months:", round(float((moment <= 6).mean()), 4))
```
<!--output-->
```text
rate over 12 months: 0.0598  rate over 6 months: 0.0299
```

### Solution 1.4
(a) $0.04\times0.5\times8{,}000=160$ dollars. (b) $160/8{,}000=2\%$ of the exposure: an increase of **2 percentage points** in the rate (at constant exposure over the year). (c) With an LGD of 61%: $0.04\times0.61=2.44\%$, that is, 0.44 point more: using the average LGD of 50% underprices loans with no security.

### Solution 1.5
```python
d_med = {c: (te[c].median() if pd.api.types.is_numeric_dtype(te[c]) else te[c].mode()[0]) for c in te.columns if c not in ("loan_id", "default_12m")}
dti_grid = np.arange(0.05, 0.96, 0.01)
ref = pd.DataFrame([d_med] * len(dti_grid)); ref["debt_ratio"] = dti_grid
signs = {"debt_ratio": 1, "incidents_12m": 1, "annual_income": -1, "job_tenure": -1, "relationship_years": -1}
def raw(d_):
    X = d_[["age", "annual_income", "job_tenure", "amount", "term_months", "debt_ratio", "incidents_12m", "relationship_years"]].copy()
    for k in ["annual_income", "job_tenure"]: X[k + "_missing"] = X[k].isna().astype(int)
    return pd.concat([X, pd.get_dummies(d_[["housing", "purpose"]]).astype(int)], axis=1)
Xa = raw(tr); mc = [signs.get(c, 0) for c in Xa.columns]
par = dict(n_estimators=300, learning_rate=0.03, num_leaves=8, min_child_samples=200, subsample=0.8, subsample_freq=1, colsample_bytree=0.8, random_state=0, verbose=-1)
free = lgb.LGBMClassifier(**par).fit(Xa, y_tr); mono = lgb.LGBMClassifier(monotone_constraints=mc, **par).fit(Xa, y_tr)
Xr = raw(ref).reindex(columns=Xa.columns, fill_value=0)
for name, m in [("free", free), ("monotonic", mono)]:
    p = m.predict_proba(Xr)[:, 1]
    print(name, "reversals:", int((np.diff(p) < -1e-12).sum()), "out of", len(p) - 1, "steps; largest fall:", round(float(np.diff(p).min()), 5))
```
<!--output-->
```text
free reversals: 7 out of 90 steps; largest fall: -0.00166
monotonic reversals: 0 out of 90 steps; largest fall: 0.0
```
The monotonic boosting model has **no reversal**, by construction; the free one generally has a few: small local falls, accidents of the sample that we could not justify to a customer or an auditor.

### Solution 1.6
Bads: 0.95, 0.70, 0.55. Goods: 0.85, 0.65, 0.40, 0.30, 0.10. Pairs (3 × 5 = 15): 0.95 beats all 5 goods; 0.70 beats 0.65, 0.40, 0.30, 0.10, that is, 4 (not 0.85); 0.55 beats 0.40, 0.30, 0.10, that is, 3. The total is $5+4+3=12$ out of 15: AUC $=0.8$, Gini $=0.6$. KS: we sort by decreasing score; cumulative TPR and FPR: after 0.95: (1/3, 0); 0.85: (1/3, 1/5); 0.70: (2/3, 1/5); 0.65: (2/3, 2/5); 0.55: (1, 2/5); 0.40: (1, 3/5); … The largest difference TPR − FPR is $1-\frac25=0.6$ (after 0.55). KS $=0.6$.

```python
y = np.array([1, 0, 1, 0, 1, 0, 0, 0]); s = np.array([.95, .85, .70, .65, .55, .40, .30, .10])
print(T.auc(y, s), T.gini(y, s), T.ks(y, s))
```
<!--output-->
```text
0.8 0.6000000000000001 0.6
```

### Solution 1.7
```python
from sklearn.metrics import roc_auc_score
rng = np.random.default_rng(0)
for pi in (0.02, 0.30):
    n = 400000; y = (rng.random(n) < pi).astype(int); s = rng.normal(y, 1.0)
    o = np.argsort(-s); cap = np.cumsum(y[o]) / y.sum(); x = np.arange(1, n + 1) / n
    area = np.trapezoid(cap, x); ar = (area - 0.5) / ((1 - y.mean() / 2) - 0.5)
    print(f"π = {y.mean():.3f}  AUC {roc_auc_score(y, s):.4f}  2·AUC−1 {2 * roc_auc_score(y, s) - 1:.4f}  accuracy ratio {ar:.4f}")
```
<!--output-->
```text
π = 0.020  AUC 0.7600  2·AUC−1 0.5201  accuracy ratio 0.5201
π = 0.300  AUC 0.7587  2·AUC−1 0.5174  accuracy ratio 0.5174
```
Both accuracy ratios match $2\,\text{AUC}-1$ (≈ 0.52, since the theoretical AUC is $\Phi(1/\sqrt2)=0.760$), **whatever the proportion of bads**: this is the book's proof, checked.

### Solution 1.8
Contributions $(p_c-p_d)\ln(p_c/p_d)$, where $p_c$ is the current share and $p_d$ the development share:

- class 1: $(0.20-0.30)\ln(0.20/0.30)=(-0.10)(-0.405)=0.0405$;
- class 2: $(-0.05)\ln(0.25/0.30)=(-0.05)(-0.182)=0.0091$;
- class 3: $(0.05)\ln(0.30/0.25)=0.05\times0.182=0.0091$;
- class 4: $(0.10)\ln(0.25/0.15)=0.10\times0.511=0.0511$.

PSI $=0.1099$: above 0.10, a change **to examine**. Class 4 contributes the most (0.051, almost half): its share has gone from 15% to 25%, ten points of the population that have changed class.

```python
pc, pd_ = np.array([.20, .25, .30, .25]), np.array([.30, .30, .25, .15])
c = (pc - pd_) * np.log(pc / pd_); print(np.round(c, 4), round(float(c.sum()), 4))
```
<!--output-->
```text
[0.0405 0.0091 0.0091 0.0511] 0.1099
```

### Solution 1.9
Without smoothing: $b_j=0$, $\text{WOE}=\ln(g_j/0)=+\infty$: unusable (and the IV is infinite). With smoothing: $g=(300+0.5)/(20{,}000+0.5\times5)=0.015$; $b=0.5/(400+2.5)=0.00124$; $\text{WOE}=\ln(0.015/0.00124)=2.49$: finite, but **very large** and based on 300 observations without a single bad. The rule: smooth, but above all **merge** a bin that has no bads with its neighbor (or cap it), because the absence of bads in a finite sample does not prove that there never will be any (the "rule of three over n": zero defaults out of 300 is compatible with a true rate of up to 1%).

```python
g, b = 300.5 / 20002.5, 0.5 / 402.5; print(round(g, 4), round(b, 5), round(float(np.log(g / b)), 2))
```
<!--output-->
```text
0.015 0.00124 2.49
```

### Solution 1.10
```python
rng = np.random.default_rng(0); ivs = []
for _ in range(30):
    x = rng.normal(size=len(tr)); q = np.unique(np.quantile(x, np.linspace(0, 1, 51)[1:-1])); i = np.searchsorted(q, x, side="right")
    n = np.bincount(i, minlength=len(q) + 1); m = np.bincount(i, weights=y_tr, minlength=len(q) + 1); ivs.append(T.partition_iv(n, m))
print("IV of noise with 50 bins: mean", round(float(np.mean(ivs)), 4), " maximum", round(float(np.max(ivs)), 4))
```
<!--output-->
```text
IV of noise with 50 bins: mean 0.0299  maximum 0.0417
```
The development IV of pure noise with 50 bins is **0.030** on average, with a maximum of 0.042 over 30 repetitions: a 50-bin feature with an IV of 0.03 proves **nothing**. A reasonable threshold is around the maximum observed on noise (≈ 0.04 to 0.05), which an order of magnitude confirms: the IV of a noise feature with $k$ bins is about $(k-1)\,(1/B+1/G)$ (with $B$ bads and $G$ goods), here $49\times(1/1{,}671+1/26{,}329)\approx0.03$.

### Solution 1.11
(a) $0.02\times0.40\times20{,}000/1.05^{0.5}=160/1.0247=156.14$ dollars. (b) $h=0.02$; $\text{EAD}_1=20{,}000(1-0.5/3)=16{,}667$, $\text{EAD}_2=10{,}000$, $\text{EAD}_3=3{,}333$; marginal probabilities $0.02$, $0.0196$, $0.019208$; discount factors $1.05^{-0.5}=0.97590$, $1.05^{-1.5}=0.92943$, $1.05^{-2.5}=0.88517$. The terms:

- $0.02\times0.4\times16{,}667\times0.9759=130.12$;
- $0.0196\times0.4\times10{,}000\times0.92943=72.87$;
- $0.019208\times0.4\times3{,}333\times0.88517=22.67$.

The sum is $\approx225.66$ dollars. (c) Ratio $225.66/156.14=1.45$.

```python
d1 = pd.DataFrame({"current_pd": [0.02], "estimated_lgd": [0.40], "ead": [20000.0], "effective_rate": [0.05], "residual_maturity": [3.0]})
print(T.ifrs9_ecl(d1, np.array([1])), T.ifrs9_ecl(d1, np.array([2])))
```
<!--output-->
```text
[156.14401167] [225.65701242]
```

### Solution 1.12
```python
pf = pd.read_csv("data/ifrs9_portfolio.csv"); rows = []
for days in (15, 30, 45, 60):
    st = T.ifrs9_stage(pf, past_due_2=days); rows.append((days, int((st == 2).sum()), T.ifrs9_ecl(pf, st).sum() / 1e6))
print(pd.DataFrame(rows, columns=["past due (days)", "loans in stage 2", "ECL ($M)"]).round(2).to_string(index=False))
```
<!--output-->
```text
 past due (days)  loans in stage 2  ECL ($M)
              15              3195      7.62
              30              2923      7.59
              45              2768      7.57
              60              2618      7.55
```
Going from 30 to 15 days brings more loans into stage 2, hence into lifetime provisioning: the expected loss **rises** by 0.4% (\$7.62M against \$7.59M), and it falls by 0.5% when going from 30 to 60 days (\$7.55M). The sensitivity is **low** (less than 1%) because loans 15 to 60 days past due are few, and because other criteria (PD ratio, restructuring) already feed stage 2; it is much stronger for the **PD ratio threshold** (application 1.7, step 3: from \$7.23M to \$7.90M between thresholds of 4 and 2). The general conclusion stands: the provision depends on transfer **conventions** that must be documented and monitored.

### Solution 1.13
Matrix $P$ (A, B, D): [[0.90, 0.08, 0.02], [0.10, 0.75, 0.15], [0, 0, 1]].

At 2 years:

- $P^2_{A\to D}=0.90\times0.02+0.08\times0.15+0.02\times1=0.018+0.012+0.02=0.050$;
- $P^2_{B\to D}=0.10\times0.02+0.75\times0.15+0.15=0.002+0.1125+0.15=0.2645$;
- $P^2_{A\to A}=0.90^2+0.08\times0.10=0.818$ and $P^2_{A\to B}=0.90\times0.08+0.08\times0.75=0.132$;
- $P^2_{B\to A}=0.10\times0.90+0.75\times0.10=0.165$ and $P^2_{B\to B}=0.10\times0.08+0.75^2=0.5705$.

At 3 years:

- $P^3_{A\to D}=0.818\times0.02+0.132\times0.15+0.050=0.01636+0.0198+0.050=0.0862$;
- $P^3_{B\to D}=0.165\times0.02+0.5705\times0.15+0.2645=0.0033+0.0856+0.2645=0.3534$.

```python
P = np.array([[.90, .08, .02], [.10, .75, .15], [0, 0, 1.0]])
for n in (2, 3): print(n, np.round(np.linalg.matrix_power(P, n)[:2, 2], 4))
```
<!--output-->
```text
2 [0.05   0.2645]
3 [0.0862 0.3534]
```

### Solution 1.14
```python
panel = pd.read_csv("data/ratings_panel.csv"); N = T.count_transitions(panel); M = T.cohort_matrix(N)
absorb = lambda M_: np.vstack([M_, np.r_[np.zeros(7), 1.0]])
P2 = np.linalg.matrix_power(absorb(M), 2)[:7, 7]
calm = absorb(T.cohort_matrix(T.count_transitions(panel, [0, 1, 2, 3, 4, 7, 8, 9]))); rec = absorb(T.cohort_matrix(T.count_transitions(panel, [5, 6])))
regime = lambda t: rec if t in (5, 6) else calm                                       # matrix of year t according to the regime
a = panel.set_index(["borrower_id", "year"]); rows = []
for k in range(1, 8):
    start = panel[(panel["start_rating"] == k) & (panel["year"] <= 8) & (panel["end_rating"] > 0)]    # rated k in t, not withdrawn at the end of t
    nxt = a.reindex(list(zip(start["borrower_id"], start["year"] + 1)))
    obs = ((start["end_rating"].values == 8) | (nxt["end_rating"].values == 8)).mean()                # default in t or in t+1
    w = start.groupby("year").size()
    p_reg = sum(w[t] * (regime(t) @ regime(t + 1))[k - 1, 7] for t in w.index) / w.sum()
    rows.append((k, len(start), obs, P2[k - 1], p_reg))
print(pd.DataFrame(rows, columns=["rating", "n", "observed", "P² (average matrix)", "P² by regime"]).round(4).to_string(index=False))
```
<!--output-->
```text
 rating    n  observed  P² (average matrix)  P² by regime
      1 2163    0.0014               0.0009        0.0009
      2 6022    0.0033               0.0025        0.0026
      3 9304    0.0060               0.0062        0.0065
      4 8860    0.0157               0.0159        0.0164
      5 4960    0.0512               0.0510        0.0528
      6 2426    0.1645               0.1565        0.1612
      7 1084    0.5148               0.5160        0.5162
```
The **observed** two-year probability of default is very close to $P^2$ for all the ratings (for example 0.0512 against 0.0510 for rating 5): the **Chapman–Kolmogorov** relation $P^{(2)}=P\cdot P$ is verified, which is consistent with data simulated by a Markov chain. The gaps that remain are small and come from two sources: sampling noise (especially for the extreme ratings, 1,084 observations for rating 7) and the fact that the average matrix does not take into account **the order of the years**: the "by regime" column, which uses the recession matrix for years 5 and 6 and weights by the counts actually observed, brings the prediction closer to the observation for rating 6 (0.1612 against 0.1645 observed, instead of 0.1565). On real data, this test is a good way to detect a momentum effect or a dependence on the time spent in the rating: a $P^2$ clearly below the observed value would signal a persistence that the model ignores.

## Hints for the "Your turn" questions of the applications

- **1.1** A different base score changes all the points, but **not the ranking**: the AUC is identical (it is an affine transformation of the log-odds). Removing the three features with the lowest IV (purpose, term, length of the relationship) costs 0.006 of AUC (0.765 against 0.771): the card is shorter for a modest loss, to be compared with the interval of the AUC (± 0.02).
- **1.2** Coefficient 2 brings the announced PD closer to the actual default rate (0.049 against 0.060), coefficient 1 corrects almost nothing: but we can choose it this way only **here**, because we know the outcome of the declined applicants. In practice, the coefficient is a judgment, validated with external data or an acceptance experiment.
- **1.3** (a) A logistic regression on the output of a boosting model trained on 70% of the development sample, fitted on the 30% set aside, lowers the Brier score very slightly (from 0.0504 to 0.0502): this boosting model is already almost calibrated. (b) A monotonicity constraint on age is a **mistake**: the truth is a U; the model could no longer represent the extra risk of the over-65s.
- **1.4** With a loss of \$6,000 per default, the optimal cutoff goes **up** (we become more selective): from 556 points to 560 (and to 570 for a loss of \$8,000) on a grid with a step of 2; with the step of 10 used in step 1, the difference between \$4,000 and \$6,000 is invisible. The profit at the optimal cutoff falls from \$2,958 thousand to \$2,337 thousand.
- **1.5** For income, monotonic merging costs almost nothing (AUC 0.7709 against 0.7712, nine bins); for the debt ratio, it costs 0.004 (0.767, seven bins): monotonicity holds there, but the equal-count bins put all the ratios above about 0.49 in a single bin, where the risk varies most.
- **1.6** The LGDs by segment (security × purpose) do as well as the models: the error does not fall, which confirms that the mean by segment is what we can predict.
- **1.7** With weights of 40 / 40 / 20, the weighted ECL goes from \$10.8M to \$12.0M (the adverse scenario weighs more). A past-due threshold of 15 days adds 272 loans to stage 2 (3,195 against 2,923), but the ECL of the adverse scenario moves by only \$0.07M (\$19.96M against \$19.89M).
- **1.8** Estimated on the first five years (0 to 4, without a recession), the matrix predicts 1.8% defaults for years 5 and 6, against 3.9% observed: it **underestimates by more than half**: an average matrix cannot foresee the economy.
