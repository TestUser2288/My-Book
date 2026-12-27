# Chapter 5: Evaluation, Calibration, and Interpretability — exercises and applications

> 🧭 This workbook chapter goes with chapter 5 of the book. The **applications** redo step by step, on the shop's data and on the real credit dataset, the calculations that the book only summarizes (metrics, thresholds, calibration, importances, SHAP, fairness, conformal prediction); work through the **exercises** by hand first: their **solutions** come at the end. Each exercise names the section of the book it puts into practice.

## Setup

A single cell loads the libraries and the data, splits the customers into three sets (training 7,200, calibration 2,400, test 2,400, stratified on `churn_90d`) and fits the three models of the chapter: logistic regression, random forest and gradient boosting. The applications that follow reuse its names: `P` (test probabilities of the three models), `p` (those of boosting), `yt` (the churn observed on the test set).


```python
import numpy as np, pandas as pd, warnings, math, itertools
warnings.filterwarnings("ignore")
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from sklearn import metrics as M
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.preprocessing import StandardScaler

c = pd.read_csv("data/customers_ml.csv")
X = pd.get_dummies(c.drop(columns=["churn_90d", "spend_6m", "true_segment", "orders_after_target", "customer_id"]),
                   columns=["city", "acquisition_channel", "device", "preferred_category"], dtype=float)
X["average_order_missing"] = c["average_order"].isna().astype(float); X["satisfaction_missing"] = c["average_satisfaction"].isna().astype(float)
y = c["churn_90d"]
Xa, Xte, ya, yte = train_test_split(X, y, test_size=0.2, random_state=0, stratify=y)
Xtr, Xca, ytr, yca = train_test_split(Xa, ya, test_size=0.25, random_state=0, stratify=ya)
med = Xtr.median(); Xtr, Xca, Xte = Xtr.fillna(med), Xca.fillna(med), Xte.fillna(med)       # medians of the training set alone
sc = StandardScaler().fit(Xtr)
lr = LogisticRegression(max_iter=3000).fit(sc.transform(Xtr), ytr)
rf = RandomForestClassifier(150, min_samples_leaf=5, random_state=0, n_jobs=1).fit(Xtr, ytr)
gb = HistGradientBoostingClassifier(random_state=0).fit(Xtr, ytr)
P = {"logistic": lr.predict_proba(sc.transform(Xte))[:, 1], "forest": rf.predict_proba(Xte)[:, 1], "boosting": gb.predict_proba(Xte)[:, 1]}
yt = yte.to_numpy(); p = P["boosting"]
print(len(Xtr), len(Xca), len(Xte), round(yt.mean(), 3), {k: round(M.roc_auc_score(yt, v), 4) for k, v in P.items()})
```
<!--output-->
```text
7200 2400 2400 0.14 {'logistic': 0.8593, 'forest': 0.8881, 'boosting': 0.8971}
```
We recover the AUCs of the chapter (0.859, 0.888 and 0.897): the splits and the seeds are the same as in the book.

## Applications

### Application 5.1 — From score to decision: thresholds, costs and gain

*Sections 5.1.2 to 5.1.7 of the book.* **Goal**: turn the boosting probabilities into a campaign decision, and check how far the threshold formula $t^\star=c/(sV)$ can be trusted. A contact costs $c=5$ dollars and saves a churner with probability $s=0.4$; a saved customer is worth $V=60$ dollars.

**Step 1: the gain of the campaign for a few thresholds.** For the customers whose score reaches the threshold, the function `net_gain` adds up the expected gain (`s * V` for a churner) and subtracts the contact cost.


```python
def net_gain(score, t, c_contact=5.0, s=0.4, V=60.0):
    contacted = score >= t
    return float((s * V * yt[contacted]).sum() - c_contact * contacted.sum())

for t in [0.05, 0.1, 0.2, 0.3, 0.5]:
    yh = (p >= t).astype(int)
    print(f"t={t:.2f}  alerts={yh.sum():4d}  precision={M.precision_score(yt, yh):.3f}  recall={M.recall_score(yt, yh):.3f}  gain=${net_gain(p, t):7.1f}")
```
<!--output-->
```text
t=0.05  alerts= 954  precision=0.322  recall=0.911  gain=$ 2598.0
t=0.10  alerts= 692  precision=0.399  recall=0.819  gain=$ 3164.0
t=0.20  alerts= 460  precision=0.517  recall=0.706  gain=$ 3412.0
t=0.30  alerts= 350  precision=0.603  recall=0.626  gain=$ 3314.0
t=0.50  alerts= 230  precision=0.709  recall=0.484  gain=$ 2762.0
```
Among the five thresholds tried, the best is 0.2 (\$3,412); the usual threshold of 0.5 brings in only \$2,762, because it detects only 48% of the churners.

**Step 2: the best threshold on a fine grid.**


```python
grid = np.round(np.arange(0.02, 0.8, 0.01), 2)
g = np.array([net_gain(p, t) for t in grid])
print("best threshold:", grid[g.argmax()], "| gain:", round(g.max(), 1), "| theoretical threshold c/(sV):", round(5 / (0.4 * 60), 3))
```
<!--output-->
```text
best threshold: 0.18 | gain: 3473.0 | theoretical threshold c/(sV): 0.208
```
The observed maximum is \$3,473 at the threshold 0.18. The theoretical threshold $5/24=0.208$ gives \$3,391: \$82 less (2.4%), because the gain on a set of 2,400 customers is noisy and the curve is flat around the optimum.

**Step 3: sensitivity to the economics of the problem.** Vary the probability of success $s$ and the contact cost $c$, and compare the theoretical threshold with the best threshold of the grid.


```python
rows = []
for s in [0.2, 0.4, 0.6]:
    for cc in [2.0, 5.0, 10.0]:
        gg = np.array([net_gain(p, t, cc, s) for t in grid])
        rows.append((s, cc, round(cc / (s * 60), 3), grid[gg.argmax()], round(gg.max(), 0)))
print(pd.DataFrame(rows, columns=["success s", "cost c", "theoretical threshold", "best threshold (grid)", "max gain"]).to_string(index=False))
```
<!--output-->
```text
 success s  cost c  theoretical threshold  best threshold (grid)  max gain
       0.2     2.0                  0.167                   0.12    1988.0
       0.2     5.0                  0.417                   0.40     832.0
       0.2    10.0                  0.833                   0.79      58.0
       0.4     2.0                  0.083                   0.05    5460.0
       0.4     5.0                  0.208                   0.18    3473.0
       0.4    10.0                  0.417                   0.40    1664.0
       0.6     2.0                  0.056                   0.05    9144.0
       0.6     5.0                  0.139                   0.12    6596.0
       0.6    10.0                  0.278                   0.30    4096.0
```
In all nine cases, the best observed threshold stays close to the theoretical one (largest gap: 0.05 with this grid). The logic is the expected one: the more a contact costs, or the less often it succeeds, the higher the threshold and the fewer customers we contact. In the extreme case ($s=0.2$, $c=10$ dollars), the theoretical threshold is 0.83 and the maximum gain falls to \$58: almost no customer justifies a contact.

**Step 4: the formula assumes good probabilities, so it depends on the model.** Apply the same theoretical threshold to the three models.


```python
t_th = 5 / (0.4 * 60)
for k, pk in P.items():
    print(f"{k:11s} contacts {int((pk >= t_th).sum()):4d}  gain at the theoretical threshold ${net_gain(pk, t_th):7.1f}  | best gain on the grid ${max(net_gain(pk, t) for t in grid):7.1f}")
```
<!--output-->
```text
logistic    contacts  568  gain at the theoretical threshold $ 2776.0  | best gain on the grid $ 2829.0
forest      contacts  550  gain at the theoretical threshold $ 3226.0  | best gain on the grid $ 3352.0
boosting    contacts  445  gain at the theoretical threshold $ 3391.0  | best gain on the grid $ 3473.0
```
At the same threshold, the models do not contact the same number of customers (568, 550 and 445) and do not bring in as much: \$2,776 for the logistic model, \$3,226 for the forest, \$3,391 for boosting. A gap of 0.04 in AUC therefore represents, here, about \$600 of gain per campaign of 2,400 customers. Notice too that, for all three models, the theoretical threshold does slightly worse than the best threshold of the grid (by \$53, \$126 and \$82): that best threshold is chosen after the fact, on the test set itself, and no set of predicted probabilities is perfectly right (see application 5.5).

*Going further.* Add a budget constraint ("at most 300 contacts"): the best threshold becomes the one that selects exactly 300 customers. Compare the gain with that of the theoretical threshold (445 contacts).

### Application 5.2 — The ROC curve, the AUC and the average precision rebuilt by hand

*Sections 5.1.4 and 5.1.5 of the book.* **Goal**: stop seeing the AUC as a black box by recomputing it in several ways, then see with your own eyes why it does not react to prevalence.

**Step 1: the ROC curve by sorting the scores.** Sort the customers by decreasing score; going down the list, the recall (among the positives) and the false alarm rate (among the negatives) increase. The area is computed with trapezoids.


```python
def manual_roc(y_true, score):
    order = np.argsort(-score, kind="stable"); ys, ss = y_true[order], score[order]
    tp, fp = np.cumsum(ys), np.cumsum(1 - ys)
    keep = np.r_[np.diff(ss) != 0, True]                       # one point per distinct value of the score
    return np.r_[0, fp[keep] / fp[-1]], np.r_[0, tp[keep] / tp[-1]]

fpr, tpr = manual_roc(yt, p)
auc_trapezoid = np.sum(np.diff(fpr) * (tpr[1:] + tpr[:-1]) / 2)
print("AUC by trapezoids:", round(auc_trapezoid, 4), "| scikit-learn:", round(M.roc_auc_score(yt, p), 4), "| points on the curve:", len(fpr))
```
<!--output-->
```text
AUC by trapezoids: 0.8971 | scikit-learn: 0.8971 | points on the curve: 2401
```
The area by trapezoids (0.8971) is that of `scikit-learn`. The curve has 2,401 points: one per distinct value of the score, plus the origin.

**Step 2: the AUC as a Mann-Whitney statistic.** Through ranks: add up the ranks of the positives, subtract the smallest possible sum, and divide by the number of pairs.


