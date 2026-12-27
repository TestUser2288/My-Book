## 5.1 Metrics

A metric answers a precise question. Choosing the one that answers the **right** question, before comparing models, saves weeks of work in the wrong direction. This section follows a thread: we start from a model that outputs a **score** for each customer, we turn it into a **decision** (contact them or not) by choosing a threshold, then we measure the **value** of that decision.

### 5.1.1 What we measure: a score, a decision, a value

Three things are often confused, and each has its own measures.

- The **score** (or probability) that the model gives to each customer. We judge it with measures that do not depend on any threshold: the **AUC**, the **average precision**, the **log loss**, the **Brier score**.
- The **decision** obtained by comparing the score with a **threshold**: "contact if the risk exceeds $t$". We judge it with measures that depend on the threshold: accuracy, precision, recall, $F_1$…
- The **value** of that decision, in dollars: what the campaign brings in, once its costs are deducted. It is the only measure that matters to the owner, and the one that lets us choose the threshold.

> 💡 **Intuition.** A thermometer (the score) is not a diagnosis (the decision), and a diagnosis is not a successful treatment (the value). A good thermometer is necessary; it is never enough.

From here on, **the positive case is churn** (`churn_90d` = 1). We call a customer who leaves a *positive*, and a customer whom the model flags as risky an *alert*.

```python hide
# --- confusion matrix and metrics at the 0.5 threshold (boosting)
p = P["boosting"]; yt = yte.to_numpy()
yhat = (p >= 0.5).astype(int)
tn, fp, fn, tp = M.confusion_matrix(yt, yhat).ravel()
print("tn fp fn tp:", tn, fp, fn, tp, "| positives", int(yt.sum()), "negatives", int((1 - yt).sum()))
print("accuracy", round((tn + tp) / len(yt), 4), "| precision", round(tp / (tp + fp), 4), "| recall", round(tp / (tp + fn), 4),
      "| specificity", round(tn / (tn + fp), 4))
print("F1", round(M.f1_score(yt, yhat), 4), "| F2", round(M.fbeta_score(yt, yhat, beta=2), 4), "| F0.5", round(M.fbeta_score(yt, yhat, beta=0.5), 4),
      "| MCC", round(M.matthews_corrcoef(yt, yhat), 4), "| accuracy of the \"nobody leaves\" model", round(1 - yt.mean(), 4))
# --- AUC = probability that a positive scores higher than a negative
pos, neg = p[yt == 1], p[yt == 0]
prob = (pos[:, None] > neg[None, :]).mean() + 0.5 * (pos[:, None] == neg[None, :]).mean()
print("P(score+ > score-) =", round(prob, 4), "| AUC =", round(M.roc_auc_score(yt, p), 4), "| pairs:", len(pos) * len(neg))
# --- thresholds
for t in [0.1, 0.2, 0.3, 0.5]:
    yh = (p >= t).astype(int)
    print(f"threshold {t:.1f}: alerts {yh.sum():4d}  precision {M.precision_score(yt, yh):.3f}  recall {M.recall_score(yt, yh):.3f}  F1 {M.f1_score(yt, yh):.3f}")
```
<!--output-->
```text
tn fp fn tp: 1996 67 174 163 | positives 337 negatives 2063
accuracy 0.8996 | precision 0.7087 | recall 0.4837 | specificity 0.9675
F1 0.575 | F2 0.5165 | F0.5 0.6484 | MCC 0.5325 | accuracy of the "nobody leaves" model 0.8596
P(score+ > score-) = 0.8971 | AUC = 0.8971 | pairs: 695231
threshold 0.1: alerts  692  precision 0.399  recall 0.819  F1 0.536
threshold 0.2: alerts  460  precision 0.517  recall 0.706  F1 0.597
threshold 0.3: alerts  350  precision 0.603  recall 0.626  F1 0.614
threshold 0.5: alerts  230  precision 0.709  recall 0.484  F1 0.575
```

### 5.1.2 The confusion matrix and its derivatives

Let us fix a threshold. Each customer falls into one of the four cells of the table that crosses reality with prediction:

| | Predicted: stays | Predicted: leaves |
|---|---|---|
| **Actual: stays** | true negatives (TN) | false positives (FP), the *false alarms* |
| **Actual: leaves** | false negatives (FN), the *missed churners* | true positives (TP) |

**An example entirely by hand.** Out of 1,000 customers, 140 are going to leave. The model issues 120 alerts, 84 of which are correct. So TP = 84, FP = 120 − 84 = 36, FN = 140 − 84 = 56 and TN = 1,000 − 84 − 36 − 56 = 824. From these four numbers:

