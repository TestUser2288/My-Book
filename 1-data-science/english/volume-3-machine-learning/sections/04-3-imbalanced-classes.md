## 4.3 Imbalanced classes: weighting and resampling

One fraudulent order in 120, one customer in seven who leaves, one machine failure in a thousand: the events that interest us most are almost always **rare**. Models, however, are built to minimize an **average** error over the data: when 99% of the rows belong to one class, they mostly learn to handle that one well. This section explains why the usual metric (accuracy) becomes misleading, what the remedies really do (weights, resampling), and why the **decision threshold** is often the most powerful and the most neglected lever.

### 4.3.1 Why accuracy misleads

Our file `transactions.csv` contains 60,000 online orders, 0.8% of which are frauds. After the usual split (70% for training, 30% for the test, stratified), the test set has 18,000 orders, 146 of them fraudulent.

Consider the **laziest possible model**: it answers "not a fraud" for every order. It is wrong on the 146 frauds and right on all the others, which gives an **accuracy** (share of correct answers) of $\frac{17{,}854}{18{,}000}\approx99.19\%$. A score that looks excellent, for a model that detects **no** fraud at all.

```python hide
import warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split, cross_val_predict, StratifiedKFold
from sklearn.metrics import (roc_auc_score, average_precision_score, precision_score, recall_score, f1_score,
                             confusion_matrix, precision_recall_curve)
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

trans = pd.read_csv("data/transactions.csv")
Xt = pd.get_dummies(trans.drop(columns=["order_id", "fraud", "fraud_type"]), dtype=float)
yt = trans["fraud"]
Xa, Xb, ya, yb = train_test_split(Xt, yt, test_size=0.3, random_state=0, stratify=yt)
print("test:", len(yb), "orders including", int(yb.sum()), "frauds (", round(yb.mean() * 100, 2), "%)")
print('lazy model (always "not a fraud"): accuracy', round((yb == 0).mean(), 4), "| frauds detected: 0 out of", int(yb.sum()))
```
<!--output-->
```text
test: 18000 orders including 146 frauds ( 0.81 %)
lazy model (always "not a fraud"): accuracy 0.9919 | frauds detected: 0 out of 146
```

The confusion matrix makes the illusion visible. It crosses reality (in rows) with the decision of the model (in columns):

| | decision "not a fraud" | decision "fraud" |
|---|---|---|
| **really not a fraud** | true negatives (TN): 17,854 | false positives (FP): 0 |
| **really a fraud** | **false negatives (FN): 146** | true positives (TP): 0 |

Two measures describe better what matters when the rare class is the one we care about (they are detailed in 5.1). **Precision** answers "among the alerts, what share is right?", and **recall** answers "among the frauds, what share is detected?":

$$\text{precision}=\frac{\text{TP}}{\text{TP}+\text{FP}},\qquad \text{recall}=\frac{\text{TP}}{\text{TP}+\text{FN}}.$$

The lazy model has a recall of **0%**; its 99.19% accuracy says nothing about it. Hence an absolute rule: **with imbalanced classes, never judge on accuracy.**

#### Even the AUC can be falsely reassuring

Let us train a logistic regression on these data and measure two ranking scores. The **ROC-AUC** (Volume II, section 2.2) compares the rates of true and false positives at all thresholds. The **average precision** (PR-AUC, area under the precision-recall curve) measures instead the quality of the top of the ranking, where the alerts are.

```python hide
sc_a = StandardScaler().fit(Xa)
logit = LogisticRegression(max_iter=3000).fit(sc_a.transform(Xa), ya)
p_logit = logit.predict_proba(sc_a.transform(Xb))[:, 1]
pred = (p_logit >= 0.5).astype(int)
tn, fp, fn, tp = confusion_matrix(yb, pred).ravel()
print("logistic regression: ROC-AUC", round(roc_auc_score(yb, p_logit), 3), "| PR-AUC", round(average_precision_score(yb, p_logit), 3))
print(f"at 0.5: precision {precision_score(yb, pred):.3f}, recall {recall_score(yb, pred):.3f} (TP {tp}, FP {fp}, FN {fn})")
print("reference PR-AUC of a random ranking:", round(yb.mean(), 4))
```
<!--output-->
```text
logistic regression: ROC-AUC 0.921 | PR-AUC 0.26
at 0.5: precision 0.625, recall 0.103 (TP 15, FP 9, FN 131)
reference PR-AUC of a random ranking: 0.0081
```