```python
from scipy.stats import rankdata
ranks = rankdata(p)
n_pos, n_neg = int(yt.sum()), int((1 - yt).sum())
U = ranks[yt == 1].sum() - n_pos * (n_pos + 1) / 2                # Mann-Whitney statistic
print("U / (n+ n-) =", round(U / (n_pos * n_neg), 4), "| number of pairs:", n_pos * n_neg)
```
<!--output-->
```text
U / (n+ n-) = 0.8971 | number of pairs: 695231
```
The result is the same, 0.8971, computed on 695,231 pairs (337 churners times 2,063 customers who stay): the AUC is the probability that a churner has a higher score than a customer who stays (volume I, section 3.7.2).

**Step 3: the average precision.**


```python
prec, rec, _ = M.precision_recall_curve(yt, p)                     # recall is decreasing in these arrays
manual_ap = -np.sum(np.diff(rec) * prec[:-1])
print("AP by hand:", round(manual_ap, 4), "| scikit-learn:", round(M.average_precision_score(yt, p), 4))
```
<!--output-->
```text
AP by hand: 0.6496 | scikit-learn: 0.6496
```
**Step 4: the effect of prevalence.** Give each staying customer a weight $m$: it is as if there were $m$ times more of them, with the same scores.


```python
rows = []
for m in [1, 3, 10, 30]:
    w = np.where(yt == 0, float(m), 1.0)
    rows.append((m, round((w * yt).sum() / w.sum(), 3), round(M.roc_auc_score(yt, p, sample_weight=w), 4), round(M.average_precision_score(yt, p, sample_weight=w), 4)))
print(pd.DataFrame(rows, columns=["negatives x m", "prevalence", "AUC", "AP"]).to_string(index=False))
```
<!--output-->
```text
 negatives x m  prevalence    AUC     AP
             1       0.140 0.8971 0.6496
             3       0.052 0.8971 0.4399
            10       0.016 0.8971 0.2343
            30       0.005 0.8971 0.1152
```
The AUC stays frozen at 0.8971 whatever $m$; the average precision collapses from 0.650 to 0.115 when the prevalence goes from 14% to 0.5%. For a fraud detector (prevalence of around one percent), it is the last column that describes the user's real experience.

### Application 5.3 — Lift, gain and uncertainty when comparing two models

*Section 5.1.8 of the book.* **Goal**: think in terms of budget ("I can contact only 20% of the customers"), then ask whether the advantage of one model over another is larger than the noise.

**Step 1: share of churners reached and lift, for three budgets.**


```python
def capture(score, share):
    k = int(share * len(score)); o = np.argsort(-score)[:k]
    return yt[o].sum() / yt.sum(), yt[o].mean() / yt.mean()          # share of churners reached, lift

rows = [(k, share, *np.round(capture(pk, share), 3)) for k, pk in P.items() for share in (0.1, 0.2, 0.3)]
print(pd.DataFrame(rows, columns=["model", "share contacted", "churners reached", "lift"]).to_string(index=False))
```
<!--output-->
```text
   model  share contacted  churners reached  lift
logistic              0.1             0.412 4.125
logistic              0.2             0.641 3.205
logistic              0.3             0.760 2.532
  forest              0.1             0.481 4.807
  forest              0.2             0.706 3.531
  forest              0.3             0.813 2.710
boosting              0.1             0.499 4.985
boosting              0.2             0.724 3.620
boosting              0.3             0.831 2.770
```
By contacting 10% of the customers, boosting reaches 49.9% of the churners (lift 4.99), the forest 48.1% and the logistic model 41.2%. With a 20% budget: 72.4%, 70.6% and 64.1%. The two tree-based models are close; the logistic model is clearly behind.

**Step 2: from the budget to the gain in dollars.** With the same economics as in application 5.1 (an expected \$24 per churner contacted, \$5 per contact), compare the gain of the model with that of random targeting.


```python
for share in [0.05, 0.1, 0.2, 0.3, 0.5]:
    k = int(share * len(p)); o = np.argsort(-p)[:k]
    model = 24 * yt[o].sum() - 5 * k                                 # 24 = 0.4 x 60: expected gain of a contacted churner; $5 per contact
    chance = 24 * yt.mean() * k - 5 * k                              # expected value with random targeting
    print(f"{share:4.0%} contacted ({k:4d}): gain of the model ${model:7.1f} | gain of random targeting ${chance:7.1f}")
```
<!--output-->
```text
  5% contacted ( 120): gain of the model $ 1776.0 | gain of random targeting $ -195.6
 10% contacted ( 240): gain of the model $ 2832.0 | gain of random targeting $ -391.2
 20% contacted ( 480): gain of the model $ 3456.0 | gain of random targeting $ -782.4
 30% contacted ( 720): gain of the model $ 3120.0 | gain of random targeting $-1173.6
 50% contacted (1200): gain of the model $ 1608.0 | gain of random targeting $-1956.0
```
Random targeting loses money at every budget (each contact costs \$5 and brings in only $24\times0.14=3.4$ dollars on average). The model reaches its maximum around a 20% budget (\$3,456), then declines, since the extra contacts go to customers whose risk is below the break-even threshold.

**Step 3: the noise of the test set.** The AUC of boosting exceeds that of the logistic model by 0.038: is this gap larger than chance? Resample the customers of the test set 300 times (*bootstrap*, volume I, section 3.3.5) and recompute the gap each time, **for both models on the same customers** (a paired comparison).


```python
rng = np.random.default_rng(0); n = len(yt); diffs = []
for _ in range(300):
    i = rng.integers(0, n, n)                                        # resampling of the customers of the test set
    diffs.append(M.roc_auc_score(yt[i], P["boosting"][i]) - M.roc_auc_score(yt[i], P["logistic"][i]))
obs = M.roc_auc_score(yt, P["boosting"]) - M.roc_auc_score(yt, P["logistic"])
print("observed AUC gap:", round(obs, 4), "| 95% interval (paired bootstrap):", np.round(np.percentile(diffs, [2.5, 97.5]), 4))
```
<!--output-->
```text
observed AUC gap: 0.0378 | 95% interval (paired bootstrap): [0.0254 0.05  ]
```
The 95% interval of the AUC gap is $[0.025,\ 0.050]$: it excludes 0, so the advantage of boosting over the logistic model is real, at least on this type of data. *Going further:* redo the exercise for the forest against boosting. The observed gap is 0.009: does the interval contain 0?

### Application 5.4 — Regression: which loss for which decision?

*Section 5.1.10 of the book.* **Goal**: see that the "best" model depends on the metric, and therefore on the decision. A stock must be prepared for each customer's spend over the coming six months. Missing \$1 of demand (a stockout) costs \$3; planning \$1 too much (overstock) costs \$1.

**Step 1: three models, three training losses.** One boosting model trained to minimize the squared error (it predicts the mean), another the absolute error (the median), a third the pinball loss of level 0.75 (the third quartile).


```python
from sklearn.ensemble import HistGradientBoostingRegressor as HGBR
yr = c["spend_6m"]; ytr_r, yte_r = yr.loc[Xtr.index].to_numpy(), yr.loc[Xte.index].to_numpy()
models = {"mean (squared)": HGBR(max_iter=150, random_state=0), "median (absolute)": HGBR(loss="absolute_error", max_iter=150, random_state=0),
          "0.75 quantile": HGBR(loss="quantile", quantile=0.75, max_iter=150, random_state=0)}
pred = {k: np.clip(m.fit(Xtr, ytr_r).predict(Xte), 0, None) for k, m in models.items()}
def pinball(yv, q, tau): return float(np.mean(np.maximum(tau * (yv - q), (tau - 1) * (yv - q))))
for k, q in pred.items():
    print(f"{k:17s} MAE {M.mean_absolute_error(yte_r, q):6.2f}  RMSE {M.mean_squared_error(yte_r, q) ** 0.5:6.2f}  pinball(0.75) {pinball(yte_r, q, 0.75):6.2f}  share of y <= forecast {np.mean(yte_r <= q):.3f}")
```
<!--output-->
```text
mean (squared)    MAE  59.21  RMSE  98.61  pinball(0.75)  29.23  share of y <= forecast 0.612
median (absolute) MAE  55.42  RMSE  97.14  pinball(0.75)  31.41  share of y <= forecast 0.558
0.75 quantile     MAE  67.10  RMSE 104.40  pinball(0.75)  25.94  share of y <= forecast 0.729
```
The median model has the smallest absolute error (\$55.4) and the quantile model the smallest pinball loss of level 0.75 (25.9): each wins on the metric that is its own loss. The exception is the mean model: the median model has a slightly better RMSE (97.1 against 98.6). The gap is small, and training on a loss does not guarantee the best score for that loss on new data. The quantile model has the **worst** absolute error (\$67.1), and it is not biased "by mistake": it deliberately aims at the third quartile; 72.9% of the customers spend less than its forecast (the target is 75%).

**Step 2: the loss that matters, the cost of the stock.** A stockout costs three times as much as an overstock: the optimal level is the quantile of level $\tau=\dfrac{c_{\text{stockout}}}{c_{\text{stockout}}+c_{\text{overstock}}}=0.75$ (this is the "newsvendor" problem).


```python
c_stockout, c_overstock = 3.0, 1.0            # missing $1 of demand costs $3; planning $1 too much costs $1
print("optimal level tau = c_stockout / (c_stockout + c_overstock) =", c_stockout / (c_stockout + c_overstock))
for k, q in pred.items():
    cost = np.mean(np.where(yte_r > q, c_stockout * (yte_r - q), c_overstock * (q - yte_r)))
    print(f"{k:17s} average cost per customer: ${cost:6.2f}")
```
<!--output-->
```text
optimal level tau = c_stockout / (c_stockout + c_overstock) = 0.75
mean (squared)    average cost per customer: $116.92
median (absolute) average cost per customer: $125.64
0.75 quantile     average cost per customer: $103.75
```
The average cost per customer is **\$103.8** with the quantile model, against **\$116.9** with the mean model and **\$125.6** with the median model: an 11% saving compared with the mean model, although this model has the worst absolute error of the list. The right model is the one whose **loss is the loss of the decision**.

### Application 5.5 — Diagnosing and repairing calibration