- the **accuracy** is the share of right answers: $\dfrac{TP+TN}{n}=\dfrac{84+824}{1000}=0.908$;
- the **precision** is the share of alerts that are correct: $\dfrac{TP}{TP+FP}=\dfrac{84}{120}=0.70$;
- the **recall** (or *sensitivity*, or true positive rate) is the share of churners detected: $\dfrac{TP}{TP+FN}=\dfrac{84}{140}=0.60$;
- the **specificity** is the share of staying customers rightly left in peace: $\dfrac{TN}{TN+FP}=\dfrac{824}{860}\approx0.958$; its complement, $1-$ specificity, is the **false alarm rate** (or false positive rate, FPR);
- the **$F_1$** is the **harmonic** mean of precision and recall: $F_1=\dfrac{2PR}{P+R}=\dfrac{2\times0.7\times0.6}{1.3}\approx0.646$.

The $F_1$ gives equal weight to precision and recall. If missing a churner costs more than a false alarm, we use its generalization, the **$F_\beta$**: $F_\beta=\dfrac{(1+\beta^2)\,PR}{\beta^2P+R}$. With $\beta=2$, recall is treated as twice as important as precision ($F_2\approx0.618$ here); with $\beta=0.5$, it is the reverse ($F_{0.5}\approx0.677$).

Finally, the **Matthews correlation coefficient** (MCC) sums up the four cells in a single number between $-1$ and $1$:
$$\text{MCC}=\dfrac{TP\cdot TN-FP\cdot FN}{\sqrt{(TP+FP)(TP+FN)(TN+FP)(TN+FN)}},$$
here $\dfrac{69{,}216-2{,}016}{\sqrt{120\cdot140\cdot860\cdot880}}\approx0.596$. It is the correlation between prediction and reality; it remains informative even when the classes are very imbalanced.

> ⚠️ **The accuracy trap.** Here, a model that always answered "nobody leaves" would have an accuracy of $860/1000=86\%$. Our model, at 90.8%, therefore does only about five points better, even though it detected 60% of the churners. When a class is rare, accuracy mostly rewards caution. Always compare it with that of the "always the majority class" model.

Now let us see these measures on the **actual** test set (2,400 customers, 337 of them churners), with boosting and the usual threshold of 0.5.

```python hide
# check of the example worked by hand (1,000 customers, 140 churners, 120 alerts of which 84 are correct)
TP, FP, FN, TN = 84, 36, 56, 824
P_, R_ = TP / (TP + FP), TP / (TP + FN)
print("accuracy", (TP + TN) / 1000, "| precision", P_, "| recall", R_, "| specificity", round(TN / (TN + FP), 4))
print("F1", round(2 * P_ * R_ / (P_ + R_), 4), "| F2", round(5 * P_ * R_ / (4 * P_ + R_), 4), "| F0.5", round(1.25 * P_ * R_ / (0.25 * P_ + R_), 4),
      "| MCC", round((TP * TN - FP * FN) / np.sqrt((TP + FP) * (TP + FN) * (TN + FP) * (TN + FN)), 4))
```
<!--output-->
```text
accuracy 0.908 | precision 0.7 | recall 0.6 | specificity 0.9581
F1 0.6462 | F2 0.6176 | F0.5 0.6774 | MCC 0.596
```

Here are the four cells:

| | Predicted: stays | Predicted: leaves |
|---|---:|---:|
| **Actual: stays** (2,063) | 1,996 | 67 |
| **Actual: leaves** (337) | 174 | 163 |

They give: accuracy 0.900 (against 0.860 for "nobody leaves"), precision 0.709, recall 0.484, specificity 0.968, $F_1=0.575$, $F_2=0.517$, $F_{0.5}=0.648$ and MCC = 0.533. The reading is crystal clear: when the model raises an alert, it is right seven times out of ten, but it lets more than half of the churners slip through.

```python
from sklearn.metrics import confusion_matrix, precision_score, recall_score, roc_auc_score

yhat = (p >= 0.5).astype(int)                     # p: probabilities predicted by boosting on the test set
print(confusion_matrix(yt, yhat))                 # rows: reality; columns: prediction
print(round(precision_score(yt, yhat), 3), round(recall_score(yt, yhat), 3), round(roc_auc_score(yt, p), 3))
```
<!--output-->
```text
[[1996   67]
 [ 174  163]]
0.709 0.484 0.897
```

These measures take one line each in `scikit-learn`. The hard part is **reading** them.

### 5.1.3 The threshold changes everything

There is nothing sacred about the 0.5 threshold: it is "natural" only if false alarms and missed churners cost the same. Let us see what becomes of the same model output at other thresholds:

| Threshold | Alerts | Precision | Recall | $F_1$ |
|---:|---:|---:|---:|---:|
| 0.1 | 692 | 0.399 | 0.819 | 0.536 |
| 0.2 | 460 | 0.517 | 0.706 | 0.597 |
| 0.3 | 350 | 0.603 | 0.626 | 0.614 |
| 0.5 | 230 | 0.709 | 0.484 | 0.575 |