The ROC-AUC is 0.921: the model ranks very well. But the PR-AUC is only 0.260 (a random ranking would give 0.008), and at a threshold of 0.5 the logistic regression detects only **10% of the frauds** (recall 0.103): out of 146 frauds, it finds 15 and lets 131 through. The ROC-AUC is **optimistic** when the positive class is rare: the 17,854 negatives weigh so much in the false positive rates that a small error on them looks negligible. The PR-AUC, which ignores the true negatives, is stricter and more informative.

> ✅ **Key takeaways.** Accuracy: to be avoided. ROC-AUC: informative but lenient. **PR-AUC, precision and recall**: the right tools when the rare class is the point. (Details and other metrics: section 5.1.)

### 4.3.2 Class weighting

The first idea is to **tell the model that the rare class counts more**. The loss of a logistic regression is the average log loss (Volume II, section 2.2):

$$L(\boldsymbol\beta)=-\frac1n\sum_{i=1}^n\Bigl[y_i\ln p_i+(1-y_i)\ln(1-p_i)\Bigr].$$

We **weight** it: an error on an example of class 1 costs $w$ times more than an error on an example of class 0.

$$L_w(\boldsymbol\beta)=-\frac1n\sum_{i=1}^n\Bigl[w\,y_i\ln p_i+(1-y_i)\ln(1-p_i)\Bigr].$$

This is equivalent to **copying each positive example $w$ times**. The option `class_weight="balanced"` chooses $w$ so that the two classes weigh the same in total, that is, $w=\frac{n_0}{n_1}$ (here $w\approx122.5$). In scikit-learn, it is a simple parameter of the model:

```python
from sklearn.linear_model import LogisticRegression

weighted_model = LogisticRegression(class_weight="balanced", max_iter=3000)      # w = n0 / n1 for the rare class
# you can also give the weights by hand: class_weight={0: 1, 1: 20}
```

#### What it changes, exactly

Consider the simplest case, with no input feature at all: a constant probability $p$ for everyone. If the proportion of positives is $\pi$, the average weighted loss is $-[\,w\pi\ln p+(1-\pi)\ln(1-p)\,]$. Differentiating with respect to $p$ and setting the derivative to zero,

$$\frac{w\pi}{p}-\frac{1-\pi}{1-p}=0\quad\Longrightarrow\quad\frac{p^\star}{1-p^\star}=w\,\frac{\pi}{1-\pi}.$$

The estimated probability therefore has its **odds multiplied by $w$**: the weighting has not made the model "smarter", it has **shifted its probabilities upwards**. For a well-specified logistic regression with several features, the same reasoning says that only the constant term changes, by $\ln w$, and that the other coefficients (hence the **ranking** of the orders) do not move. Let us check.

```python hide
logit_w = LogisticRegression(max_iter=3000, class_weight="balanced").fit(sc_a.transform(Xa), ya)
p_w = logit_w.predict_proba(sc_a.transform(Xb))[:, 1]
pred_w = (p_w >= 0.5).astype(int)
tn, fp, fn, tp = confusion_matrix(yb, pred_w).ravel()
w = (len(ya) - ya.sum()) / ya.sum()
shift = float(logit_w.intercept_[0] - logit.intercept_[0])
print("weight w = n0/n1 =", round(w, 1), "| ln w =", round(np.log(w), 3), "| observed shift of the constant:", round(shift, 3))
print("mean predicted probability: without weights", round(p_logit.mean(), 4), "| with weights", round(p_w.mean(), 4), "| true frequency", round(yb.mean(), 4))
print("ROC-AUC without / with weights:", round(roc_auc_score(yb, p_logit), 3), "/", round(roc_auc_score(yb, p_w), 3))
print(f"at 0.5 with weights: precision {precision_score(yb, pred_w):.3f}, recall {recall_score(yb, pred_w):.3f} (FP {fp}, FN {fn})")
# corrected probabilities: divide the odds by w again
p_corrected = p_w / (p_w + (1 - p_w) * w)
print("mean probability after correction:", round(p_corrected.mean(), 4))
print("rank correlation between the two scores:", round(pd.Series(p_logit).corr(pd.Series(p_w), method="spearman"), 4))
```
<!--output-->
```text
weight w = n0/n1 = 122.5 | ln w = 4.808 | observed shift of the constant: 4.675
mean predicted probability: without weights 0.008 | with weights 0.2365 | true frequency 0.0081
ROC-AUC without / with weights: 0.921 / 0.923
at 0.5 with weights: precision 0.049, recall 0.863 (FP 2432, FN 20)
mean probability after correction: 0.0098
rank correlation between the two scores: 0.9854
```