*Sections 5.2.1 to 5.2.6 of the book.* **Goal**: measure the calibration of several models, repair a weighted logistic model, and put a dollar figure on the cost of bad calibration.

**Step 1: diagnosis.** Add the weighted logistic model (`class_weight="balanced"`) to the three models, then display the Brier score, the ECE and the mean predicted probability. Finally, look at the reliability diagram of the forest as a table.


```python
def reliability(yv, pv, n_bins=10):
    groups = np.array_split(np.argsort(pv), n_bins)                  # bins of equal size
    return np.array([[pv[g].mean(), yv[g].mean(), len(g)] for g in groups])
def ece(yv, pv, n_bins=10):
    t = reliability(yv, pv, n_bins); return float(np.sum(t[:, 2] * np.abs(t[:, 0] - t[:, 1])) / t[:, 2].sum())

lr_weighted = LogisticRegression(max_iter=3000, class_weight="balanced").fit(sc.transform(Xtr), ytr)
P["weighted logistic"] = lr_weighted.predict_proba(sc.transform(Xte))[:, 1]
for k, pk in P.items():
    print(f"{k:21s} Brier {M.brier_score_loss(yt, pk):.4f}  ECE {ece(yt, pk):.4f}  mean probability {pk.mean():.3f}")
print(pd.DataFrame(reliability(yt, P["forest"]), columns=["mean prob.", "observed rate", "size"]).round(3).to_string(index=False))
```
<!--output-->
```text
logistic              Brier 0.0872  ECE 0.0120  mean probability 0.136
forest                Brier 0.0808  ECE 0.0314  mean probability 0.139
boosting              Brier 0.0758  ECE 0.0137  mean probability 0.128
weighted logistic     Brier 0.1542  ECE 0.2087  mean probability 0.349
 mean prob.  observed rate  size
      0.003          0.004 240.0
      0.011          0.000 240.0
      0.022          0.008 240.0
      0.040          0.033 240.0
      0.062          0.038 240.0
      0.093          0.079 240.0
      0.135          0.100 240.0
      0.193          0.150 240.0
      0.284          0.317 240.0
      0.543          0.675 240.0
```
The weighted logistic model ranks well (see its AUC in the book) but announces 35% of churners on average when there are 14%: Brier score of 0.154, ECE of 0.209. The forest is underconfident: in the last bin, it announces 54% for 68% observed.

**Step 2: Platt scaling and isotonic regression, fitted on the calibration set.**


```python
from sklearn.isotonic import IsotonicRegression
def logit(s): s = np.clip(s, 1e-4, 1 - 1e-4); return np.log(s / (1 - s)).reshape(-1, 1)

yc = yca.to_numpy(); s_cal = lr_weighted.predict_proba(sc.transform(Xca))[:, 1]       # calibrate on the CALIBRATION set
platt = LogisticRegression(C=1e6, max_iter=1000).fit(logit(s_cal), yc)
iso = IsotonicRegression(out_of_bounds="clip").fit(s_cal, yc)
s_te = P["weighted logistic"]
versions = {"raw": s_te, "Platt": platt.predict_proba(logit(s_te))[:, 1], "isotonic": iso.predict(s_te)}
for k, pk in versions.items(): print(f"{k:11s} Brier {M.brier_score_loss(yt, pk):.4f}  ECE {ece(yt, pk):.4f}")
print("Platt: slope", round(float(platt.coef_[0, 0]), 3), "| intercept", round(float(platt.intercept_[0]), 3), "| ln(pi/(1-pi)) =", round(float(np.log(ytr.mean() / (1 - ytr.mean()))), 3))
```
<!--output-->
```text
raw         Brier 0.1542  ECE 0.2087
Platt       Brier 0.0881  ECE 0.0145
isotonic    Brier 0.0887  ECE 0.0191
Platt: slope 1.063 | intercept -1.789 | ln(pi/(1-pi)) = -1.812
```
Both methods bring the Brier score from 0.154 down to 0.088-0.089 (that of an ordinary logistic model is 0.087) and the ECE from 0.209 down to 0.014-0.019. The Platt intercept, $-1.789$, is close to $\ln\frac{\pi}{1-\pi}=-1.812$: without being told, the method found the prevalence shift created by the class weights (exercise 5.8).

**Step 3: what this changes for the decision.** Apply the theoretical threshold of application 5.1 ($0.208$) to the raw probabilities, then to the recalibrated ones.


```python
t_th = 5 / (0.4 * 60)                       # theoretical threshold of the campaign (application 5.1): valid for CALIBRATED probabilities
for k, pk in versions.items():
    print(f"{k:11s} contacts {int((pk >= t_th).sum()):4d}  net gain ${net_gain(pk, t_th):8.1f}")
```
<!--output-->
```text
raw         contacts 1363  net gain $   937.0
Platt       contacts  589  net gain $  2671.0
isotonic    contacts  571  net gain $  2617.0
```
With the raw probabilities, the theoretical threshold leads to contacting **1,363 customers** and brings in only **\$937**; with the Platt-recalibrated probabilities, 589 customers and **\$2,671** (571 customers and \$2,617 for the isotonic version). Yet Platt scaling does not change the ranking of the customers at all: bad calibration cost more than \$1,700 **without the AUC moving**.

### Application 5.6 — Three importances, three questions

*Sections 5.3.2 and 5.3.6 of the book.* **Goal**: compare permutation importance, the mean of the absolute SHAP values and the "gain" importance of LightGBM, and understand why they differ.

**Step 1: the three measures in a single table.**


```python
import lightgbm as lgb, shap
from sklearn.inspection import permutation_importance
mg = lgb.LGBMClassifier(n_estimators=150, learning_rate=0.05, num_leaves=15, min_child_samples=40, subsample=0.8, subsample_freq=1,
                        colsample_bytree=0.8, random_state=0, verbose=-1, n_jobs=1).fit(Xtr, ytr)
perm = permutation_importance(mg, Xte, yte, scoring="roc_auc", n_repeats=5, random_state=0, n_jobs=1).importances_mean
sv = shap.TreeExplainer(mg).shap_values(Xte.iloc[:500]); sv = sv[1] if isinstance(sv, list) else sv
gain = mg.booster_.feature_importance("gain")
tab = pd.DataFrame({"permutation": perm, "mean SHAP": np.abs(sv).mean(axis=0), "gain (share)": gain / gain.sum()}, index=Xte.columns)
print(tab.sort_values("mean SHAP", ascending=False).head(8).round(4).to_string())
```
<!--output-->
```text
                      permutation  mean SHAP  gain (share)
age                        0.0655     0.6834        0.1962
spend_12m                  0.0403     0.6476        0.1271
recency_days               0.0612     0.5583        0.1909
promo_share                0.0200     0.2780        0.0744
average_satisfaction       0.0409     0.2666        0.1380
orders_12m                 0.0072     0.2179        0.0402
loyalty_program            0.0088     0.2036        0.0281
email_open_rate           -0.0008     0.1394        0.0347
```
Age and recency are in the top three for all three measures; annual spend, 2nd for SHAP, is only 4th for the other two, just behind satisfaction. But look at `email_open_rate`: its permutation importance is negative (−0.0008, that is, zero up to noise), while its mean SHAP contribution (0.139) and its share of the gain (3.5%) are substantial.

**Step 2: the ranks.**


```python
ranks = tab.rank(ascending=False)
print(ranks.corr(method="spearman").round(3))
print(ranks.loc[["email_open_rate", "average_order", "tenure_months"]].astype(int))
```
<!--output-->
```text
              permutation  mean SHAP  gain (share)
permutation         1.000      0.642         0.618
mean SHAP           0.642      1.000         0.951
gain (share)        0.618      0.951         1.000
                 permutation  mean SHAP  gain (share)
email_open_rate           47          8             7
average_order             45         10            10
tenure_months             11         11             8
```
The two measures that look **inside the model** (SHAP and gain) agree almost perfectly (Spearman rank correlation 0.951); permutation, which measures the **loss of performance on the test set**, agrees less with them (0.64 and 0.62). The clearest gap: `email_open_rate`, 7th or 8th for the first two measures and 47th for permutation. Each measure answers its own question.

**Step 3: correlated features share the importance.** Add to `recency_days` a noisy copy (standard deviation of the noise: 0, 15, then 50 days) and measure the permutation importance of the original and of the copy.


```python
for noise in [0, 15, 50]:
    rng = np.random.default_rng(0)                                   # same seed for each noise level
    A, B = Xtr.copy(), Xte.copy()
    A["copy"] = A["recency_days"] + rng.normal(0, noise, len(A)); B["copy"] = B["recency_days"] + rng.normal(0, noise, len(B))
    m = lgb.LGBMClassifier(n_estimators=150, learning_rate=0.05, num_leaves=15, min_child_samples=40, subsample=0.8, subsample_freq=1,
                           colsample_bytree=0.8, random_state=0, verbose=-1, n_jobs=1).fit(A, ytr)
    imp = pd.Series(permutation_importance(m, B, yte, scoring="roc_auc", n_repeats=5, random_state=0, n_jobs=1).importances_mean, index=B.columns)
    print(f"noise of {noise:2d} days: recency {imp['recency_days']:.4f}  copy {imp['copy']:.4f}  sum {imp['recency_days'] + imp['copy']:.4f}")
```
<!--output-->
```text
noise of  0 days: recency 0.0551  copy -0.0002  sum 0.0549
noise of 15 days: recency 0.0189  copy 0.0126  sum 0.0315
noise of 50 days: recency 0.0330  copy 0.0026  sum 0.0356
```
Without noise (an exact copy), LightGBM uses in practice only one of the two columns: recency keeps 0.0551 and the copy gets 0. With a noise of 15 days, the importance is **shared** (0.0189 and 0.0126) and the sum (0.0315) is well below the importance of recency alone (0.0612 in the book). With a noise of 50 days, the copy counts for little by itself (0.0026), yet its presence is enough to bring the importance of the original down to 0.0330. The moral: the way importance is **split** between similar features is neither stable nor interpretable on its own.

### Application 5.7 — Explaining one customer: SHAP, LIME and stability

*Sections 5.3.4 to 5.3.6 of the book.* **Goal**: explain an individual prediction in several ways, and check what is exact and what is approximate.

**Step 1: SHAP and efficiency.** Choose a customer whose predicted risk is close to 55%.