When we lower the threshold, we flag more customers: **recall goes up** (we detect more churners) but **precision goes down** (more false alarms). It is a **tradeoff**, not a setting to optimize once and for all. The $F_1$ peaks around 0.3, but this "maximum" says nothing about what really matters to the shop; we will come back to it in 5.1.7 when we turn to costs.

> 💡 **What to remember about the threshold.** The same model can be a cautious detector (precision 71%, recall 48%) or a broad one (precision 40%, recall 82%). Comparing two models at an arbitrary threshold mixes up the quality of the score and the choice of the threshold. To judge the **score** alone, we need measures that sweep through all the thresholds.

### 5.1.4 The ROC curve and the AUC

The **ROC curve** (*Receiver Operating Characteristic*) sweeps through every possible threshold. For each threshold $t$, it places a point whose x-coordinate is the false alarm rate $\mathrm{FPR}(t)$ and whose y-coordinate is the recall $\mathrm{TPR}(t)$. A very high threshold flags nobody: we are at $(0,0)$. A zero threshold flags everybody: we are at $(1,1)$. In between, the closer the curve gets to the top left corner $(0,1)$, the better the score; the diagonal corresponds to chance.

```python hide
# --- ROC and PR curves of the three models
color = {"logistic": "#2a78d6", "forest": "#1baf7a", "boosting": "#eb6834"}
fig, ax = plt.subplots(1, 2, figsize=(10.5, 4.3))
for k, pk in P.items():
    f, t, _ = M.roc_curve(yt, pk); ax[0].plot(f, t, color=color[k], lw=1.8)
    p_, r_, _ = M.precision_recall_curve(yt, pk); ax[1].plot(r_, p_, color=color[k], lw=1.8)
    ax[0].text(0.5, {"logistic": 0.16, "forest": 0.24, "boosting": 0.32}[k], f"{k} (AUC {M.roc_auc_score(yt, pk):.3f})", color=color[k], fontsize=9)
    ax[1].text(0.17, {"logistic": 0.20, "forest": 0.27, "boosting": 0.34}[k], f"{k} (AP {M.average_precision_score(yt, pk):.3f})", color=color[k], fontsize=9)
ax[0].plot([0, 1], [0, 1], color="#898781", lw=1, ls="--"); ax[0].text(0.74, 0.62, "chance", color="#898781", fontsize=9)
ax[1].axhline(yt.mean(), color="#898781", lw=1, ls="--"); ax[1].text(0.17, yt.mean() + 0.012, f"chance: {yt.mean():.2f}", color="#898781", fontsize=9)
ax[0].set_xlabel("false alarm rate (1 − specificity)"); ax[0].set_ylabel("recall (true positive rate)"); ax[0].set_title("ROC curve")
ax[1].set_xlabel("recall"); ax[1].set_ylabel("precision"); ax[1].set_title("Precision-recall curve")
plt.tight_layout(); plt.savefig("figures/ch05-roc-pr.png", dpi=200, bbox_inches="tight"); plt.close()
# --- ROC does not react to prevalence, PR does: multiply the negatives by 10 (weights)
w = np.where(yt == 0, 10.0, 1.0)
print("AUC:", round(M.roc_auc_score(yt, p), 4), "->", round(M.roc_auc_score(yt, p, sample_weight=w), 4),
      "| AP:", round(M.average_precision_score(yt, p), 4), "->", round(M.average_precision_score(yt, p, sample_weight=w), 4),
      "| prevalence:", round(yt.mean(), 3), "->", round(float((w * yt).sum() / w.sum()), 3))
# --- log loss and Brier by hand
eps = 1e-15; pc = np.clip(p, eps, 1 - eps)
print("log loss by hand", round(float(-(yt * np.log(pc) + (1 - yt) * np.log(1 - pc)).mean()), 4), "| Brier by hand", round(float(((p - yt) ** 2).mean()), 4),
      "| Brier of the constant model", round(float(((yt.mean() - yt) ** 2).mean()), 4), "| constant log loss", round(float(-(yt.mean() * np.log(yt.mean()) + (1 - yt.mean()) * np.log(1 - yt.mean()))), 4))
```
<!--output-->
```text
AUC: 0.8971 -> 0.8971 | AP: 0.6496 -> 0.2343 | prevalence: 0.14 -> 0.016
log loss by hand 0.2548 | Brier by hand 0.0758 | Brier of the constant model 0.1207 | constant log loss 0.4057
```

![ROC curves (left) and precision-recall curves (right) of the three models on the test set. Boosting dominates, but the gap is much easier to see on the precision-recall curve.](figures/ch05-roc-pr.png)

**The area under the ROC curve** (AUC) sums up the curve in a number between 0.5 (chance) and 1 (perfect ranking). It has a remarkable probabilistic interpretation.