```python hide-code
print("weight w = n0/n1 =", round(w, 1), "| ln w =", round(np.log(w), 3), "| observed shift of the constant:", round(shift, 3))
print("mean predicted probability: without weights", round(p_logit.mean(), 4), "| with weights", round(p_w.mean(), 4), "| true frequency", round(yb.mean(), 4))
print(f"at 0.5 with weights: precision {precision_score(yb, pred_w):.3f}, recall {recall_score(yb, pred_w):.3f} (FP {fp}, FN {fn})")
print("mean probability after correction:", round(p_corrected.mean(), 4))
```
<!--output-->
```text
weight w = n0/n1 = 122.5 | ln w = 4.808 | observed shift of the constant: 4.675
mean predicted probability: without weights 0.008 | with weights 0.2365 | true frequency 0.0081
at 0.5 with weights: precision 0.049, recall 0.863 (FP 2432, FN 20)
mean probability after correction: 0.0098
```

The findings confirm the theory. The weight is $w\approx122$, so $\ln w\approx4.81$; the constant of the model moved by $4.68$, very close to the predicted value. The mean probabilities go from 0.8% (the true frequency) to **23.7%**: they are **wrong**, inflated, as the calculation predicts. If we correct them by dividing the odds by $w$ ($p=\frac{p_w}{p_w+(1-p_w)\,w}$), the mean falls back to 1.0%, much closer to the true frequency (0.8%); the remaining gap comes from the fact that the model is not perfectly specified. The ROC-AUC stays practically that of the unweighted model (0.923 against 0.921) and the rank correlation between the two scores is 0.985: **overall, the ranking has hardly changed**.

So what is weighting for? For **moving the implicit threshold**. With a threshold of 0.5, the weighted model declares "fraud" as soon as the *inflated* probability exceeds 0.5, which corresponds to a much lower real probability. Recall goes from 0.103 to **0.863**: out of 146 frauds, it finds 126. But precision collapses to 0.049: it triggers 2,432 false alarms, against 9 before. We have gained 111 extra detections (from 15 to 126), at the price of about 2,400 more pointless checks. Is it a good deal? **That depends only on the costs** (4.3.5).

> ⚠️ **With weights, probabilities are no longer probabilities.** If you need reliable probabilities (to put a figure on a risk, to compute an expected gain), **correct them** as above or recalibrate them (section 5.2). If you only use the ranking, weighting changes the ROC-AUC very little, but it can alter the top of the ranking (here, the PR-AUC of the logistic regression goes from 0.260 to 0.187; table in 4.3.3).

For tree-based models, the mechanism is a little different: the weights change the importance of each example in the computation of impurities and gradients (chapter 2), so that the **models themselves** differ, not only their probabilities. On our data, boosting without correction gets a PR-AUC of 0.625 and weighted boosting 0.643: a difference too small, with 146 test frauds, to be told apart from chance (4.3.6).

### 4.3.3 Random resampling

The second family of remedies acts on the **data**: we rebalance the training sample before learning.

- **Undersampling** removes examples of the majority class at random. For instance, we keep 5 non-frauds for 1 fraud. Fast, but we **throw data away**: here, more than 95% of the normal orders.
- **Oversampling** copies examples of the minority class at random until the classes are equal. We lose nothing, but we duplicate: the model sees the same fraud dozens of times and may **memorize** it.

An example worked by hand: 1,000 orders including 10 frauds. Undersampling at 5 to 1 keeps the 10 frauds and 50 normal orders drawn at random, that is, 60 rows; oversampling to equality keeps the 990 normal orders and copies each of the 10 frauds 99 times, that is, 1,980 rows.