```python
pm = mg.predict_proba(Xte)[:, 1]; idx = int(np.argsort(np.abs(pm - 0.55))[0])     # a customer whose predicted risk is close to 55%
phi = shap.TreeExplainer(mg).shap_values(Xte.iloc[[idx]]); phi = (phi[1] if isinstance(phi, list) else phi)[0]
top = np.argsort(-np.abs(phi))[:5]
print("customer", idx, "| predicted probability", round(float(pm[idx]), 3), "| observed churn", int(yte.iloc[idx]))
print([(Xte.columns[j], round(float(phi[j]), 3), float(Xte.iloc[idx, j])) for j in top])
base = float(np.ravel(shap.TreeExplainer(mg).expected_value)[-1])
print("base + sum of the SHAP values =", round(base + phi.sum(), 4), "| raw output of the model =", round(float(mg.predict(Xte.iloc[[idx]], raw_score=True)[0]), 4))
```
<!--output-->
```text
customer 961 | predicted probability 0.548 | observed churn 0
[('age', 1.019, 26.0), ('recency_days', 0.848, 365.0), ('promo_share', 0.622, 0.804), ('spend_12m', 0.565, 0.0), ('average_satisfaction', -0.485, 5.0)]
base + sum of the SHAP values = 0.1945 | raw output of the model = 0.1945
```
Customer number 961 has a risk of 0.548 (in the end, they stayed). Their five strongest contributions: age (26, $+1.02$), a recency of 365 days, that is, no order for a year ($+0.85$), a promotion share of 80% ($+0.62$), an annual spend of zero ($+0.57$), and a satisfaction of 5, which lowers the risk ($-0.49$). The base value plus the sum of the 47 contributions gives back the raw output of the model, 0.1945 in log-odds: this is Shapley efficiency, and it is exact.

**Step 2: the instability of LIME depends on the number of samples.** For 300, 1,500 and 6,000 fictitious customers, run LIME with five seeds and measure the overlap of the five most important features.


```python
from lime.lime_tabular import LimeTabularExplainer
def vars_lime(seed, n_samples):
    ex = LimeTabularExplainer(Xtr.to_numpy(), feature_names=list(Xtr.columns), mode="classification", random_state=seed)
    e = ex.explain_instance(Xte.iloc[idx].to_numpy(), mg.predict_proba, num_features=5, num_samples=n_samples)
    return {max((v for v in Xtr.columns if v in t), key=len) for t, _ in e.as_list()}      # longest match: "age" is also part of "average_order"
for n_samples in [300, 1500, 6000]:
    sets = [vars_lime(g, n_samples) for g in range(5)]
    jac = [len(sets[i] & sets[j]) / len(sets[i] | sets[j]) for i in range(5) for j in range(i + 1, 5)]
    print(f"{n_samples:5d} samples: mean overlap {np.mean(jac):.2f}, minimum {min(jac):.2f}")
```
<!--output-->
```text
  300 samples: mean overlap 0.63, minimum 0.43
 1500 samples: mean overlap 0.80, minimum 0.67
 6000 samples: mean overlap 1.00, minimum 1.00
```
With 300 samples, the mean overlap (Jaccard index) between two seeds is 63% (minimum 43%); with 1,500, 80% (minimum 67%); with 6,000, **100%**. LIME becomes stable when you give it enough samples; the price is computing time. A LIME explanation that does not state the number of samples and the seed is not reproducible.

**Step 3: exact Shapley values by enumeration.** For a simple model (a logistic regression on three features, output in log-odds), compute the Shapley values of the same customer by enumerating all the coalitions (with a background of 300 customers), then compare them with the formula $\beta_j(x_j-\bar x_j)$.


```python
cols = ["recency_days", "satisfaction_missing", "support_tickets_12m"]
m3 = LogisticRegression(max_iter=1000).fit(Xtr[cols], ytr)
background = Xtr[cols].sample(300, random_state=0).to_numpy(); x0 = Xte[cols].iloc[idx].to_numpy()
def v(S):                                    # value of a coalition S: set the features of S to the customer's values, the others follow the background
    Z = background.copy(); Z[:, list(S)] = x0[list(S)]
    return float((Z @ m3.coef_[0] + m3.intercept_[0]).mean())
phi_exact = [sum(math.factorial(len(S)) * math.factorial(2 - len(S)) / 6 * (v(S + (j,)) - v(S))
                 for r in range(3) for S in itertools.combinations([k for k in range(3) if k != j], r)) for j in range(3)]
print("exact Shapley:", np.round(phi_exact, 4), "| formula beta_j (x_j - mean):", np.round(m3.coef_[0] * (x0 - background.mean(axis=0)), 4))
```
<!--output-->
```text
exact Shapley: [ 1.6919  0.0497 -0.1831] | formula beta_j (x_j - mean): [ 1.6919  0.0497 -0.1831]
```
The two calculations agree to the last digit (1.6919, 0.0497 and −0.1831): for a linear model, the Shapley value of a feature is exactly its coefficient times the customer's deviation from the mean (exercise 5.10).

### Application 5.8 — A fairness audit on the real credit dataset

*Sections 5.4.1 to 5.4.4 of the book.* **Goal**: audit a default model by group, measure the uncertainty of the gaps, then test fairness "through unawareness". The data are **real** (UCI, CC0 license) and the study is a methodological illustration (see the warning in section 5.4.1).

**Step 1: the model.**


```python
cr = pd.read_csv("data/credit_default.csv")
cr["age_group"] = pd.cut(cr["age"], [0, 29, 44, 200], labels=["under 30", "30 to 44", "45 and over"]).astype(str)
cr["sex_label"] = cr["sex"].map({1: "male", 2: "female"})
vars_with = [k for k in cr.columns if k not in ("default", "age_group", "sex_label")]
tr, te = train_test_split(cr, test_size=0.3, random_state=0, stratify=cr["default"])
m_with = HistGradientBoostingClassifier(max_iter=150, random_state=0).fit(tr[vars_with], tr["default"])
s = m_with.predict_proba(te[vars_with])[:, 1]; y5 = te["default"].to_numpy(); t_alert = float(np.quantile(s, 0.75))
print(cr.shape, "| default rate", round(cr["default"].mean(), 4), "| test AUC", round(M.roc_auc_score(y5, s), 4), "| threshold (25% of alerts)", round(t_alert, 3))
```
<!--output-->
```text
(30000, 26) | default rate 0.2212 | test AUC 0.7765 | threshold (25% of alerts) 0.271
```
The dataset has 30,000 customers and 26 columns (24 original ones plus two group columns), with a default rate of 22.1%. The model reaches an AUC of 0.7765; we flag the riskiest 25% of the cases (score above 0.271).

**Step 2: the audit by group.**


```python
def by_group(score, y, g, t):
    rows = {}
    for name in np.unique(g):
        m = g == name; al = score[m] >= t; yy = y[m]
        tp, fp = (al & (yy == 1)).sum(), (al & (yy == 0)).sum(); fn, tn = (~al & (yy == 1)).sum(), (~al & (yy == 0)).sum()
        rows[name] = dict(size=int(m.sum()), default_rate=yy.mean(), alert_rate=al.mean(), recall=tp / (tp + fn), false_alarms=fp / (fp + tn), precision=tp / (tp + fp))
    return pd.DataFrame(rows).T
for var in ["sex_label", "age_group"]:
    print(by_group(s, y5, te[var].to_numpy(), t_alert).round(3).to_string(), "\n")
```
<!--output-->
```text
          size  default_rate  alert_rate  recall  false_alarms  precision
female  5353.0         0.206       0.234   0.571         0.147      0.502
male    3647.0         0.244       0.273   0.574         0.176      0.513 

               size  default_rate  alert_rate  recall  false_alarms  precision
30 to 44     4497.0         0.212       0.234   0.533         0.154      0.483
45 and over  1618.0         0.255       0.279   0.610         0.165      0.559
under 30     2885.0         0.216       0.258   0.608         0.162      0.509 
```
By sex, the recall is almost identical (0.571 for women and 0.574 for men), but the alert rate (0.234 against 0.273) and the false alarm rate (0.147 against 0.176) differ. By age, the recall ranges from 0.533 (30 to 44) to 0.61 (the other two classes).

**Step 3: are the gaps larger than the noise?** Resample the 9,000 cases of the test set 300 times and recompute the largest gaps by sex.


```python
def gaps(score, y, g, t):
    tab = by_group(score, y, g, t); return np.array([np.ptp(tab["alert_rate"]), np.ptp(tab["recall"])])
g_sex = te["sex_label"].to_numpy(); rng = np.random.default_rng(0); n = len(y5); b = []
for _ in range(300):
    i = rng.integers(0, n, n); b.append(gaps(s[i], y5[i], g_sex[i], t_alert))
b = np.array(b); obs = gaps(s, y5, g_sex, t_alert)
print("alert rate gap:", round(obs[0], 3), "95% CI", np.round(np.percentile(b[:, 0], [2.5, 97.5]), 3), "| recall gap:", round(obs[1], 3), "95% CI", np.round(np.percentile(b[:, 1], [2.5, 97.5]), 3))
```
<!--output-->
```text
alert rate gap: 0.039 95% CI [0.023 0.057] | recall gap: 0.003 95% CI [0.001 0.053]
```
The gap in alert rate (0.039) has a 95% interval of $[0.023,\ 0.057]$: it is solidly positive. The gap in recall (0.003) has an interval of $[0.001,\ 0.053]$: equal opportunity is "almost achieved" on the sample, but **the data do not let us rule out** a gap of about 5 points. (A largest gap between groups is always positive by construction: its bootstrap interval never contains 0.)

**Step 4: removing sex, and looking for proxies.**