> 📐 **Proof: the AUC is a probability.** Let $S^+$ be the score of a churner drawn at random and $S^-$ that of a staying customer drawn at random, independently. For a threshold $t$, $\mathrm{TPR}(t)=P(S^+>t)$ and $\mathrm{FPR}(t)=P(S^->t)$. As $t$ runs from the largest value to the smallest, $\mathrm{FPR}$ increases from $0$ to $1$, and its "speed" is the density $f^-$ of $S^-$: $d\,\mathrm{FPR}=-f^-(t)\,dt$. So
> $$\mathrm{AUC}=\int \mathrm{TPR}\;d\mathrm{FPR}=\int_{-\infty}^{+\infty}P(S^+>t)\,f^-(t)\,dt=P(S^+>S^-),$$
> where the last equality is the law of total probability, conditioning on the value $S^-=t$. (When two scores are tied, we count half a pair.) $\blacksquare$

**The AUC is therefore the probability that a customer who leaves has a higher score than a customer who stays.** An AUC of 0.90 means: if you take a churner and a staying customer at random, the model puts them in the right order nine times out of ten. On our test set, there are $337\times2{,}063=695{,}231$ (churner, stayer) pairs; comparing them one by one, we find exactly the same value as the AUC calculation: **0.8971**.

This is the same thing as the **$U$ statistic of the Mann-Whitney test** (volume I, section 3.7.2): $\mathrm{AUC}=U/(n^+n^-)$. Testing whether two models have the same AUC means comparing ranks.

> ⚠️ **The AUC says nothing about calibration or the threshold.** Two scores that rank the customers in the same order have exactly the same AUC, even if one announces 1% and the other 90% for the same customer. The AUC measures the **ranking**, not the accuracy of the probabilities (see 5.2).

### 5.1.5 Precision-recall: what the ROC curve does not see

The right-hand curve of the figure plots **precision against recall**. Its summary is the **average precision** (AP): $\mathrm{AP}=\sum_n(R_n-R_{n-1})P_n$, the mean of the precisions reached at each newly detected churner. "Chance" is not a diagonal here: it is a horizontal line at the height of the **prevalence** (14% here).

Why two curves? Because they do not react in the same way when positives are rare. The ROC curve compares **rates** computed separately among the positives and among the negatives; precision mixes the two populations: its value depends on the **number of negatives**. An experiment shows it well. Let us multiply (with a weight) the number of staying customers by 10, without changing the scores: the prevalence falls from 14% to 1.6%.

| | Before | After (negatives × 10) |
|---|---:|---:|
| Prevalence | 0.140 | 0.016 |
| **AUC** | 0.8971 | **0.8971** |
| **Average precision** | 0.6496 | **0.2343** |

The AUC did not move by a thousandth; the average precision collapsed. And rightly so: with 10 times more staying customers, an alert is much more likely to be a false alarm. The ROC curve calls this model "as good as before" because it looks at the ranking; the precision-recall curve describes what you will live with in practice, namely a mountain of false alarms.

> 💡 **Rule of thumb.** When positives are rare (fraud at 1%, churn at 5%…) and they are the ones you care about, **look at the precision-recall curve**. The AUC remains handy for comparing rankings, but it can stay high (0.95!) for a model whose alerts are 90% false.

### 5.1.6 Judging the probabilities: log loss and Brier score

The previous measures look only at the **order** of the scores. If we want to use the probability itself (to compute an expected cost, for example), we need a measure that judges its **accuracy**. Two are standard. For $n$ customers with predicted probabilities $\hat p_i$ and outcomes $y_i\in\{0,1\}$:

$$\text{log loss}=-\frac1n\sum_i\bigl[y_i\ln\hat p_i+(1-y_i)\ln(1-\hat p_i)\bigr],$$

$$\text{Brier}=\frac1n\sum_i(\hat p_i-y_i)^2.$$

The log loss is the **negative log-likelihood** (averaged per customer): it is what logistic regression minimizes (volume II, section 2.2). It punishes very hard a model that announces "1%" for an event that does happen. The Brier score is the mean squared error of the probabilities: gentler, but more robust.

Both measures are **proper scoring rules**: in expectation, they are minimized by announcing the **true** probability. For the Brier score, this is immediate. If the true probability of churn, for a type of customer, is $q$, and we announce $p$, then $E[(p-Y)^2]=(p-q)^2+q(1-q)$: the first term vanishes exactly when $p=q$, and the second is the irreducible share of uncertainty. There is no way to "cheat" by exaggerating or by playing things down.

We need a reference point. The constant model, which announces 14% to everyone, has a Brier score of $0.14\times0.86\approx0.1207$ and a log loss of 0.4057. Our boosting model gets 0.0758 and 0.2548, a **37% gain on the Brier score** (the "skill score" $1-0.0758/0.1207$). Logistic regression is at 0.0872 and 0.2886: better than chance, not as good as the forest (0.0808; 0.2687) or boosting. The order is the same as with the AUC, but this is not a rule: in 5.2 we will see models with a good AUC and a bad Brier score.