```python hide
rng = np.random.default_rng(0)
i1, i0 = np.where(ya.values == 1)[0], np.where(ya.values == 0)[0]
sel_u = np.r_[i1, rng.choice(i0, len(i1) * 5, replace=False)]
sel_o = np.r_[i0, rng.choice(i1, len(i0), replace=True)]
res = {}
for name, sel in [("undersampling 5:1", sel_u), ("random oversampling", sel_o)]:
    m = LogisticRegression(max_iter=3000).fit(sc_a.transform(Xa)[sel], ya.values[sel])
    p = m.predict_proba(sc_a.transform(Xb))[:, 1]
    pr = (p >= 0.5).astype(int)
    tn, fp, fn, tp = confusion_matrix(yb, pr).ravel()
    res[name] = (roc_auc_score(yb, p), average_precision_score(yb, p), precision_score(yb, pr), recall_score(yb, pr), len(sel))
print("training rows: undersampling", len(sel_u), "| oversampling", len(sel_o), "| original", len(ya))
for k, v in res.items():
    print(f"{k:22s} AUC {v[0]:.3f}  PR-AUC {v[1]:.3f}  precision {v[2]:.3f}  recall {v[3]:.3f}")
```
<!--output-->
```text
training rows: undersampling 2040 | oversampling 83320 | original 42000
undersampling 5:1      AUC 0.921  PR-AUC 0.220  precision 0.119  recall 0.534
random oversampling    AUC 0.923  PR-AUC 0.187  precision 0.049  recall 0.863
```

```python hide-code
tab_re = pd.DataFrame({"treatment": ["none", "balanced weights", "undersampling 5:1", "random oversampling"],
                       "ROC-AUC": [roc_auc_score(yb, p_logit), roc_auc_score(yb, p_w)] + [res[k][0] for k in res],
                       "PR-AUC": [average_precision_score(yb, p_logit), average_precision_score(yb, p_w)] + [res[k][1] for k in res],
                       "precision at 0.5": [precision_score(yb, (p_logit >= .5).astype(int)), precision_score(yb, pred_w)] + [res[k][2] for k in res],
                       "recall at 0.5": [recall_score(yb, (p_logit >= .5).astype(int)), recall_score(yb, pred_w)] + [res[k][3] for k in res]}).round(3)
print(tab_re.to_string(index=False))
```
<!--output-->
```text
          treatment  ROC-AUC  PR-AUC  precision at 0.5  recall at 0.5
               none    0.921   0.260             0.625          0.103
   balanced weights    0.923   0.187             0.049          0.863
  undersampling 5:1    0.921   0.220             0.119          0.534
random oversampling    0.923   0.187             0.049          0.863
```

Here random oversampling gives, to three decimals, the same results as the balanced weights (same AUC, same precision, same recall): the draw copies each fraud $w$ times **on average**, and copying each fraud $w$ times or weighting it by $w$ are, for a logistic regression, one and the same operation. Undersampling places the tradeoff elsewhere (precision 0.119, recall 0.534): we rebalanced to 5 to 1, not 1 to 1, so the shift of the probabilities is smaller. None of the three strategies improves the ROC-AUC (0.921 to 0.923): they **move the operating point**, they do not make the model better.

> ⚠️ **Resampling before splitting is a data leak.** If you oversample the complete table and **then** split it into training and validation (or run a cross-validation), the copies of the same fraud end up on both sides: the model is "tested" on examples it has already seen. The score becomes absurd. We measure it in 4.5. The rule: resampling only applies to the **training folds**, inside the pipeline.

### 4.3.4 The decision threshold: the forgotten lever

A classification model produces a **probability**; the **decision** ("fraud" or not) comes from a **threshold**: we declare "fraud" if the probability exceeds $s$. There is no reason why a threshold of 0.5 should be the right one: it is optimal only if both errors cost the same and if the probabilities are faithful. Varying $s$ moves the model along its **precision-recall curve**: a low threshold detects more frauds (high recall) but triggers more false alarms (low precision), a high threshold does the opposite.