```python
vars_without = [k for k in vars_with if k != "sex"]
m_without = HistGradientBoostingClassifier(max_iter=150, random_state=0).fit(tr[vars_without], tr["default"])
s2 = m_without.predict_proba(te[vars_without])[:, 1]; t2 = float(np.quantile(s2, 0.75))
print("AUC without sex:", round(M.roc_auc_score(y5, s2), 4), "| gaps (alert, recall) without sex:", np.round(gaps(s2, y5, g_sex, t2), 4), "| with:", np.round(obs, 4))
from sklearn.model_selection import cross_val_predict
proxy = cross_val_predict(HistGradientBoostingClassifier(max_iter=100, random_state=0), cr[vars_without], (cr["sex"] == 2).astype(int), cv=3, method="predict_proba")[:, 1]
print("AUC for recovering sex from the other variables:", round(M.roc_auc_score((cr["sex"] == 2).astype(int), proxy), 4))
```
<!--output-->
```text
AUC without sex: 0.7741 | gaps (alert, recall) without sex: [0.0301 0.0009] | with: [0.0393 0.0029]
AUC for recovering sex from the other variables: 0.6441
```
Without the sex variable, the AUC goes from 0.7765 to 0.7741; the gaps in alert rate and recall by sex go from (0.0393, 0.0029) to (0.0301, 0.0009): they shrink a little without disappearing. And the other variables are enough to recover sex with an AUC of 0.644: they are proxies for it.

### Application 5.9 — Thresholds by group, and what they cost

*Section 5.4.5 of the book.* **Goal**: compare three decision policies (single threshold, equal opportunity, demographic parity) on sex and on age, with a cost of errors (a missed default costs 5, a false alarm 1).

**Step 1: the three policies.**


```python
def policy(score, y, g, mode, t0):
    target = ((score >= t0) & (y == 1)).sum() / (y == 1).sum(); al = np.zeros(len(y), dtype=bool)
    for name in np.unique(g):
        m = g == name
        if mode == "single": t = t0
        elif mode == "opportunity": t = np.quantile(score[m & (y == 1)], 1 - target)     # same recall in all groups
        else: t = np.quantile(score[m], 0.75)                                            # same alert rate (25%) in all groups
        al[m] = score[m] >= t
    return al
c_fn, c_fp = 5.0, 1.0
for var in ["sex_label", "age_group"]:
    g = te[var].to_numpy()
    for mode in ["single", "opportunity", "parity"]:
        al = policy(s, y5, g, mode, t_alert); tab = by_group(al.astype(float), y5, g, 0.5)
        cost = (c_fn * (~al & (y5 == 1)).sum() + c_fp * (al & (y5 == 0)).sum()) / len(y5) * 1000
        print(f"{var:10s} {mode:11s} cost {cost:6.1f} | gaps: alert {np.ptp(tab['alert_rate']):.3f}  recall {np.ptp(tab['recall']):.3f}  precision {np.ptp(tab['precision']):.3f}  false alarms {np.ptp(tab['false_alarms']):.3f}")
```
<!--output-->
```text
sex_label  single      cost  596.1 | gaps: alert 0.039  recall 0.003  precision 0.011  false alarms 0.030
sex_label  opportunity cost  597.0 | gaps: alert 0.036  recall 0.001  precision 0.016  false alarms 0.025
sex_label  parity      cost  594.9 | gaps: alert 0.000  recall 0.040  precision 0.052  false alarms 0.009
age_group  single      cost  596.1 | gaps: alert 0.044  recall 0.077  precision 0.076  false alarms 0.011
age_group  opportunity cost  601.1 | gaps: alert 0.036  recall 0.002  precision 0.143  false alarms 0.054
age_group  parity      cost  598.3 | gaps: alert 0.000  recall 0.051  precision 0.121  false alarms 0.031
```
These are the results of the table in 5.4.5. For age, for example, equal opportunity brings the recall gap from 0.077 down to 0.002, but raises the precision gap from 0.076 to 0.143 and the false alarm gap from 0.011 to 0.054. The average cost (595 to 601 per 1,000 cases) varies little.

**Step 2: other groups, and the trap of small sizes.**


```python
te2 = te.copy()
te2["marital_status"] = te2["marriage"].map({1: "married", 2: "single"}).fillna("other")
te2["education_level"] = te2["education"].map({1: "graduate school", 2: "university", 3: "high school"}).fillna("other")
for var in ["marital_status", "education_level"]:
    print(by_group(s, y5, te2[var].to_numpy(), t_alert).round(3).to_string(), "\n")
```
<!--output-->
```text
           size  default_rate  alert_rate  recall  false_alarms  precision
married  4098.0         0.241       0.268   0.578         0.169      0.520
other     122.0         0.197       0.221   0.500         0.153      0.444
single   4780.0         0.205       0.235   0.569         0.149      0.495 

                   size  default_rate  alert_rate  recall  false_alarms  precision
graduate school  3170.0         0.190       0.216   0.564         0.134      0.496
high school      1450.0         0.268       0.300   0.624         0.182      0.556
other             139.0         0.108       0.043   0.133         0.032      0.333
university       4241.0         0.232       0.265   0.564         0.174      0.495 
```
By marital status, the alert rates (0.235 for single people, 0.268 for married people) follow the default rates (0.205 and 0.241). By education level, the "high school" customers have the highest default rate (0.268). The "other" group (139 customers, 10.8% of defaults, recall 0.133) is too small for its rates to be interpretable: **a gap measured on a handful of positive cases (15 here) is essentially noise**, and a serious audit says so.

### Application 5.10 — Conformal prediction: classification and regression

*Sections 5.5.1 to 5.5.6 of the book.* **Goal**: build prediction sets with a guarantee, see that the guarantee is marginal, check it by simulation for two models and several calibration sizes, then move on to regression.

**Step 1: LAC sets and the Mondrian correction.** (LAC is the global method of the book, with a single quantile for all customers.)


```python
alpha = 0.10
def q_conf(sc_, alpha):
    sc_ = np.sort(sc_); k = int(np.ceil((len(sc_) + 1) * (1 - alpha)))          # k-th smallest score, k = ceil((n+1)(1-alpha))
    return float(sc_[k - 1]) if k <= len(sc_) else float("inf")
pcal, ptest = gb.predict_proba(Xca), gb.predict_proba(Xte); ycal = yca.to_numpy()
s_cal = 1 - pcal[np.arange(len(ycal)), ycal]; q = q_conf(s_cal, alpha)
sets = (1 - ptest) <= q; cover = sets[np.arange(len(yt)), yt]
print("q =", round(q, 4), "| coverage", round(cover.mean(), 4), "| churners", round(cover[yt == 1].mean(), 4), "| stayers", round(cover[yt == 0].mean(), 4), "| mean size", round(sets.sum(1).mean(), 3))
qk = [q_conf(s_cal[ycal == k], alpha) for k in (0, 1)]                            # Mondrian: one quantile per class
sets_m = np.column_stack([(1 - ptest[:, 0]) <= qk[0], (1 - ptest[:, 1]) <= qk[1]]); cm = sets_m[np.arange(len(yt)), yt]
print("Mondrian: churners", round(cm[yt == 1].mean(), 4), "| stayers", round(cm[yt == 0].mean(), 4), "| mean size", round(sets_m.sum(1).mean(), 3))
```
<!--output-->
```text
q = 0.5221 | coverage 0.9025 | churners 0.4955 | stayers 0.969 | mean size 1.006
Mondrian: churners 0.9021 | stayers 0.9157 | mean size 1.213
```
The overall coverage is 90.25%, but it is only 49.6% for the churners. With one quantile per class (Mondrian), it becomes valid within each class (90.2% and 91.6%) at the price of slightly larger sets (1.21 classes on average against 1.01).

**Step 2: the guarantee does not depend on the model.** Draw a calibration set of $n$ customers from the pool (calibration + test) 400 times and measure the coverage on the others, for boosting then for logistic regression, to be compared with the theoretical Beta distribution.


```python
from scipy.stats import beta as beta_
def simulate(scores, n_cal, reps=400, seed=1):
    rng = np.random.default_rng(seed); cov = []
    for _ in range(reps):
        perm = rng.permutation(len(scores)); q = q_conf(scores[perm[:n_cal]], alpha); cov.append((scores[perm[n_cal:]] <= q).mean())
    return np.mean(cov), np.std(cov)
yy = np.concatenate([ycal, yt]); Z = pd.concat([Xca, Xte])
pools = {"boosting": gb.predict_proba(Z), "logistic": lr.predict_proba(sc.transform(Z))}
for name, pp in pools.items():
    sp = 1 - pp[np.arange(len(yy)), yy]
    for n_cal in [50, 100, 300, 1000]:
        m_, sd_ = simulate(sp, n_cal); k = int(np.ceil((n_cal + 1) * (1 - alpha))); th = beta_(k, n_cal + 1 - k)
        print(f"{name:10s} n = {n_cal:4d}: coverage {m_:.4f} (standard deviation {sd_:.4f}) | theory {th.mean():.4f} ({th.std():.4f})")
```
<!--output-->
```text
boosting   n =   50: coverage 0.9009 (standard deviation 0.0416) | theory 0.9020 (0.0412)
boosting   n =  100: coverage 0.8994 (standard deviation 0.0303) | theory 0.9010 (0.0296)
boosting   n =  300: coverage 0.9001 (standard deviation 0.0171) | theory 0.9003 (0.0172)
boosting   n = 1000: coverage 0.8998 (standard deviation 0.0104) | theory 0.9001 (0.0095)
logistic   n =   50: coverage 0.9030 (standard deviation 0.0400) | theory 0.9020 (0.0412)
logistic   n =  100: coverage 0.9000 (standard deviation 0.0294) | theory 0.9010 (0.0296)
logistic   n =  300: coverage 0.9004 (standard deviation 0.0175) | theory 0.9003 (0.0172)
logistic   n = 1000: coverage 0.8998 (standard deviation 0.0105) | theory 0.9001 (0.0095)
```
For both models, the mean coverage is 90% to within 0.3 points, **whatever the size $n$** of the calibration set, and the standard deviation sticks to the theory (0.0416 against 0.0412 for $n=50$; 0.0171 against 0.0172 for $n=300$). The model matters for the **size of the sets**, not for the validity. (At $n=1{,}000$, the observed standard deviation, 0.0104, is slightly larger than the theoretical one, 0.0095: the remaining test set has only 3,800 customers, and its own fluctuations add up.)

**Step 3: regression, constant width against CQR.**