### 5.1.7 Choosing the threshold from the costs

Here at last is a way to choose a threshold that means something. The owner wants to make a retention offer to at-risk customers. Each contact costs \$5. A contacted customer who was about to leave is "saved" with a probability of 40%, and a saved customer is worth \$60 of future margin. For a customer whose probability of churn is $p$, the **expected net gain** of a contact is

$$g(p)=p\times0.4\times60-5=24\,p-5.$$

> 📐 **The optimal threshold.** We should contact the customer if and only if $g(p)>0$, that is, if $p>\dfrac{5}{24}\approx0.208$. More generally, with a contact cost $c$, a probability of success $s$ and a value $V$, the optimal threshold is $t^\star=\dfrac{c}{sV}$. It depends only on the economics of the problem, not on the model. (In the classical form of "misclassification costs", $t^\star=\dfrac{C_{FP}}{C_{FP}+C_{FN}}$.)

This formula assumes that $p$ is a **true** probability: we therefore need a calibrated model (section 5.2). Let us check it on the test set, by counting the net gain achieved at each threshold:

```python hide
# --- choose a threshold from the costs: contact = $5, saving a churner = 40% chance, value $60 -> expected gain of a contact: 24 p - 5
contact_cost, p_success, value = 5.0, 0.4, 60.0
def net_gain(t, score=p):
    contacted = score >= t
    return float((p_success * value * yt[contacted]).sum() - contact_cost * contacted.sum())
t_theo = contact_cost / (p_success * value)
grid = np.round(np.arange(0.02, 0.80, 0.01), 2)
gains = np.array([net_gain(t) for t in grid])
t_best = grid[gains.argmax()]
print("theoretical threshold c/(s V) =", round(t_theo, 4), "| best threshold on the grid =", t_best, "| max gain =", round(gains.max(), 1))
for t in [0.1, 0.2, 0.208, 0.3, 0.5]:
    print(f"threshold {t:.3f}: contacts {int((p >= t).sum()):4d}  net gain ${net_gain(t):8.1f}")
print("contact everyone: $", round(net_gain(0.0), 1), "| contact no one: $ 0")
fig, ax = plt.subplots(figsize=(7.5, 4))
ax.plot(grid, gains, color="#2a78d6", lw=2); ax.axvline(t_theo, color="#eb6834", ls="--", lw=1.3); ax.axhline(0, color="#898781", lw=0.8)
ax.text(t_theo + 0.01, gains.min() * 0.15, f"theoretical threshold {t_theo:.3f}", color="#eb6834", fontsize=9)
ax.plot([t_best], [gains.max()], "o", color="#eb6834"); ax.set_xlabel("threshold on the probability of churn"); ax.set_ylabel("net gain of the campaign ($)")
ax.set_title("The threshold is chosen from the costs, not set at 0.5"); plt.tight_layout(); plt.savefig("figures/ch05-cost-threshold.png", dpi=200, bbox_inches="tight"); plt.close()
```
<!--output-->
```text
theoretical threshold c/(s V) = 0.2083 | best threshold on the grid = 0.18 | max gain = 3473.0
threshold 0.100: contacts  692  net gain $  3164.0
threshold 0.200: contacts  460  net gain $  3412.0
threshold 0.208: contacts  446  net gain $  3386.0
threshold 0.300: contacts  350  net gain $  3314.0
threshold 0.500: contacts  230  net gain $  2762.0
contact everyone: $ -3912.0 | contact no one: $ 0
```

| Threshold | Customers contacted | Net gain |
|---:|---:|---:|
| 0.10 | 692 | \$3,164 |
| 0.20 | 460 | \$3,412 |
| 0.208 (theoretical) | 446 | \$3,386 |
| 0.30 | 350 | \$3,314 |
| 0.50 (usual) | 230 | \$2,762 |
| contact everyone | 2,400 | −\$3,912 |

![Net gain of the campaign as a function of the threshold. The observed maximum is reached around 0.18; the curve is flat between 0.15 and 0.30.](figures/ch05-cost-threshold.png)

The message is threefold. First, **the 0.5 threshold leaves about \$700 on the table** (\$2,762 against \$3,473 at the best threshold of the grid, 0.18). Next, the theoretical threshold (0.208) gives \$3,386, that is, \$87 less than the observed maximum: the curve is flat around the optimum, and the exact optimum on a set of 2,400 customers is noisy. Finally, **contacting everyone loses money**: that is what a campaign without a model does in practice.

> ⚠️ **The gain measured on the test set is there to illustrate, not to choose.** To choose the threshold in a real project, use the **calibration** set (or cross-validation), then measure one last time on the test set.