```python hide
gb = HistGradientBoostingClassifier(random_state=0, max_iter=150).fit(Xa, ya)
gb_w = HistGradientBoostingClassifier(random_state=0, max_iter=150, class_weight="balanced").fit(Xa, ya)
p_gb, p_gbw = gb.predict_proba(Xb)[:, 1], gb_w.predict_proba(Xb)[:, 1]
pa, ra, _ = precision_recall_curve(yb, p_gb)
pb, rb, _ = precision_recall_curve(yb, p_gbw)
pl, rl, _ = precision_recall_curve(yb, p_logit)
fig, ax = plt.subplots(figsize=(6.2, 4.2))
ax.plot(rl, pl, color=MUTED, lw=1.6, label="logistic regression")
ax.plot(ra, pa, color=BLUE, lw=1.8, label="boosting")
ax.plot(rb, pb, color=ORANGE, lw=1.8, ls="--", label="weighted boosting")
ax.axhline(yb.mean(), color=RED, lw=1, ls=":")
ax.text(0.02, yb.mean() + 0.02, "random ranking (0.8%)", color=RED, fontsize=8)
ax.set_xlabel("recall (share of frauds detected)")
ax.set_ylabel("precision (share of alerts that are right)")
ax.set_xlim(0, 1)
ax.set_ylim(0, 1.02)
ax.legend(frameon=False, loc="upper right", fontsize=8)
ax.set_title("Precision-recall curves on the test set", fontsize=10)
plt.tight_layout()
plt.savefig("figures/ch04-precision-recall.png", dpi=200, bbox_inches="tight")
plt.close()
print("test PR-AUC: logistic", round(average_precision_score(yb, p_logit), 3), "| boosting", round(average_precision_score(yb, p_gb), 3),
      "| weighted boosting", round(average_precision_score(yb, p_gbw), 3))
print("test ROC-AUC: logistic", round(roc_auc_score(yb, p_logit), 3), "| boosting", round(roc_auc_score(yb, p_gb), 3),
      "| weighted boosting", round(roc_auc_score(yb, p_gbw), 3))
```
<!--output-->
```text
test PR-AUC: logistic 0.26 | boosting 0.625 | weighted boosting 0.643
test ROC-AUC: logistic 0.921 | boosting 0.97 | weighted boosting 0.975
```

![Precision-recall curves of three models on the 18,000 test orders: boosting clearly dominates the logistic regression, and weighting hardly moves the curve itself.](figures/ch04-precision-recall.png)

The figure says the essential. Boosting dominates the logistic regression over the **whole** range (for example, at a recall of 0.5, it keeps a far higher precision). And weighting the boosting model or not hardly changes the curve: the two curves more or less overlap. **A precision-recall curve is the map of all the possible tradeoffs; choosing a threshold means choosing a point on this map.**

Where should we stand? Not by looking at the test set (choosing the threshold on the test is, once again, a leak): we choose it on **out-of-fold predictions** of the training set, obtained by cross-validation, then we apply it to the test set.

```python hide
oof = cross_val_predict(HistGradientBoostingClassifier(random_state=0, max_iter=150), Xa, ya,
                        cv=StratifiedKFold(5, shuffle=True, random_state=0), method="predict_proba")[:, 1]
thresholds = np.linspace(0.01, 0.95, 95)
f1_oof = [f1_score(ya, (oof >= s).astype(int)) for s in thresholds]
s_f1 = thresholds[int(np.argmax(f1_oof))]
pred_f1 = (p_gb >= s_f1).astype(int)
tn, fp, fn, tp = confusion_matrix(yb, pred_f1).ravel()
print("threshold that maximizes F1 on the out-of-fold predictions:", round(s_f1, 2))
print(f"test set: F1 {f1_score(yb, pred_f1):.3f}, precision {precision_score(yb, pred_f1):.3f}, recall {recall_score(yb, pred_f1):.3f} (TP {tp}, FP {fp}, FN {fn})")
pred_05 = (p_gb >= 0.5).astype(int)
print(f"at 0.5: F1 {f1_score(yb, pred_05):.3f}, precision {precision_score(yb, pred_05):.3f}, recall {recall_score(yb, pred_05):.3f}")
```
<!--output-->
```text
threshold that maximizes F1 on the out-of-fold predictions: 0.42
test set: F1 0.598, precision 0.678, recall 0.534 (TP 78, FP 37, FN 68)
at 0.5: F1 0.601, precision 0.710, recall 0.521
```

With boosting, the threshold that maximizes F1 on the out-of-fold predictions is $s=0.42$; on the test set, it gives an F1 of 0.598 (precision 0.678, recall 0.534), against 0.601 at the 0.5 threshold (precision 0.710, recall 0.521). **No difference**: F1 gives the same weight to both errors and the probabilities of the boosting model are well calibrated, so the 0.5 threshold was already almost optimal for this criterion. Optimizing a threshold is only useful **for a criterion that matches the real use**; F1 is rarely that criterion. The next section starts from the costs.