```python
yr = c["spend_6m"]; ytr_r, ycal_r, yte_r = (yr.loc[X_.index].to_numpy() for X_ in (Xtr, Xca, Xte))
reg = HGBR(max_iter=150, random_state=0).fit(Xtr, ytr_r)
q_r = q_conf(np.abs(ycal_r - reg.predict(Xca)), alpha); mu = reg.predict(Xte); lo, hi = np.maximum(mu - q_r, 0), mu + q_r
gl, gh = (HGBR(loss="quantile", quantile=a, max_iter=150, random_state=0).fit(Xtr, ytr_r) for a in (alpha / 2, 1 - alpha / 2))
q_c = q_conf(np.maximum(gl.predict(Xca) - ycal_r, ycal_r - gh.predict(Xca)), alpha)
lo2, hi2 = np.maximum(gl.predict(Xte) - q_c, 0), gh.predict(Xte) + q_c
tert = pd.qcut(mu, 3, labels=["low", "medium", "high"])
for name, (l, h) in {"constant width": (lo, hi), "CQR": (lo2, hi2)}.items():
    ok = (yte_r >= l) & (yte_r <= h)
    print(f"{name:18s} coverage {ok.mean():.3f}  mean width {np.mean(h - l):6.1f}  by third of the forecast:", {t: round(float(ok[tert == t].mean()), 3) for t in tert.categories})
```
<!--output-->
```text
constant width     coverage 0.910  mean width  210.1  by third of the forecast: {'low': 0.994, 'medium': 0.975, 'high': 0.76}
CQR                coverage 0.910  mean width  185.3  by third of the forecast: {'low': 0.922, 'medium': 0.916, 'high': 0.892}
```
Both methods cover 91% of the customers, but conformalized quantile regression is narrower on average (\$185 against \$210) and much more even: its coverage by third of the forecast is 0.92, 0.92 and 0.89, against 0.99, 0.98 and 0.76 for the constant-width intervals.

## Exercises

### Exercise 5.1 ⭐ — A confusion matrix by hand (section 5.1.2)

Out of 1,000 customers, 75 are going to leave. The model issues 60 alerts, 45 of which are correct.
1. Complete the confusion matrix.
2. Compute the accuracy, the precision, the recall, the specificity, the $F_1$, the $F_2$ and the Matthews coefficient.
3. Compare the accuracy with that of the "nobody leaves" model.

### Exercise 5.2 ⭐ — $F_\beta$ measures (section 5.1.2)

A model has a precision of 0.8 and a recall of 0.5. Compute $F_1$, $F_2$ and $F_{0.5}$. Missing a churner costs four times as much as a false alarm: which of the three measures is the most consistent with this situation? Why does it not replace a cost calculation?

### Exercise 5.3 ⭐⭐ — The AUC through pairs (section 5.1.4)

Four customers who leave have the scores 0.9, 0.8, 0.55 and 0.4. Five customers who stay have the scores 0.7, 0.5, 0.4, 0.2 and 0.1.
1. How many (churner, stayer) pairs are there?
2. Compute the AUC as the proportion of correctly ordered pairs (a tie counts for half a pair).
3. Give the points $(\mathrm{FPR},\mathrm{TPR})$ of the ROC curve and recover the AUC with trapezoids.

### Exercise 5.4 ⭐⭐ — ROC against precision-recall (section 5.1.5)

A detector has a recall of 0.8 and a false alarm rate of 0.1. Express its precision as a function of the prevalence $\pi$, then compute it for $\pi=10\%$, $1\%$ and $0.1\%$. What happens to the ROC point? What does this imply for the choice between the AUC and the AP?

### Exercise 5.5 ⭐⭐ — The threshold from the costs, and calibration (section 5.1.7)

A campaign costs \$8 per contact, succeeds with probability 0.25 and brings in \$120 per success.
1. What is the theoretical threshold?
2. The model announces probabilities that are **twice too large**. What happens if we apply the threshold of question 1 to these probabilities? Which threshold should we apply? Check on the boosting probabilities (test set).

### Exercise 5.6 ⭐ — Log loss and Brier score (section 5.1.6)

Five predictions $\hat p=(0.9,\ 0.8,\ 0.3,\ 0.6,\ 0.1)$ for the outcomes $y=(1,\ 1,\ 0,\ 1,\ 0)$. Compute the log loss and the Brier score, then the Brier score of the constant model, and the "skill score" of the model.

### Exercise 5.7 ⭐⭐ — The ECE by hand (section 5.2.1)

Four bins of 100 customers: mean predicted probability 0.05, 0.20, 0.50, 0.80; observed churn rates 0.08, 0.15, 0.60, 0.70. Compute the ECE. In which bins is the model optimistic (it underestimates the risk of churn) or pessimistic? Which differences are plausibly due to chance?

### Exercise 5.8 ⭐⭐⭐ — Class weights and the shift of the intercept (section 5.2.6)

Show that if a logistic regression is trained with weights that give each class half of the total weight, the intercept is shifted by $-\ln\frac{\pi}{1-\pi}$ relative to that of an unweighted model, and the slopes are unchanged. Check by simulation.

### Exercise 5.9 ⭐⭐ — Shapley values by hand (section 5.3.5)

Three features A, B, C have the coalition values $v(\varnothing)=0$, $v(A)=10$, $v(B)=20$, $v(C)=0$, $v(AB)=40$, $v(AC)=10$, $v(BC)=20$, $v(ABC)=45$.
1. Compute the Shapley values of A, B and C by listing the six orders of arrival.
2. Check efficiency.
3. Feature C brings nothing on its own: why is it not a "null player"?

### Exercise 5.10 ⭐⭐⭐ — SHAP for a linear model (section 5.3.6)

For $f(x)=\beta_0+\sum_j\beta_jx_j$ and independent features, show that the Shapley value of feature $j$ (in the version "absent features are replaced by their distribution") is $\varphi_j=\beta_j\,(x_j-E[X_j])$. Check on $\beta=(2,-1,0.5)$, $x=(3,0,2)$.

### Exercise 5.11 ⭐⭐ — The fairness criteria (section 5.4.2)

Two groups have the following confusion matrices (TP, FP, FN, TN): group A: (40, 20, 20, 120); group B: (30, 10, 30, 230). For each one, compute the default rate, the alert rate, the recall, the false alarm rate and the precision. Which of the criteria (demographic parity, equal opportunity, predictive parity, equal false alarm rates) are satisfied?

### Exercise 5.12 ⭐⭐⭐ — The impossibility (section 5.4.4)

Prove the identity $\mathrm{FPR}=\dfrac{p}{1-p}\cdot\dfrac{1-\mathrm{PPV}}{\mathrm{PPV}}\cdot(1-\mathrm{FNR})$. Application: two groups have the same precision (0.6) and the same recall (0.5) but prevalences of 30% and 10%. What false alarm rates does this imply? What do you conclude?

### Exercise 5.13 ⭐⭐ — The conformal quantile (section 5.5.2)

Nineteen calibration scores (sorted): 0.02, 0.05, 0.07, 0.09, 0.12, 0.15, 0.18, 0.21, 0.25, 0.29, 0.33, 0.38, 0.41, 0.46, 0.52, 0.58, 0.66, 0.74, 0.91.
1. Compute $\hat q$ for $\alpha=0.10$, then for $\alpha=0.20$.
2. A customer has a probability of churn of 0.30 (score $1-\hat p_y$ for each class). Give their prediction set in both cases.
3. What becomes of $\hat q$ with only 8 scores and $\alpha=0.10$? Interpret.

### Exercise 5.14 ⭐⭐⭐ — The distribution of the coverage (section 5.5.3)

If the scores are continuous, show that, **conditionally on the calibration set**, the coverage of a new score follows a Beta$(k,\,n+1-k)$ distribution as the calibration set varies. Compute its mean and its standard deviation for $n=99$ and $\alpha=0.10$, then check by simulation with uniform scores.

## Solutions

### Solution 5.1

1. TP = 45, FP = 60 − 45 = 15, FN = 75 − 45 = 30, TN = 1,000 − 45 − 15 − 30 = 910.
2. Accuracy $=955/1000=0.955$; precision $=45/60=0.75$; recall $=45/75=0.60$; specificity $=910/925\approx0.984$; $F_1=\dfrac{2\times0.75\times0.6}{1.35}\approx0.667$; $F_2=\dfrac{5\times0.75\times0.6}{4\times0.75+0.6}=0.625$; MCC $=\dfrac{45\times910-15\times30}{\sqrt{60\cdot75\cdot925\cdot940}}\approx0.647$.
3. "Nobody leaves" has an accuracy of $925/1000=0.925$: the model gains only three points of accuracy, although it detects 60% of the churners.


```python
TP, FP, FN, TN = 45, 15, 30, 910
n = TP + FP + FN + TN; P_, R_ = TP / (TP + FP), TP / (TP + FN)
print("accuracy", (TP + TN) / n, "| precision", P_, "| recall", R_, "| specificity", round(TN / (TN + FP), 4), "| majority", (FP + TN) / n)
print("F1", round(2 * P_ * R_ / (P_ + R_), 4), "| F2", round(5 * P_ * R_ / (4 * P_ + R_), 4), "| MCC", round((TP * TN - FP * FN) / math.sqrt((TP + FP) * (TP + FN) * (TN + FP) * (TN + FN)), 4))
```
<!--output-->
```text
accuracy 0.955 | precision 0.75 | recall 0.6 | specificity 0.9838 | majority 0.925
F1 0.6667 | F2 0.625 | MCC 0.6475
```
### Solution 5.2

$F_1=\dfrac{2\times0.8\times0.5}{1.3}\approx0.615$; $F_2=\dfrac{5\times0.8\times0.5}{4\times0.8+0.5}=\dfrac{2}{3.7}\approx0.541$; $F_{0.5}=\dfrac{1.25\times0.8\times0.5}{0.25\times0.8+0.5}=\dfrac{0.5}{0.7}\approx0.714$.

In terms of counts, $F_\beta=\dfrac{(1+\beta^2)\,TP}{(1+\beta^2)\,TP+\beta^2\,FN+FP}$: a missed churner weighs $\beta^2$ times as much as a false alarm. If missing a churner costs four times as much as a false alarm, $\beta=2$ (that is, $\beta^2=4$) is consistent, hence $F_2\approx0.54$. But the $F_\beta$ is a *heuristic* compromise: it ignores the number of true negatives and the actual value of the gains. To decide, compute the expected cost (section 5.1.7).