### 5.1.8 Gain and lift: the marketing view

A campaign often has no threshold: it has a **budget** ("we can contact 20% of the customers"). We then rank the customers by decreasing score, cut them into tenths (deciles), and look at where the churners are.

```python hide
# --- gain and lift by decile
order = np.argsort(-p); ys = yt[order]; n = len(ys)
dec = pd.DataFrame({"decile": np.repeat(np.arange(1, 11), n // 10), "y": ys[: (n // 10) * 10]})
tab = dec.groupby("decile")["y"].agg(customers="size", churners="sum")
tab["rate"] = tab["churners"] / tab["customers"]; tab["lift"] = tab["rate"] / yt.mean(); tab["cum_captured"] = tab["churners"].cumsum() / tab["churners"].sum()
print(tab.round(3).to_string())
fig, ax = plt.subplots(figsize=(6.5, 4.3))
for k, pk in P.items():
    o = np.argsort(-pk); cum = np.cumsum(yt[o]) / yt.sum(); ax.plot(np.arange(1, n + 1) / n, cum, color=color[k], lw=1.8)
ax.plot([0, 1], [0, 1], color="#898781", ls="--", lw=1); ax.set_xlabel("share of customers contacted (ranked by score)"); ax.set_ylabel("share of churners reached")
ax.text(0.55, 0.40, "boosting", color=color["boosting"], fontsize=9); ax.text(0.55, 0.32, "forest", color=color["forest"], fontsize=9); ax.text(0.55, 0.24, "logistic", color=color["logistic"], fontsize=9)
ax.set_title("Gain curve"); plt.tight_layout(); plt.savefig("figures/ch05-gain.png", dpi=200, bbox_inches="tight"); plt.close()
```
<!--output-->
```text
        customers  churners   rate   lift  cum_captured
decile                                                 
1             240       168  0.700  4.985         0.499
2             240        76  0.317  2.255         0.724
3             240        36  0.150  1.068         0.831
4             240        27  0.112  0.801         0.911
5             240        10  0.042  0.297         0.941
6             240        11  0.046  0.326         0.973
7             240         6  0.025  0.178         0.991
8             240         1  0.004  0.030         0.994
9             240         2  0.008  0.059         1.000
10            240         0  0.000  0.000         1.000
```

```python hide
# --- multiclass: predict the latent class (segment) from the behaviors
seg = c["true_segment"]
gm = HistGradientBoostingClassifier(random_state=0).fit(Xtr, seg.loc[Xtr.index])
ps = gm.predict(Xte); ys_ = seg.loc[Xte.index].to_numpy()
print("matrix (rows = true segment):\n", M.confusion_matrix(ys_, ps))
print("accuracy", round(M.accuracy_score(ys_, ps), 4), "| macro F1", round(M.f1_score(ys_, ps, average="macro"), 4), "| micro F1", round(M.f1_score(ys_, ps, average="micro"), 4),
      "| weighted F1", round(M.f1_score(ys_, ps, average="weighted"), 4))
print("recall by class", np.round(M.recall_score(ys_, ps, average=None), 3), "| class sizes", np.bincount(ys_))
# --- regression: spend over 6 months (36% of zeros in the test set)
yr = c["spend_6m"]
gr = __import__("sklearn.ensemble", fromlist=["HistGradientBoostingRegressor"]).HistGradientBoostingRegressor(max_iter=150, random_state=0).fit(Xtr, yr.loc[Xtr.index])
yt_r = yr.loc[Xte.index].to_numpy(); pr = np.clip(gr.predict(Xte), 0, None)
mae = M.mean_absolute_error(yt_r, pr); rmse = M.mean_squared_error(yt_r, pr) ** 0.5; r2 = M.r2_score(yt_r, pr)
mu = yr.loc[Xtr.index].mean()
print("share of zeros", round((yt_r == 0).mean(), 3), "| mean", round(yt_r.mean(), 1), "| standard deviation", round(yt_r.std(), 1))
print("MAE", round(mae, 2), "RMSE", round(rmse, 2), "R2", round(r2, 4), "| baseline (training mean) MAE", round(M.mean_absolute_error(yt_r, np.full_like(yt_r, mu)), 2),
      "RMSE", round(M.mean_squared_error(yt_r, np.full_like(yt_r, mu)) ** 0.5, 2), "| baseline (median =", float(yr.loc[Xtr.index].median()), ") MAE", round(M.mean_absolute_error(yt_r, np.full_like(yt_r, yr.loc[Xtr.index].median())), 2))
pos_ = yt_r > 0
print("MAPE on spends > 0:", round(float((np.abs(yt_r[pos_] - pr[pos_]) / yt_r[pos_]).mean()), 3), "| number of zeros (MAPE impossible):", int((~pos_).sum()),
      "| sMAPE:", round(float((2 * np.abs(yt_r - pr) / (np.abs(yt_r) + np.abs(pr) + 1e-9)).mean()), 3))
e2 = (yt_r - pr) ** 2; top = np.sort(e2)[::-1]
print("share of the squared error due to the worst 1% of errors:", round(float(top[: len(top) // 100].sum() / top.sum()), 3), "| share of the absolute error:", round(float(np.sort(np.abs(yt_r - pr))[::-1][: len(top) // 100].sum() / np.abs(yt_r - pr).sum()), 3))
gq = __import__("sklearn.ensemble", fromlist=["HistGradientBoostingRegressor"]).HistGradientBoostingRegressor(loss="quantile", quantile=0.9, max_iter=150, random_state=0).fit(Xtr, yr.loc[Xtr.index])
q90 = np.clip(gq.predict(Xte), 0, None)
def pinball(yv, qv, tau): return float(np.mean(np.maximum(tau * (yv - qv), (tau - 1) * (yv - qv))))
print("0.9 quantile: pinball loss of the quantile model", round(pinball(yt_r, q90, 0.9), 3), "| of the mean model", round(pinball(yt_r, pr, 0.9), 3), "| share of y <= predicted q90:", round(float((yt_r <= q90).mean()), 3), "| for the mean model:", round(float((yt_r <= pr).mean()), 3))
```
<!--output-->
```text
matrix (rows = true segment):
 [[873  44   0  19]
 [ 30 655   5  13]
 [  0   1 478   0]
 [ 31   7   0 244]]
accuracy 0.9375 | macro F1 0.9328 | micro F1 0.9375 | weighted F1 0.9374
recall by class [0.933 0.932 0.998 0.865] | class sizes [936 703 479 282]
share of zeros 0.358 | mean 83.2 | standard deviation 125.7
MAE 59.21 RMSE 98.61 R2 0.385 | baseline (training mean) MAE 83.5 RMSE 125.74 | baseline (median = 41.94 ) MAE 75.11
MAPE on spends > 0: 0.597 | number of zeros (MAPE impossible): 860 | sMAPE: 1.073
share of the squared error due to the worst 1% of errors: 0.352 | share of the absolute error: 0.096
0.9 quantile: pinball loss of the quantile model 17.189 | of the mean model 29.007 | share of y <= predicted q90: 0.858 | for the mean model: 0.612
```