### 4.3.5 The cost view

The best threshold is not the one that maximizes an abstract metric, it is the one that **minimizes what the errors cost**. Suppose that an undetected fraud costs on average $c_{FN}=100$ dollars (lost goods), and that a false alarm costs $c_{FP}=5$ dollars (manual check). For an order whose **true** probability of fraud is $p$:

- if we let it through, the expected cost is $p\times c_{FN}$;
- if we block it for checking, the expected cost is $(1-p)\times c_{FP}$.

We block when the second is smaller than the first:

$$p\,c_{FN}>(1-p)\,c_{FP}\quad\Longleftrightarrow\quad p>\frac{c_{FP}}{c_{FP}+c_{FN}}.$$

The **optimal threshold** depends only on the ratio of the costs: $s^\star=\frac{5}{105}\approx0.048$ here. A fraud costs twenty times more than a false alarm, so we must block as soon as the probability exceeds 4.8%. This formula assumes that the probabilities are **calibrated**: those of the unweighted boosting model roughly are, those of a weighted model are not (4.3.2).

```python hide
c_fn, c_fp = 100, 5


def total_cost(p, s):
    blocked = p >= s
    return int(((~blocked) & (yb.values == 1)).sum() * c_fn + (blocked & (yb.values == 0)).sum() * c_fp)


s_theory = c_fp / (c_fp + c_fn)
thresholds_c = np.linspace(0.005, 0.99, 200)
costs_gb = [total_cost(p_gb, s) for s in thresholds_c]
# threshold of the weighted model, converted with the correction formula: p_weighted = t w / (1 - t + t w)
s_weighted = s_theory * w / (1 - s_theory + s_theory * w)
cost_oof = [int(((oof < s) & (ya.values == 1)).sum() * c_fn + ((oof >= s) & (ya.values == 0)).sum() * c_fp) for s in thresholds_c]      # on the training set, out of fold
s_cost_oof = thresholds_c[int(np.argmin(cost_oof))]
tab_cost = pd.DataFrame({
    "decision rule": ["threshold 0.5 (default)", f"theoretical threshold {s_theory:.3f}", f"threshold minimizing the out-of-fold cost ({s_cost_oof:.3f})", "no alert (lazy model)"],
    "total cost on the test set ($)": [total_cost(p_gb, 0.5), total_cost(p_gb, s_theory), total_cost(p_gb, s_cost_oof), int(yb.sum() * c_fn)],
})
print(tab_cost.to_string(index=False))
print("equivalent threshold for weighted boosting:", round(s_weighted, 3), "-> cost", total_cost(p_gbw, s_weighted), "| at 0.5:", total_cost(p_gbw, 0.5))

rng = np.random.default_rng(2)
yv = yb.values
diff = []
for _ in range(500):
    idx = rng.integers(0, len(yv), len(yv))
    c_a = (((p_gb[idx] < s_theory) & (yv[idx] == 1)).sum() * c_fn + ((p_gb[idx] >= s_theory) & (yv[idx] == 0)).sum() * c_fp)
    c_b = (((p_gbw[idx] < 0.5) & (yv[idx] == 1)).sum() * c_fn + ((p_gbw[idx] >= 0.5) & (yv[idx] == 0)).sum() * c_fp)
    diff.append(c_b - c_a)
lo, hi = np.percentile(diff, [2.5, 97.5])
print(f"cost of weighted boosting at 0.5 minus cost of boosting at the theoretical threshold, in dollars: mean {np.mean(diff):.0f}, 95% interval [{lo:.0f}, {hi:.0f}]")

fig, ax = plt.subplots(figsize=(6.2, 3.8))
ax.plot(thresholds_c, np.array(costs_gb) / 1000, color=BLUE, lw=1.8)
ax.axvline(s_theory, color=ORANGE, lw=1.4, ls="--")
ax.text(s_theory + 0.01, max(costs_gb) / 1000 * 0.9, f"theoretical threshold {s_theory:.3f}", color=ORANGE, fontsize=8)
ax.axvline(0.5, color=MUTED, lw=1, ls=":")
ax.text(0.51, max(costs_gb) / 1000 * 0.9, "threshold 0.5", color=MUTED, fontsize=8)
ax.set_xlabel("decision threshold")
ax.set_ylabel("total cost on the test set (thousands of $)")
ax.set_title("The cost depends on the threshold, and the default threshold is not the right one", fontsize=10)
plt.tight_layout()
plt.savefig("figures/ch04-cost-threshold.png", dpi=200, bbox_inches="tight")
plt.close()
```
<!--output-->
```text
                                    decision rule  total cost on the test set ($)
                          threshold 0.5 (default)                            7155
                      theoretical threshold 0.048                            5575
threshold minimizing the out-of-fold cost (0.025)                            5420
                            no alert (lazy model)                           14600
equivalent threshold for weighted boosting: 0.86 -> cost 5365 | at 0.5: 4595
cost of weighted boosting at 0.5 minus cost of boosting at the theoretical threshold, in dollars: mean -1031, 95% interval [-2198, -37]
```