```python
P_, R_ = 0.8, 0.5
for beta in [1, 2, 0.5]:
    print(f"F{beta} =", round((1 + beta ** 2) * P_ * R_ / (beta ** 2 * P_ + R_), 4))
```
<!--output-->
```text
F1 = 0.6154
F2 = 0.5405
F0.5 = 0.7143
```
### Solution 5.3

1. $4\times5=20$ pairs.
2. Pairs won: 0.9 beats the 5 stayers (5); 0.8 beats all 5 (5); 0.55 beats 0.5, 0.4, 0.2 and 0.1 but not 0.7 (4); 0.4 beats 0.2 and 0.1 (2) and ties with the stayer at 0.4 (0.5). Total $5+5+4+2+0.5=16.5$, hence $\mathrm{AUC}=16.5/20=0.825$.
3. Sweeping the thresholds from top to bottom: $(0,\,0)\to(0,\,0.25)\to(0,\,0.5)$ (after 0.9 and 0.8) $\to(0.2,\,0.5)$ (stayer at 0.7) $\to(0.2,\,0.75)$ (0.55) $\to(0.4,\,0.75)$ (stayer at 0.5) $\to(0.6,\,1)$ (0.4: two tied customers, one from each class) $\to(0.8,\,1)\to(1,\,1)$. Area by trapezoids:
$$0.2\times0.5+0.2\times0.75+0.2\times\tfrac{0.75+1}{2}+0.2\times1+0.2\times1=0.1+0.15+0.175+0.2+0.2=0.825.$$


```python
pos = np.array([0.9, 0.8, 0.55, 0.4]); neg = np.array([0.7, 0.5, 0.4, 0.2, 0.1])
won = (pos[:, None] > neg[None, :]).sum() + 0.5 * (pos[:, None] == neg[None, :]).sum()
print("pairs:", pos.size * neg.size, "| won (tie = 1/2):", won, "| AUC =", won / (pos.size * neg.size))
print("scikit-learn AUC:", M.roc_auc_score([1] * 4 + [0] * 5, np.r_[pos, neg]))
```
<!--output-->
```text
pairs: 20 | won (tie = 1/2): 16.5 | AUC = 0.825
scikit-learn AUC: 0.825
```
### Solution 5.4

The precision is $\dfrac{TP}{TP+FP}=\dfrac{\mathrm{TPR}\cdot\pi}{\mathrm{TPR}\cdot\pi+\mathrm{FPR}\cdot(1-\pi)}$ (dividing by the sample size: there are $\pi n$ positives and $(1-\pi)n$ negatives). With TPR $=0.8$ and FPR $=0.1$:

- $\pi=10\%$: $\dfrac{0.08}{0.08+0.09}=0.471$;
- $\pi=1\%$: $\dfrac{0.008}{0.008+0.099}=0.075$;
- $\pi=0.1\%$: $\dfrac{0.0008}{0.0008+0.0999}=0.0079$.

The ROC point $(0.1,\,0.8)$ has not moved, but fewer than one alert in a hundred is justified at a prevalence of 0.1%. The AUC does not see this phenomenon; the average precision does.


```python
tpr, fpr = 0.8, 0.1
for prev in [0.1, 0.01, 0.001]:
    print(f"prevalence {prev:5.3f}: precision = {tpr * prev / (tpr * prev + fpr * (1 - prev)):.4f}")
```
<!--output-->
```text
prevalence 0.100: precision = 0.4706
prevalence 0.010: precision = 0.0748
prevalence 0.001: precision = 0.0079
```
### Solution 5.5

1. $t^\star=\dfrac{c}{sV}=\dfrac{8}{0.25\times120}=\dfrac{8}{30}\approx0.267$.
2. If the model announces $\hat p=2p$, the customer with true probability $p$ is contacted as soon as $2p\ge0.267$, that is, $p\ge0.133$: we contact too many customers (585 instead of 373 on the test set), many of whom are not profitable. We must apply the **corrected** threshold $2t^\star=0.533$ to the inflated probabilities, which amounts to the same threshold on the true probabilities. Check: the gain is \$3,496 with the original probabilities at the theoretical threshold, **\$3,180** with the doubled probabilities at the same threshold (a loss of \$316), and again **\$3,496** at the corrected threshold.


```python
c_, s_, V_ = 8.0, 0.25, 120.0
t_th = c_ / (s_ * V_); print("theoretical threshold:", round(t_th, 4))
for factor in [1.0, 2.0]:                    # does the model announce the true probability (x1) or twice that (x2)?
    pk = np.clip(p * factor, 0, 1)
    print(f"probabilities x{factor:.0f}: gain at the theoretical threshold ${net_gain(pk, t_th, c_, s_, V_):7.1f} ({int((pk >= t_th).sum())} contacts) | at the corrected threshold {factor * t_th:.3f}: ${net_gain(pk, factor * t_th, c_, s_, V_):7.1f} ({int((pk >= factor * t_th).sum())} contacts)")
```
<!--output-->
```text
theoretical threshold: 0.2667
probabilities x1: gain at the theoretical threshold $ 3496.0 (373 contacts) | at the corrected threshold 0.267: $ 3496.0 (373 contacts)
probabilities x2: gain at the theoretical threshold $ 3180.0 (585 contacts) | at the corrected threshold 0.533: $ 3496.0 (373 contacts)
```
### Solution 5.6

Log loss: $-\ln0.9=0.105$; $-\ln0.8=0.223$; $-\ln0.7=0.357$; $-\ln0.6=0.511$; $-\ln0.9=0.105$; mean $\approx0.260$. Brier: $(0.01+0.04+0.09+0.16+0.01)/5=0.062$. The constant model announces the frequency $0.6$: $(3\times0.16+2\times0.36)/5=0.24$. Skill score: $1-0.062/0.24\approx0.74$.


```python
ph = np.array([0.9, 0.8, 0.3, 0.6, 0.1]); yv = np.array([1, 1, 0, 1, 0])
print("log loss", round(float(-(yv * np.log(ph) + (1 - yv) * np.log(1 - ph)).mean()), 4), "| Brier", round(float(((ph - yv) ** 2).mean()), 4), "| Brier of the constant model", round(float(((yv.mean() - yv) ** 2).mean()), 4))
```
<!--output-->
```text
log loss 0.2603 | Brier 0.062 | Brier of the constant model 0.24
```
### Solution 5.7

$\mathrm{ECE}=\dfrac14(0.03+0.05+0.10+0.10)=0.07$. Bins 1 and 3: the model is **optimistic** (it announces less churn than is observed: 0.05 for 0.08, 0.50 for 0.60); bins 2 and 4: **pessimistic** (0.20 for 0.15, 0.80 for 0.70). With 100 customers per bin, the observed rate fluctuates by $\sqrt{p(1-p)/100}$, that is, 0.022, 0.040, 0.050 and 0.040: the gaps of 0.03 and 0.05 (bins 1 and 2) are worth about 1.2 to 1.4 standard deviations and may be due to chance; the gaps of 0.10 (bins 3 and 4) are worth 2 to 2.5 standard deviations: they are more likely to be real.


```python
bins = np.array([[100, 0.05, 0.08], [100, 0.20, 0.15], [100, 0.50, 0.60], [100, 0.80, 0.70]])
print("ECE =", round(float(np.sum(bins[:, 0] * np.abs(bins[:, 1] - bins[:, 2])) / bins[:, 0].sum()), 4))
```
<!--output-->
```text
ECE = 0.07
```
### Solution 5.8