| Decile | Customers | Churners | Churn rate | Lift | Cumulative share of churners |
|---:|---:|---:|---:|---:|---:|
| 1 | 240 | 168 | 70.0% | 4.99 | 49.9% |
| 2 | 240 | 76 | 31.7% | 2.26 | 72.4% |
| 3 | 240 | 36 | 15.0% | 1.07 | 83.1% |
| 4 | 240 | 27 | 11.2% | 0.80 | 91.1% |
| 5 | 240 | 10 | 4.2% | 0.30 | 94.1% |
| 6 | 240 | 11 | 4.6% | 0.33 | 97.3% |
| 7 | 240 | 6 | 2.5% | 0.18 | 99.1% |
| 8 | 240 | 1 | 0.4% | 0.03 | 99.4% |
| 9 | 240 | 2 | 0.8% | 0.06 | 100.0% |
| 10 | 240 | 0 | 0.0% | 0.00 | 100.0% |

The **lift** of a decile is its churn rate divided by the average rate (14%): the first decile is "worth" 4.99 times a random draw. The last column gives the **gain curve**: **by contacting only 20% of the customers, we reach 72% of the churners**. There is no churner at all in the last decile: the model is good at spotting the customers who will not leave, so we can avoid bothering them.

![Gain curve: share of churners reached as a function of the share of customers contacted, ranked by score. The diagonal is random targeting.](figures/ch05-gain.png)

> 💡 **What is this view good for?** It speaks the language of budgets: "for 20% of the effort, 72% of the result". It needs no threshold, and it compares directly with a random draw, which makes it readable by non-specialists.

### 5.1.9 More than two classes

When the target has more than two categories, we keep the confusion matrix (one row per actual class), and we **average** the metrics by class in one of three ways:

- the **macro** average computes the metric for each class, then takes a plain mean: every class weighs the same;
- the **micro** average adds up all the TP, FP and FN before computing: every *customer* weighs the same (for a problem with a single label per customer, the micro $F_1$ equals the accuracy);
- the **weighted** average is a mean over the classes, with weights proportional to the class sizes.

As an illustration, let us try to recognize which **segment** a customer belongs to (4 simulated latent segments, with shares of 39, 29, 20 and 12%) from their behavior. This is only a demonstration: everywhere else, this segment is never used as an input.