```python hide-code
print(tab_cost.to_string(index=False))
print(f"weighted boosting, threshold 0.5: cost ${total_cost(p_gbw, 0.5)}; at the corrected equivalent threshold {s_weighted:.2f}: ${total_cost(p_gbw, s_weighted)}")
print("cost of weighted boosting at 0.5 minus cost of boosting at the theoretical threshold, in dollars:")
print(f"mean {np.mean(diff):.0f}, 95% interval [{lo:.0f}, {hi:.0f}]")
```
<!--output-->
```text
                                    decision rule  total cost on the test set ($)
                          threshold 0.5 (default)                            7155
                      theoretical threshold 0.048                            5575
threshold minimizing the out-of-fold cost (0.025)                            5420
                            no alert (lazy model)                           14600
weighted boosting, threshold 0.5: cost $4595; at the corrected equivalent threshold 0.86: $5365
cost of weighted boosting at 0.5 minus cost of boosting at the theoretical threshold, in dollars:
mean -1031, 95% interval [-2198, -37]
```

![Total cost of the decision errors on the 18,000 test orders as a function of the threshold, for boosting: the cost is lowest for low thresholds, well below 0.5.](figures/ch04-cost-threshold.png)

In code, applying a threshold is a simple comparison of the predicted probability:

```python
proba = gb.predict_proba(Xb)[:, 1]            # fraud probability of each test order
alert = proba >= 0.048                        # block as soon as the probability exceeds the threshold
print(alert.sum(), "orders blocked out of", len(alert))
```
<!--output-->
```text
231 orders blocked out of 18000
```

The table and the figure say three things. (1) The default threshold of 0.5 is **the most expensive** of the three thresholds in the table: \$7,155. (2) The theoretical threshold of 0.048 cuts the cost by 22% (\$5,575), and the threshold that minimizes the cost on the out-of-fold predictions (0.025) gives a similar result (\$5,420): with 146 frauds, the formula is enough, without hunting for the exact threshold. (3) Blocking nothing would cost \$14,600.

**Weighted** boosting, at its default threshold of 0.5, costs \$4,595: less than all the previous rows. This should not be seen as a miracle of weighting. The weights changed the **trees themselves**, not only the probabilities (4.3.2). And the advantage, \$1,031 on average, is measured with a wide margin (95% interval by bootstrap of the test set: from −\$2,198 to −\$37): it barely excludes zero, but the bootstrap only resamples the test set and **ignores the variability due to training**. With 146 frauds, remember above all the solid finding: **the default threshold is bad** as soon as the errors do not cost the same.

> 💡 **The role of weights, revisited.** Weighting the classes, resampling and moving the threshold are **three ways to get the same effect**: changing the tradeoff between false negatives and false positives. If you know your costs, the cleanest way is to **let the model learn faithful probabilities, then choose the threshold from the costs**. Weights and resampling are conveniences when the algorithm learns poorly from rare positives, not goals in themselves.

### 4.3.6 Comparing honestly: and moderate imbalance?

With 146 test frauds, any comparison of two strategies carries a **large uncertainty**. Let us measure it with a bootstrap of the test set (Volume I, section 3.3.5): we resample the 18,000 test orders 500 times, and observe the spread of the PR-AUC.