Let $\pi$ be the true prevalence and $\mathrm{LR}(x)$ the likelihood ratio $P(x\mid Y=1)/P(x\mid Y=0)$. The true *posterior* odds are $\frac{\pi}{1-\pi}\mathrm{LR}(x)$: if the logistic model is correct,
$$\operatorname{logit}P(Y=1\mid x)=\ln\frac{\pi}{1-\pi}+\ln\mathrm{LR}(x)=\beta_0+\beta^\top x.$$
With weights that give half of the total weight to each class, the weighted likelihood is that of a sample where the two classes are equally frequent: the apparent prevalence is $\pi'=\frac12$, and the *posterior* odds learned are $\frac{\pi'}{1-\pi'}\mathrm{LR}(x)=\mathrm{LR}(x)$. The learned logit is therefore
$$\ln\mathrm{LR}(x)=\beta_0+\beta^\top x-\ln\frac{\pi}{1-\pi}:$$
only the intercept is shifted, by $-\ln\frac{\pi}{1-\pi}$ (exactly in a very large sample, and up to estimation error in a finite one). In the simulation (true intercept $-2$, prevalence 0.164), the ordinary model estimates $-2.019$ and the weighted model $-0.389$: the shift is $1.631$, and $-\ln\frac{0.1638}{0.8362}=1.630$; the slopes are the same to within 0.001.


```python
rng = np.random.default_rng(0); n = 60000; xs = rng.normal(size=(n, 2)); b0 = -2.0
truth = 1 / (1 + np.exp(-(b0 + 1.0 * xs[:, 0] - 0.5 * xs[:, 1]))); yy_ = rng.binomial(1, truth)
m_n = LogisticRegression(C=1e6).fit(xs, yy_); m_b = LogisticRegression(C=1e6, class_weight="balanced").fit(xs, yy_)
pi_ = yy_.mean()
print("prevalence", round(pi_, 4), "| intercepts: ordinary", round(float(m_n.intercept_[0]), 3), "weighted", round(float(m_b.intercept_[0]), 3),
      "| gap", round(float(m_b.intercept_[0] - m_n.intercept_[0]), 3), "| -ln(pi/(1-pi)) =", round(float(-np.log(pi_ / (1 - pi_))), 3))
print("slopes: ordinary", np.round(m_n.coef_[0], 3), "weighted", np.round(m_b.coef_[0], 3))
```
<!--output-->
```text
prevalence 0.1638 | intercepts: ordinary -2.019 weighted -0.389 | gap 1.631 | -ln(pi/(1-pi)) = 1.63
slopes: ordinary [ 1.025 -0.516] weighted [ 1.024 -0.515]
```
### Solution 5.9

1. Orders (contributions of A, B, C): ABC: (10, 30, 5); ACB: (10, 35, 0); BAC: (20, 20, 5); BCA: (25, 20, 0); CAB: (10, 35, 0); CBA: (25, 20, 0). (Example, order CAB: $v(C)-v(\varnothing)=0$, then $v(AC)-v(C)=10$, then $v(ABC)-v(AC)=35$.) Means: $\varphi_A=100/6\approx16.67$, $\varphi_B=160/6\approx26.67$, $\varphi_C=10/6\approx1.67$.
2. The sum is $45=v(ABC)-v(\varnothing)$: efficiency holds.
3. C is not a null player because it brings 5 when it arrives after A and B (45 − 40), even though it brings nothing with A alone or with B alone: a **null player** is a player who **never** brings anything, whatever the coalition.


```python
v = {(): 0, ("A",): 10, ("B",): 20, ("C",): 0, ("A", "B"): 40, ("A", "C"): 10, ("B", "C"): 20, ("A", "B", "C"): 45}
val = lambda S: v[tuple(sorted(S))]
phi = {j: 0.0 for j in "ABC"}
for order in itertools.permutations("ABC"):
    taken = []
    for j in order:
        phi[j] += (val(taken + [j]) - val(taken)) / 6; taken.append(j)
print({k: round(x, 4) for k, x in phi.items()}, "| sum", round(sum(phi.values()), 4))
```
<!--output-->
```text
{'A': 16.6667, 'B': 26.6667, 'C': 1.6667} | sum 45.0
```
### Solution 5.10

With independent features, the value of a coalition is
$$v(S)=E\bigl[f(X)\mid X_S=x_S\bigr]=\beta_0+\sum_{j\in S}\beta_jx_j+\sum_{j\notin S}\beta_jE[X_j]$$
(the model is linear, so the expected value splits up). The marginal contribution of $j$ to a coalition $S$ that does not contain it is $v(S\cup\{j\})-v(S)=\beta_j\bigl(x_j-E[X_j]\bigr)$, **whatever $S$**. The weighted mean of equal quantities is that common quantity: $\varphi_j=\beta_j(x_j-E[X_j])$. Numerically, with $\beta=(2,-1,0.5)$ and $x=(3,0,2)$, exact enumeration and the formula give the same three values (4.0128, 0.9944 and 0.5620 on this background of 500 draws), whose sum is $f(x)-E[f(X)]$.


```python
rng = np.random.default_rng(1); beta_ = np.array([2.0, -1.0, 0.5]); background = rng.normal(1.0, 1.0, size=(500, 3)); x0 = np.array([3.0, 0.0, 2.0])
def v(S):
    Z = background.copy(); Z[:, list(S)] = x0[list(S)]; return float((Z @ beta_).mean())
phi = [sum(math.factorial(len(S)) * math.factorial(2 - len(S)) / 6 * (v(S + (j,)) - v(S)) for r in range(3) for S in itertools.combinations([k for k in range(3) if k != j], r)) for j in range(3)]
print("exact Shapley:", np.round(phi, 4), "| beta_j (x_j - mean_j):", np.round(beta_ * (x0 - background.mean(axis=0)), 4))
```
<!--output-->
```text
exact Shapley: [4.0128 0.9944 0.562 ] | beta_j (x_j - mean_j): [4.0128 0.9944 0.562 ]
```
### Solution 5.11

| | Group A | Group B |
|---|---:|---:|
| Default rate | 0.300 | 0.200 |
| Alert rate | 0.300 | 0.133 |
| Recall | 0.667 | 0.500 |
| False alarms | 0.143 | 0.042 |
| Precision | 0.667 | 0.750 |

The gaps are 0.167 for the alert rate (demographic parity), 0.167 for the recall (equal opportunity), 0.101 for the false alarms and 0.083 for the precision: **none of the criteria is satisfied**. We can check the identity of exercise 5.12: for A, $\frac{0.3}{0.7}\cdot\frac{1/3}{2/3}\cdot0.667=0.143$.


```python
groups = {"A": dict(TP=40, FP=20, FN=20, TN=120), "B": dict(TP=30, FP=10, FN=30, TN=230)}
for g, d in groups.items():
    n = sum(d.values()); pos = d["TP"] + d["FN"]
    print(g, "| n", n, "| default", round(pos / n, 3), "| alert", round((d["TP"] + d["FP"]) / n, 3), "| recall", round(d["TP"] / pos, 3),
          "| false alarms", round(d["FP"] / (d["FP"] + d["TN"]), 3), "| precision", round(d["TP"] / (d["TP"] + d["FP"]), 3))
```
<!--output-->
```text
A | n 200 | default 0.3 | alert 0.3 | recall 0.667 | false alarms 0.143 | precision 0.667
B | n 300 | default 0.2 | alert 0.133 | recall 0.5 | false alarms 0.042 | precision 0.75
```
### Solution 5.12

The counts of a group of size $n$ are $TP=(1-\mathrm{FNR})\,p\,n$ and $FP=\mathrm{FPR}\,(1-p)\,n$. The precision is $\mathrm{PPV}=\dfrac{TP}{TP+FP}$, that is, $FP=TP\cdot\dfrac{1-\mathrm{PPV}}{\mathrm{PPV}}$. Substituting:
$$\mathrm{FPR}\,(1-p)\,n=(1-\mathrm{FNR})\,p\,n\cdot\dfrac{1-\mathrm{PPV}}{\mathrm{PPV}},$$
hence the identity. Application: the factor $\dfrac{1-\mathrm{PPV}}{\mathrm{PPV}}(1-\mathrm{FNR})=\dfrac{0.4}{0.6}\times0.5=\dfrac13$ is the same for both groups; what remains is $\mathrm{FPR}=\dfrac{p}{1-p}\cdot\dfrac13$: 0.143 for $p=0.30$ and 0.037 for $p=0.10$. **Two groups with different prevalences cannot have the same precision, the same recall and the same false alarm rate all at once**, except for a perfect classifier.


```python
for name, prev in [("A", 0.30), ("B", 0.10)]:
    fpr = prev / (1 - prev) * (1 - 0.6) / 0.6 * 0.5
    print(f"group {name}: prevalence {prev} -> implied false alarm rate {fpr:.4f}")
```
<!--output-->
```text
group A: prevalence 0.3 -> implied false alarm rate 0.1429
group B: prevalence 0.1 -> implied false alarm rate 0.0370
```
### Solution 5.13

1. $\alpha=0.10$: $k=\lceil20\times0.9\rceil=18$: $\hat q$ is the 18th smallest score, **0.74**. $\alpha=0.20$: $k=\lceil20\times0.8\rceil=16$: $\hat q=0.58$.
2. For $\hat p_{\text{churn}}=0.30$: the score of the class "churn" is $1-0.30=0.70$ and that of "stay" is $0.30$. With $\hat q=0.74$, both are $\le\hat q$: the set is {stay, churn}. With $\hat q=0.58$, only "stay" (0.30) remains: the set is {stay}. A more demanding confidence level (90% instead of 80%) makes the sets larger.
3. With $n=8$ and $\alpha=0.10$: $k=\lceil9\times0.9\rceil=9>8$, so $\hat q=+\infty$ and the set contains **all the classes**: with too little calibration data, the 90% guarantee can be kept only by saying nothing. We need $n\ge\frac{1}{\alpha}-1=9$ for $\hat q$ to be finite (here $n=9$ gives the largest of the first nine scores, 0.25).


```python
scores = np.array([0.02, 0.05, 0.07, 0.09, 0.12, 0.15, 0.18, 0.21, 0.25, 0.29, 0.33, 0.38, 0.41, 0.46, 0.52, 0.58, 0.66, 0.74, 0.91])
for n_, a in [(19, 0.10), (19, 0.20), (9, 0.10), (8, 0.10)]:
    k = math.ceil((n_ + 1) * (1 - a)); print(f"n = {n_:2d}, alpha = {a}: k = {k}", "-> q =", np.sort(scores[:n_])[k - 1] if k <= n_ else "infinite (set = all the classes)")
```
<!--output-->
```text
n = 19, alpha = 0.1: k = 18 -> q = 0.74
n = 19, alpha = 0.2: k = 16 -> q = 0.58
n =  9, alpha = 0.1: k = 9 -> q = 0.25
n =  8, alpha = 0.1: k = 9 -> q = infinite (set = all the classes)
```
### Solution 5.14

If the scores are continuous, the coverage of a new score, conditionally on the calibration set, is $F(\hat q)$, where $F$ is the cumulative distribution function of the scores and $\hat q=S_{(k)}$ is the $k$-th smallest of the $n$ calibration scores. Now $F(S_{(k)})$ is the $k$-th smallest of $n$ uniform variables (by the probability integral transform), which follows a Beta$(k,\,n+1-k)$ distribution. Its mean is $\dfrac{k}{n+1}$ and its variance $\dfrac{k(n+1-k)}{(n+1)^2(n+2)}$. With $n=99$ and $\alpha=0.10$: $k=\lceil100\times0.9\rceil=90$, so the mean is $0.9$ and the standard deviation $\sqrt{\dfrac{90\times10}{100^2\times101}}\approx0.0299$. The simulation (20,000 uniform calibration sets) does give 0.9000 and 0.0299.


```python
rng = np.random.default_rng(0); n, alpha_ = 99, 0.10; k = math.ceil((n + 1) * (1 - alpha_)); cov = []
for _ in range(20000):
    cal = np.sort(rng.random(n)); cov.append(cal[k - 1])               # for U(0,1) scores, the coverage of a calibration set is the k-th smallest score
print("k =", k, "| mean coverage", round(np.mean(cov), 4), "standard deviation", round(np.std(cov), 4), "| Beta(k, n+1-k):", round(k / (n + 1), 4), round(math.sqrt(k * (n + 1 - k) / ((n + 1) ** 2 * (n + 2))), 4))
```
<!--output-->
```text
k = 90 | mean coverage 0.9 standard deviation 0.0299 | Beta(k, n+1-k): 0.9 0.0299
```


> ✅ **What you have practiced.** Computing all the metrics by hand and seeing how they are linked (confusion matrix, AUC, precision-recall, costs, log loss, Brier); calibration, from measuring it to repairing it; interpretability (permutation, SHAP, LIME, exact Shapley values); a fairness audit on a real dataset, with its mathematical and statistical limits; conformal prediction, with its proof and its check by simulation.