| Actual segment \ predicted | 0 | 1 | 2 | 3 | Recall |
|---|---:|---:|---:|---:|---:|
| 0 (936 customers) | 873 | 44 | 0 | 19 | 0.933 |
| 1 (703) | 30 | 655 | 5 | 13 | 0.932 |
| 2 (479) | 0 | 1 | 478 | 0 | 0.998 |
| 3 (282) | 31 | 7 | 0 | 244 | 0.865 |

The accuracy is 0.9375, the micro $F_1$ is equal to it (0.9375), the weighted $F_1$ is 0.9374 and the **macro** $F_1$ 0.9328. The macro value is the lowest because it gives as much weight to the smallest class (the "big spenders", 12% of the customers, recall 0.865) as to the largest. **If a rare class is precisely the one you care about, look at the macro average, or at the recall by class.**

### 5.1.10 Regression: choosing your loss

For a numerical target, the metrics measure the gap between the predicted value $\hat y_i$ and the actual value $y_i$. Let us take the **spend over the following six months** (in dollars). It is hard to predict: 36% of the customers in the test set spend nothing, and the rest have a very spread-out distribution (over the whole test set, the mean is \$83.2 and the standard deviation \$125.7).

| Measure | Formula | Remark |
|---|---|---|
| **MAE** (mean absolute error) | $\frac1n\sum\lvert y_i-\hat y_i\rvert$ | in dollars; robust to extreme values; targets the **median** |
| **RMSE** (root mean squared error) | $\sqrt{\frac1n\sum(y_i-\hat y_i)^2}$ | in dollars; punishes large errors; targets the **mean** |
| **$R^2$** | $1-\frac{\sum(y_i-\hat y_i)^2}{\sum(y_i-\bar y)^2}$ | share of variance explained relative to the mean |
| **MAPE** | $\frac1n\sum\frac{\lvert y_i-\hat y_i\rvert}{\lvert y_i\rvert}$ | relative error; **undefined if $y_i=0$**, asymmetric |
| **Pinball loss** | $\max\bigl(\tau(y-q),\,(\tau-1)(y-q)\bigr)$ | judges a **quantile** $q$ of level $\tau$ |

A gradient boosting model trained to minimize the squared error gets **MAE = \$59.2, RMSE = \$98.6 and $R^2=0.385$** on the test set. To know whether this is good, we need baselines: predicting the training mean for everyone gives MAE = \$83.5 and RMSE = \$125.7; predicting the median (\$41.9) gives MAE = \$75.1. The model therefore reduces the absolute error by 29% compared with the mean. We can check that the $R^2$ is consistent: $1-(98.6/125.7)^2\approx0.385$.

> 💡 **MAE and RMSE do not measure the same thing.** The RMSE is always greater than or equal to the MAE, and the gap between the two tells you whether the errors are even or concentrated. Here, the largest 1% of errors account for **35%** of the squared error but only **10%** of the absolute error. If a few badly predicted big customers are what is at stake, the RMSE is the right judge; if you want to judge the "typical" customer, it is the MAE.

**The MAPE trap.** It is computed by dividing by the actual value: impossible for the 860 customers of the test set whose spend is zero. Restricting ourselves to positive spends, we find 60%, a number that depends a lot on how small amounts are handled. As for the sMAPE (which divides by the mean of $\lvert y\rvert$ and $\lvert\hat y\rvert$), it is 1.07 here, because every positive prediction for a zero spend gives an error of 200%. **On a target that contains zeros, avoid relative errors.**

**Predicting a quantile.** Sometimes we do not want a central value but a "high" one: *which spend will be exceeded in only 10% of cases?* (to size a stock, for example). We then train the model with the **pinball loss** of level $\tau=0.9$, which penalizes underestimating more than overestimating. The quantile model gets a pinball loss of 17.2, against 29.0 for the mean model used as a quantile predictor. But we must check its **coverage**: only 85.8% of the customers spend less than the announced quantile, not 90%. (The mean model covers 61.2% of them.) An estimated quantile comes with no guarantee: in 5.5, we will repair it.

> ✅ **Key takeaways**
> - Always compare accuracy with that of the "majority class" model; with rare classes, prefer recall, precision, $F_\beta$ and MCC.
> - The **AUC** is the probability that a positive scores higher than a negative (the Mann-Whitney statistic): it measures the ranking, not the accuracy of the probabilities, and it does not see the prevalence.
> - With rare positives, the **precision-recall curve** and the AP tell you what the AUC hides.
> - The **log loss** and the **Brier score** judge the probabilities; they are proper scoring rules.
> - The threshold follows from the **costs**: $t^\star=c/(sV)$ for a campaign, provided the probabilities are calibrated.
> - The **lift** and the gain curve speak the language of budgets.
> - In regression, **MAE** (median) and **RMSE** (mean) answer different questions; avoid the MAPE when there are zeros; the **pinball** loss judges a quantile.

> 📒 **Practice.** Workbook, chapter 5: applications 5.1 to 5.4, exercises 5.1 to 5.6.