```python hide
rng = np.random.default_rng(1)
n_b = len(yb)
yv = yb.values
bs = {"boosting": [], "weighted boosting": [], "difference": []}
for _ in range(500):
    idx = rng.integers(0, n_b, n_b)
    a, b = average_precision_score(yv[idx], p_gb[idx]), average_precision_score(yv[idx], p_gbw[idx])
    bs["boosting"].append(a); bs["weighted boosting"].append(b); bs["difference"].append(b - a)
for k, v in bs.items():
    lo, hi = np.percentile(v, [2.5, 97.5])
    print(f"{k:18s} mean {np.mean(v):.3f}  95% interval [{lo:.3f}, {hi:.3f}]")
```
<!--output-->
```text
boosting           mean 0.623  95% interval [0.543, 0.701]
weighted boosting  mean 0.642  95% interval [0.561, 0.716]
difference         mean 0.020  95% interval [-0.028, 0.072]
```

```python hide-code
for k, v in bs.items():
    lo, hi = np.percentile(v, [2.5, 97.5])
    print(f"{k:18s} mean {np.mean(v):.3f}  95% interval [{lo:.3f}, {hi:.3f}]")
```
<!--output-->
```text
boosting           mean 0.623  95% interval [0.543, 0.701]
weighted boosting  mean 0.642  95% interval [0.561, 0.716]
difference         mean 0.020  95% interval [-0.028, 0.072]
```

The intervals of the PR-AUC of boosting and weighted boosting **overlap widely**, and the interval of their difference contains zero. We have **no evidence** that weighting improves the ranking of the boosting model; only the shift in the decision threshold is real.

That leaves the case of **moderate imbalance**, that of customer churn (14%). Do the same strategies change anything there?

```python hide
customers = pd.read_csv("data/customers_ml.csv")
yc = customers["churn_90d"]
Xc = pd.get_dummies(customers.drop(columns=["customer_id", "churn_90d", "spend_6m", "true_segment", "orders_after_target"]), dtype=float)
Xca, Xcb, yca, ycb = train_test_split(Xc, yc, test_size=0.25, random_state=0, stratify=yc)
rows = []
for name, m in [("boosting", HistGradientBoostingClassifier(random_state=0, max_iter=100)),
                ("weighted boosting", HistGradientBoostingClassifier(random_state=0, max_iter=100, class_weight="balanced"))]:
    m.fit(Xca, yca)
    p = m.predict_proba(Xcb)[:, 1]
    for s in (0.5,):
        pr = (p >= s).astype(int)
        rows.append({"model": name, "ROC-AUC": roc_auc_score(ycb, p), "PR-AUC": average_precision_score(ycb, p),
                     "precision at 0.5": precision_score(ycb, pr), "recall at 0.5": recall_score(ycb, pr)})
tab_churn = pd.DataFrame(rows).round(3)
print("churners:", round(yc.mean() * 100, 1), "%; accuracy of the lazy model:", round((ycb == 0).mean(), 3))
print(tab_churn.to_string(index=False))
```
<!--output-->
```text
churners: 14.0 %; accuracy of the lazy model: 0.86
            model  ROC-AUC  PR-AUC  precision at 0.5  recall at 0.5
         boosting    0.899   0.655             0.689          0.458
weighted boosting    0.899   0.663             0.504          0.717
```

```python hide-code
print(tab_churn.to_string(index=False))
```
<!--output-->
```text
            model  ROC-AUC  PR-AUC  precision at 0.5  recall at 0.5
         boosting    0.899   0.655             0.689          0.458
weighted boosting    0.899   0.663             0.504          0.717
```

With 14% of positives, the two models have almost the same ranking (similar ROC-AUC and PR-AUC); weighting mostly moves the precision-recall tradeoff at 0.5, as before. **An imbalance of this order calls for no special treatment**: a good model, reliable probabilities, and a threshold chosen according to the use (for example, contacting the 10% of customers most at risk, if that is what the customer service team can handle). The precautions of this section come into their own when the rare class falls below a few percent.

> ✅ **Key takeaways (imbalanced classes).** (1) Judge with precision, recall and PR-AUC, never with accuracy. (2) Class weights and resampling **shift the probabilities and the implicit threshold**; in general, they do not improve the ranking. (3) The **decision threshold** is chosen from the costs, on out-of-fold predictions, never on the test set. (4) Resample only inside the training folds. (5) With few test positives, **put a figure on the uncertainty** of your comparisons.

> 📒 **Practice.** Workbook, chapter 4: application 4.5 (comparing all the strategies on the frauds) and application 4.6 (choosing a threshold from the costs); exercises 4.9 to 4.11.
