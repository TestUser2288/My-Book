# Chapter 5: Evaluation, Calibration, and Interpretability

> "A model that predicts well is worth nothing until we can say *how well*, *for which decision*, and *why*."

The last four chapters taught you to **build** models: split the data, validate, compare families of algorithms, prepare the features. The essential part remains: knowing what these models are worth once you have them. Three questions, which come back in every project, give this chapter its structure.

1. **Is it good?** But good *for what*? An accuracy of 90% can hide a useless model; an AUC of 0.90 can hide a badly tuned one. Choosing the right measure, and the right decision threshold, is a business decision before it is a statistical one.
2. **Can we trust its probabilities?** When the model announces "30% risk of churn", does the customer really leave about three times out of ten? This is **calibration**, a condition for any decision based on an expected cost.
3. **Why does it say that?** A model that predicts without anyone being able to explain it is hard to fix, hard to defend, and hard to catch when it cheats. This is **interpretability**.

## The path of this chapter

- **5.1 Metrics**: from the confusion matrix to the ROC curve, the precision-recall curve, costs and lift; regression metrics.
- **5.2 Calibration**: the reliability diagram, why some models lie about their probabilities, Platt scaling, isotonic regression, and the effect of class weights.
- **5.3 Interpretability**: permutation importance, partial effects, LIME, and Shapley values with SHAP.
- ➕ **5.4 Fairness, bias and ethics**: measuring the gaps between groups on a **real** credit dataset, and what you cannot have at the same time.
- ➕ **5.5 Conformal prediction**: turning any model into one that announces *sets* or *intervals* with a coverage guarantee.

> 🧭 **How to read this chapter.** Sections 5.1 to 5.3 form the core. Sections 5.4 and 5.5 are optional. The book proves and explains; the code that produces each quoted number runs behind the scenes (see the introduction of the volume), and the exercises and applications are in the workbook.

## The common thread: one problem, three models

The whole chapter relies on the same problem, that of the volume: **predict, for each of the shop's 12,000 customers, whether they will have stopped ordering within the next 90 days** (the variable `churn_90d`, equal to 1 for 14% of the customers). The data are **simulated** (`customers_ml.csv`), so we know what was programmed into them.

Following the rule of chapter 1 (section 1.1), the customers are split once and for all into three sets, **stratified** on the target (each one keeps 14% of churners):

| Set | Customers | Role |
|---|---|---|
| Training | 7,200 | fit the models |
| Calibration (or validation) | 2,400 | set the thresholds, calibrate the probabilities, calibrate the conformal prediction |
| Test | 2,400 | **evaluate once**, at the end, and never use it to decide |

Three models are fitted on the training set, with their default settings (fine-tuning is the subject of section 1.5): a **logistic regression** on standardized features, a **random forest** (150 trees) and a **gradient boosting** model. Here are their scores on the test set, measured with the tools of the next section:

| Model | AUC | Average precision (AP) | Log loss | Brier |
|---|---:|---:|---:|---:|
| Logistic regression | 0.859 | 0.560 | 0.289 | 0.0872 |
| Random forest | 0.888 | 0.624 | 0.269 | 0.0808 |
| Gradient boosting | 0.897 | 0.650 | 0.255 | 0.0758 |

In this table, boosting wins in every column. In practice, we would like to know **by how much** it wins, whether the difference is due to chance, what it changes for the decision, and whether its probabilities are credible: that is precisely what this chapter teaches.

Two more settings will come into play: the **real dataset** `credit_default.csv` (30,000 customers of a bank, 22% of defaults; source: Yeh and Lien, 2009, CC0 license) for fairness in 5.4, and the same shop customers for conformal prediction in 5.5.

> 📒 **Practice.** Workbook, chapter 5: applications and exercises go with the whole chapter; each section below points to its own.


## 5.1 Metrics

A metric answers a precise question. Choosing the one that answers the **right** question, before comparing models, saves weeks of work in the wrong direction. This section follows a thread: we start from a model that outputs a **score** for each customer, we turn it into a **decision** (contact them or not) by choosing a threshold, then we measure the **value** of that decision.

### 5.1.1 What we measure: a score, a decision, a value

Three things are often confused, and each has its own measures.

- The **score** (or probability) that the model gives to each customer. We judge it with measures that do not depend on any threshold: the **AUC**, the **average precision**, the **log loss**, the **Brier score**.
- The **decision** obtained by comparing the score with a **threshold**: "contact if the risk exceeds $t$". We judge it with measures that depend on the threshold: accuracy, precision, recall, $F_1$…
- The **value** of that decision, in dollars: what the campaign brings in, once its costs are deducted. It is the only measure that matters to the owner, and the one that lets us choose the threshold.

> 💡 **Intuition.** A thermometer (the score) is not a diagnosis (the decision), and a diagnosis is not a successful treatment (the value). A good thermometer is necessary; it is never enough.

From here on, **the positive case is churn** (`churn_90d` = 1). We call a customer who leaves a *positive*, and a customer whom the model flags as risky an *alert*.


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


## 5.2 Calibration

A probability is useful only if we can take it at its word. When the owner reads "30%" on a customer's record, she derives an expected cost, a threshold, a priority from it. If this "30%" is really "55%", everything that follows is wrong, even if the ranking of the customers is perfect. This section teaches you to **check** that the probabilities are right, to understand why they are not always so, and to **repair** them.

### 5.2.1 What is a "right" probability?

A model is **calibrated** if, among all the customers to whom it gives a probability $p$, a proportion $p$ actually experience the event:
$$P(Y=1\mid \hat p=p)=p\quad\text{for all } p.$$
This property is distinct from **discrimination** (the ability to rank well, measured by the AUC). A score can rank perfectly and be very badly calibrated: if you divide all the probabilities of a perfectly calibrated model by two, the order stays the same (the AUC does not move), but none of the probabilities is right any more.

**An example by hand.** Twenty customers: ten receive the probability $0.10$ and two of them leave (observed rate $0.20$); the other ten receive $0.60$ and five leave (observed rate $0.50$). The model is too optimistic in the first group (it announces 10%, the reality is 20%) and too pessimistic in the second (60% announced, 50% observed).

We sum this up with the **reliability diagram**: we group the customers into bins of similar probabilities (here, bins of equal size) and plot, for each bin, the **observed rate** against the **mean predicted probability**. A calibrated model follows the diagonal. The **expected calibration error** (ECE) is the mean gap to the diagonal, weighted by the size $n_b$ of each bin $b$:
$$\mathrm{ECE}=\sum_{b}\frac{n_b}{n}\,\bigl|\,\bar p_b-\bar y_b\,\bigr|.$$
In our example, $\mathrm{ECE}=\tfrac12\times0.10+\tfrac12\times0.10=0.10$.

> ⚠️ **The ECE is noisy.** With 10 bins of 240 customers, the observed rate of a bin where the risk is 14% naturally fluctuates by $\sqrt{0.14\times0.86/240}\approx0.022$. An ECE of 0.01 or 0.02 is therefore **indistinguishable from perfect calibration** on this dataset. The ECE also depends on how the bins are cut. Read it with the diagram, never alone.


### 5.2.2 Who is well calibrated, and who is not?

Let us compare five models on the test set: the three of the chapter, plus two models "damaged" on purpose: an **overfitted boosting** model (300 iterations, learning rate 0.3, trees with 63 leaves) and a **logistic regression with class weights** (`class_weight="balanced"`, which gives as much weight to the 14% of churners as to the 86% of customers who stay).

| Model | AUC | Brier | Log loss | ECE | Mean probability |
|---|---:|---:|---:|---:|---:|
| Logistic regression | 0.859 | 0.0872 | 0.2886 | 0.012 | 0.136 |
| Random forest | 0.888 | 0.0808 | 0.2687 | 0.031 | 0.139 |
| Boosting (default settings) | 0.897 | 0.0758 | 0.2548 | 0.014 | 0.128 |
| Overfitted boosting | 0.876 | 0.1010 | 0.7143 | 0.098 | 0.094 |
| Weighted logistic | 0.857 | 0.1542 | 0.4588 | 0.209 | 0.349 |

(The observed prevalence on the test set is 0.140.)


![Reliability diagrams of the five models on the test set (bins of equal size), and distribution of the probabilities of two of them. A calibrated model follows the diagonal.](figures/ch05-reliability.png)

Each model tells a different story.

**Logistic regression is calibrated by construction.** It maximizes the likelihood, and so sets to zero the derivative of the log-likelihood with respect to the intercept: $\sum_i(y_i-\hat p_i)=0$. The sum of the predicted probabilities on the training set equals the number of churners: on average, the model is right (mean probability 0.136 for a prevalence of 0.140). When the model is correctly specified, it is also right at every level. And even when it is not, the calibration usually remains very decent.

**The forest is too cautious at the extremes.** It averages the proportions observed in the leaves of its trees, with at least 5 customers per leaf: its probabilities are pulled towards the middle. In the bin of the riskiest customers, it announces **54%** for an observed rate of **68%**; in the least risky bin, it announces 0.3% for 0.4%. It is an *underconfident* model (ECE 0.031, the worst of the three "healthy" models).

**Default boosting is well calibrated** (ECE 0.014, log loss 0.255): it optimizes the log loss, with a small learning rate, and stops before overfitting. But the **overfitted boosting** model is the opposite of the forest: it is *overconfident*. Its probabilities stick to 0 or to 1 (eight bins out of ten have a mean predicted probability below 0.001), and the riskiest bin receives **89%** for an observed rate of **63%**. Its log loss is 0.714, nearly three times that of the properly tuned model. Remember that boosting is well calibrated only if you do not let it train too long.

**The weighted logistic model ranks as well as the ordinary one (AUC 0.857 against 0.859), but its probabilities are wrong:** it announces 35% of churners on average when there are 14%. Class weights shift the apparent prevalence. We come back to this in 5.2.6.

> 💡 **What this table shows.** AUC and calibration are two separate things. The weighted logistic model has almost the same AUC as the ordinary one, and a Brier score almost twice as bad (0.154 against 0.087). Do not choose a model on its AUC alone if you intend to use its probabilities.

> 🧭 **What about the other models?** SVMs produce scores that are distances to a boundary, not probabilities (section 2.5); k-nearest neighbors announce proportions of neighbors, pulled towards the extremes when $k$ is small; naive Bayes is often overconfident, because assuming that the features are independent counts the same information several times. In every case, **check**.

### 5.2.3 Repairing: Platt scaling

If the calibration defect is a regular distortion of the probabilities, we can correct it afterwards by **recalibration**: we learn a function $g$ such that $g(\hat s)$ is calibrated, where $\hat s$ is the score of the model. The first method is **Platt scaling**: we assume that the log-odds of the true probability are an affine function of the log-odds of the score,
$$P(Y=1\mid \hat s)=\sigma\bigl(a\cdot\operatorname{logit}(\hat s)+b\bigr),\qquad \sigma(z)=\frac1{1+e^{-z}}.$$
Two parameters $(a,b)$, estimated by maximum likelihood: it is a **logistic regression with one feature** (the logit of the score), fitted on the **calibration** set, which was not used to train the model.

The parameters can be interpreted. A **slope $a>1$** stretches the probabilities towards the extremes (it corrects an underconfident model); a slope **$a<1$** squeezes them towards the center (it corrects an overconfident model); the **intercept $b$** shifts the overall level. On our three damaged models:

| Model | Slope $a$ | Intercept $b$ | Reading |
|---|---:|---:|---|
| Forest | 1.42 | 0.55 | stretches: the model was underconfident |
| Overfitted boosting | 0.28 | −0.19 | squeezes strongly: it was overconfident |
| Weighted logistic | 1.06 | −1.79 | almost no change of shape, but a large shift in level |

### 5.2.4 Repairing: isotonic regression

Platt scaling assumes a precise shape (a sigmoid). **Isotonic regression** assumes none, except that the true probability is an **increasing** function of the score. By least squares, it fits the increasing step function closest to the outcomes observed on the calibration set (with the classical "pool adjacent violators" algorithm: neighboring steps that violate the order are merged). It is therefore more flexible, but it needs **more data** (count on at least a few thousand examples), and it produces plateaus: several customers receive exactly the same probability.

Here is the effect of both methods on the three damaged models, fitted on the 2,400 customers of the calibration set and evaluated on the test set:


| Model | Method | Brier | Log loss | ECE |
|---|---|---:|---:|---:|
| Forest | raw | 0.0808 | 0.2687 | 0.031 |
| | Platt | 0.0785 | 0.2629 | 0.009 |
| | isotonic | 0.0780 | 0.2741 | 0.014 |
| Overfitted boosting | raw | 0.1010 | 0.7143 | 0.098 |
| | Platt | 0.0842 | 0.2911 | 0.042 |
| | isotonic | 0.0821 | 0.2734 | 0.012 |
| Weighted logistic | raw | 0.1542 | 0.4588 | 0.209 |
| | Platt | 0.0881 | 0.2906 | 0.014 |
| | isotonic | 0.0887 | 0.3129 | 0.019 |

![Reliability diagrams before (red) and after recalibration by Platt scaling (blue) or isotonic regression (green), on the test set.](figures/ch05-recalibration.png)

Recalibration is spectacular for the two most damaged models: the Brier score of the weighted logistic model goes from 0.154 to 0.088, almost that of the ordinary logistic model (0.087), and that of the overfitted boosting model from 0.101 to 0.082. For the forest, which was already almost calibrated, the gain is modest but real.

Two nuances. **Platt scaling is more stable with little data** (only two parameters) but can only correct S-shaped distortions; here, on the overfitted boosting model, it leaves an ECE of 0.042 that the isotonic method brings down to 0.012. **Isotonic regression, being more flexible, can lose on the log loss**: on the forest, it goes from 0.2687 to 0.2741, because its plateaus produce probabilities close to 0 for customers whose risk is not zero. The Brier score, more tolerant, improves in both cases.

### 5.2.5 Calibrating without cheating

Recalibration is **one more model**, and it can overfit too. Three rules.

1. **Calibrate on data that neither the model nor you have used for training.** Calibrating on the training set means correcting a model for data it already knows by heart, and so correcting nothing.
2. **Do not touch the test set before the end.** It is there to *measure* calibration, not to obtain it.
3. **If data are scarce**, use **cross-validation**: for each fold, fit the model on the others and calibrate on that fold. `CalibratedClassifierCV` does this automatically.

```python
from sklearn.calibration import CalibratedClassifierCV

forest = RandomForestClassifier(150, min_samples_leaf=5, random_state=0)
calibrated_forest = CalibratedClassifierCV(forest, method="isotonic", cv=3).fit(Xtr, ytr)   # 3 folds: each one calibrates the model fitted on the other two
p_cal = calibrated_forest.predict_proba(Xte)[:, 1]
print("Brier:", round(M.brier_score_loss(yte, p_cal), 4), "| ECE:", round(ece(yte.to_numpy(), p_cal), 4), "| AUC:", round(M.roc_auc_score(yte, p_cal), 4))
```
<!--output-->
```text
Brier: 0.0782 | ECE: 0.0089 | AUC: 0.8888
```

On the forest, cross-validated calibration gives a Brier score of 0.0782 and an ECE of 0.009, against 0.0808 and 0.031 before. The AUC is almost unchanged (0.8888 against 0.8881): each recalibration is an increasing function of the scores, so it preserves the order, except for the ties that a step function can create (and here we also average three models, each fitted on two folds, instead of using a single one).

> ⚠️ **Recalibrate after any change.** A calibration depends on the population: if tomorrow's customers differ from yesterday's (new campaign, new channel), the probabilities drift. A production dashboard must include a reliability diagram computed on recent data.

### 5.2.6 Class weights and resampling: a prevalence shift

Chapter 4 (section 4.3) presents remedies for class imbalance: **weighting** the rare examples, or **resampling** (oversampling the rare ones, undersampling the frequent ones). They often improve recall, but they shift the prevalence that the model "sees", and therefore its probabilities. Fortunately, the shift can be **corrected exactly**.

> 📐 **Correcting a prevalence shift.** By Bayes' theorem (volume I, section 2.1.6), the *posterior* odds are the *prior* odds multiplied by a likelihood ratio that depends only on the features: $\dfrac{P(Y=1\mid x)}{P(Y=0\mid x)}=\dfrac{\pi}{1-\pi}\times\mathrm{LR}(x)$, where $\pi$ is the prevalence. A model trained as if the prevalence were $\pi'$ (with `class_weight="balanced"`, we have $\pi'=\tfrac12$) learns $\dfrac{\pi'}{1-\pi'}\times\mathrm{LR}(x)$: the same $\mathrm{LR}(x)$, but another prior. We therefore recover the true odds by multiplying them by $\dfrac{\pi/(1-\pi)}{\pi'/(1-\pi')}$.

With $\pi=0.1404$ (training prevalence) and $\pi'=\tfrac12$, the factor is $0.1404/0.8596\approx0.163$. Applied to the weighted logistic model, the correction brings the mean probability from **0.349 to 0.135** (the test prevalence is 0.140), the Brier score from **0.1542 to 0.0881** and the ECE from **0.209 to 0.015**, **without any calibration set** and without changing the AUC. This explains the intercept found by Platt scaling in 5.2.3: $b=-1.79$, very close to $\ln(0.163)=-1.81$. **Platt scaling finds the prevalence shift all by itself.**

> 💡 **When should you correct?** If you use only the **ranking** (targeting the riskiest 20%, or computing an AUC), the shift does not matter: the order is preserved. If you use the **probability** (computing a threshold from the costs as in 5.1.7, estimating an expected number of churners), you must correct or recalibrate. The same reasoning holds after oversampling or undersampling (section 4.3 and ➕ 4.5): the apparent prevalence is that of the rebalanced sample.

> ✅ **Key takeaways**
> - A model is **calibrated** if $P(Y=1\mid\hat p=p)=p$. Calibration is distinct from discrimination (AUC).
> - The **reliability diagram** reveals it; the **ECE** sums it up but is noisy (≈ ±0.02 with 240 customers per bin).
> - Logistic regression is calibrated by construction; forests are underconfident; boosting trained too long is overconfident; class weights shift the prevalence.
> - **Platt scaling** (two parameters, a sigmoid) and **isotonic regression** (an increasing step function, more data) recalibrate on a **separate** set.
> - A prevalence shift can be corrected exactly: odds × $\frac{\pi/(1-\pi)}{\pi'/(1-\pi')}$.
> - A recalibration must be **monitored**: it depends on the population.

> 📒 **Practice.** Workbook, chapter 5: application 5.5, exercises 5.7 and 5.8.


## 5.3 Interpretability

A boosting model with 150 trees has no "formula" that anyone can read. Yet we must be able to answer simple questions: *which features matter? Why is this customer flagged? Has the model learned something reasonable, or a mistake?* This section presents the standard tools, from the simplest to the best founded, and above all their **limits**.

### 5.3.1 Explaining what, and to whom?

An "explanation" can answer several questions, which must be told apart.

- **Global or local.** A *global* explanation describes the general behavior of the model ("recency is the most decisive feature"). A *local* explanation describes **one** prediction ("this customer is flagged at 92% mainly because their last order was more than a year ago").
- **Intrinsic or post hoc.** Some models are *interpretable by construction*: a logistic regression (each coefficient is an effect on the odds, volume II, section 2.2), a shallow tree (section 2.2). For the others, we apply methods after the fact that query the model like a black box.
- **For whom?** The owner wants a sentence; the data scientist wants a diagnosis; the auditor wants traceability. The useful explanation depends on the use.

Throughout this section, the model being explained is a **LightGBM gradient boosting** model with 150 trees (AUC of 0.902 and Brier score of 0.0744 on the test set), trained on the 7,200 training customers.

> ⚠️ **An explanation explains the model, not the world.** If the model says "customers under 28 leave more often", the explanation will show it faithfully. It does not say that *age causes churn*: it says that *the model uses age*. Confusing the two is the most common mistake (see 5.3.7).


### 5.3.2 Permutation importance

The idea is disarmingly simple: **if a feature is useful, destroying its information must damage the model**. We measure the performance on the test set (here the AUC), then we **shuffle at random** the values of a single feature (which breaks its link with the target and with the other features) and measure again. The **drop in performance** is the importance of that feature. We repeat the shuffle several times (here 5) to get a standard deviation.

| Feature | AUC drop | Standard deviation |
|---|---:|---:|
| `age` | 0.0655 | 0.0049 |
| `recency_days` | 0.0612 | 0.0073 |
| `average_satisfaction` | 0.0409 | 0.0029 |
| `spend_12m` | 0.0403 | 0.0047 |
| `promo_share` | 0.0200 | 0.0022 |
| `loyalty_program` | 0.0088 | 0.0034 |
| `orders_12m` | 0.0072 | 0.0013 |

Seven features dominate; the other 40 (including the 20 cities) weigh less than 0.003 each. This is consistent with what was programmed: age (through a U-shaped effect), recency, satisfaction, spend and the share of purchases made on promotion play a central role in churn.

The method has two advantages: it works with **any model**, and it measures the effect on **performance** (which is what matters), not on the internal structure. It also has two serious limits.

> ⚠️ **Correlated features share the importance.** If two features carry the same information, shuffling one leaves the other to compensate: neither looks important, although their information is. An experiment: we add to the dataset a *noisy* copy of `recency_days` (correlation of about 0.99, noise with a standard deviation of 15 days). Recency alone was worth 0.0612 of AUC; with the copy, the importance is split between the two features (0.0189 for the original and 0.0126 for the copy, 0.0315 in total, half of the initial importance), while the AUC of the model is practically unchanged. Neither seems crucial, and yet their information is. **Never conclude "this feature is useless" from a low importance when there are similar features around.**

> ⚠️ **Importance is not an effect.** Importance says "the model loses 0.06 of AUC without recency", not "recency increases (or decreases) the risk". For the *direction* of the effect, we need the following tools.

### 5.3.3 Average and individual effects: PDP and ICE

The **partial dependence plot** (PDP) answers the question "*what does the model do when I vary this feature?*". We set the feature $x_j$ to a value $v$ for **all** customers, ask the model to predict, and take the mean of the probabilities; we repeat this over a grid of values $v$:
$$\mathrm{PDP}_j(v)=\frac1n\sum_{i=1}^n\hat f\bigl(x_{ij}\!:=v,\ x_{i,-j}\bigr).$$
If we do not average, we get one curve per customer: these are the **ICE** curves (*individual conditional expectation*). The PDP is their mean.


![Left: ICE curves (40 customers, in blue) and their mean, the PDP (in orange), for recency. Right: the same PDP computed separately for the less satisfied customers and for the others.](figures/ch05-pdp-ice.png)

The PDP of recency is almost flat up to 100 days (mean probability of 0.079 at 10 days and 0.087 at 100 days), then rises sharply: 0.137 at 150 days, 0.189 at 200 days, 0.203 at 300 days. A quick reading would conclude that "the risk increases with recency, especially between 100 and 200 days".

The ICE curves say that **there is something more**. They are not parallel: the PDP averages very different behaviors. Let us split the customers into two groups by satisfaction. For customers with a satisfaction below 3.2 (17% of the sample), the mean probability goes from **0.135 at 100 days to 0.549 at 200 days**; for the others, from **0.078 to 0.116**. This is exactly what was programmed: recency becomes really dangerous only when combined with low satisfaction. An effect that depends on another feature is an **interaction**; the PDP alone would have hidden it, the ICE curves revealed it.

> ⚠️ **The limit of the PDP.** Setting recency to 365 days *for all* customers creates unrealistic customers (a customer who placed ten orders last month and whose last order was a year ago). The PDP assumes that the features are independent; when they are not, it evaluates the model where it has no data.

### 5.3.4 LIME: a simple model around one customer

**LIME** (*Local Interpretable Model-agnostic Explanations*) explains an individual prediction by **replacing the model locally with a simple one**. For a customer $x_0$:

1. we make up thousands of fictitious customers *around* $x_0$ (by perturbing its features);
2. we ask the complex model to predict on these fictitious customers;
3. we fit a **weighted linear regression** (customers close to $x_0$ count more) to approximate these predictions;
4. the coefficients of this regression are the explanation.

In other words, LIME minimizes $\sum_k w_k\,\bigl(\hat f(z_k)-g(z_k)\bigr)^2$ over points $z_k$ near $x_0$, with $g$ linear (and sparse).


Let us take a customer of the test set whose probability of churn is 0.548 (in the end, they stayed). With seed 0, LIME answers that this risk is explained by: a recency above 148 days (+0.147), an age of 28 or less (+0.133), a promotion share above 0.34 (+0.051), an annual spend of \$40 or less (+0.048), no loyalty program (+0.035). It is a readable explanation, in sentences.

But let us run LIME again with other seeds, on **the same customer and the same model**. The weights change (with seed 1, age goes from +0.133 to +0.115), and the features kept in the top five are not always the same: the mean overlap (Jaccard index) between the sets of five features of two seeds is 0.80, and it goes down to 0.67 for some pairs. **An explanation that varies with the random seed is not a stable explanation.** LIME is useful to *get an idea* of a case, not to *justify* it to a third party without further checks.

### 5.3.5 Shapley values

We would like a method that splits the prediction among the features in a **fair and unambiguous** way. Cooperative game theory has one, invented by Lloyd Shapley in 1953.

**The sharing problem.** Three players cooperate and win a sum together. How do we share the winnings fairly, knowing that each player contributes differently, and that some are useful only in the presence of others? Here, the "players" are *features* (recency R, satisfaction S and the number of support tickets T), and the "winnings" are the *probability of churn* predicted for a customer. We write $v(S)$ for the value obtained by the coalition $S$ of known features. Imagine, for a given customer, the following values:

| Coalition | $\varnothing$ | R | S | T | R, S | R, T | S, T | R, S, T |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| $v$ | 0.14 | 0.30 | 0.20 | 0.15 | 0.62 | 0.34 | 0.22 | 0.66 |

($v(\varnothing)=0.14$ is the prevalence: the risk without any information; $v(R,S,T)=0.66$ is the prediction of the model when everything is known.) Recency and satisfaction have a strong joint effect: $v(R,S)=0.62$, much more than $0.30+0.20-0.14=0.36$. How do we attribute the $0.66-0.14=0.52$ of risk?

**Shapley's idea.** Let the features arrive **in some order**, and count what each one adds when it arrives. So that the order favors nobody, take the mean over **all possible orders** (here $3!=6$). Here are the marginal contributions of each feature:

| Order of arrival | Contribution of R | Contribution of S | Contribution of T |
|---|---:|---:|---:|
| R, S, T | $0.30-0.14=0.16$ | $0.62-0.30=0.32$ | $0.66-0.62=0.04$ |
| R, T, S | $0.16$ | $0.66-0.34=0.32$ | $0.34-0.30=0.04$ |
| S, R, T | $0.62-0.20=0.42$ | $0.20-0.14=0.06$ | $0.04$ |
| S, T, R | $0.66-0.22=0.44$ | $0.06$ | $0.22-0.20=0.02$ |
| T, R, S | $0.34-0.15=0.19$ | $0.66-0.34=0.32$ | $0.15-0.14=0.01$ |
| T, S, R | $0.66-0.22=0.44$ | $0.22-0.15=0.07$ | $0.01$ |
| **Mean** | $\mathbf{1.81/6\approx0.302}$ | $\mathbf{1.15/6\approx0.192}$ | $\mathbf{0.16/6\approx0.027}$ |

Recency is responsible for 0.302 of the risk, satisfaction for 0.192 and the tickets for 0.027. Their sum is $(1.81+1.15+0.16)/6=0.52=v(R,S,T)-v(\varnothing)$: **the total is shared out exactly, with nothing left over.**

> 📐 **General definition.** For a game with $p$ players, the Shapley value of player $j$ is
> $$\varphi_j=\sum_{S\subseteq N\setminus\{j\}}\frac{|S|!\,(p-|S|-1)!}{p!}\Bigl[v(S\cup\{j\})-v(S)\Bigr],$$
> the mean of its marginal contribution over all orders of arrival. It is **the only** attribution that satisfies four reasonable properties: (1) **efficiency**: $\sum_j\varphi_j=v(N)-v(\varnothing)$; (2) **symmetry**: two players who bring the same thing to every coalition receive the same value; (3) **null player**: a player who never brings anything receives zero; (4) **additivity**: if two games are added, the values add up.

The exact calculation requires evaluating $2^p$ coalitions: impracticable for 47 features (more than $10^{14}$ coalitions). This is where SHAP comes in.

### 5.3.6 SHAP: Shapley applied to a model

**SHAP** (*SHapley Additive exPlanations*) applies this idea to a model: the "players" are the features, and $v(S)$ is the **mean prediction of the model when only the features in $S$ are known** (the others being averaged over their distribution). For **each customer and each feature**, we get a value $\varphi_{ij}$, with the efficiency property:
$$\hat f(x_i)=\varphi_0+\sum_{j=1}^p\varphi_{ij},$$
where $\varphi_0$ is the **base value** (the mean prediction of the model). For a tree-based classifier, the prediction is expressed in *log-odds*; a positive value increases the risk, a negative value decreases it.

The ingenious **TreeSHAP** algorithm computes these values **exactly** for trees, in polynomial time, instead of going through the $2^p$ coalitions. In practice, two lines are enough:

```python
import shap

explainer = shap.TreeExplainer(mg)                 # mg: the LightGBM model trained above
values = explainer.shap_values(Xte.iloc[:500])     # one Shapley value per customer and per feature
print(np.shape(values), "| base value (log-odds):", round(float(np.ravel(explainer.expected_value)[-1]), 3))
```
<!--output-->
```text
(500, 47) | base value (log-odds): -2.993
```


We get a matrix of 500 customers by 47 features, and the base value is $-2.993$ in log-odds, that is, a probability of $0.048$. (This is much lower than the 14% prevalence: the base value is the *mean of the log-odds*, not the log-odds of the mean. A few very risky customers pull the mean of the probabilities up without moving that of the log-odds much.) Let us check efficiency: for each customer, the base value plus the sum of the 47 SHAP values must give back exactly the raw output of the model. The largest gap over the 500 customers is $10^{-14}$: computer rounding. Nothing here is "approximate": the explanation is an **exact decomposition** of the prediction.

**Global reading.** The mean of the absolute SHAP values of each feature gives a global importance, this time in the unit of the model (log-odds). At the top: age (0.683), annual spend (0.648), recency (0.558), promotion share (0.278), satisfaction (0.267), number of orders (0.218) and the loyalty program (0.204). The ranking is close to that of permutation, but not identical:

| Feature | SHAP rank | Permutation rank |
|---|---:|---:|
| `age` | 1 | 1 |
| `spend_12m` | 2 | 4 |
| `recency_days` | 3 | 2 |
| `promo_share` | 4 | 5 |
| `average_satisfaction` | 5 | 3 |
| `orders_12m` | 6 | 7 |
| `loyalty_program` | 7 | 6 |
| `email_open_rate` | 8 | 47 |
| `average_order` | 10 | 45 |

The clearest gap concerns `email_open_rate` (8th for SHAP, 47th for permutation): this feature has a **real but weak** effect on each customer, which SHAP shows, but shuffling it does not measurably damage the AUC. These are two different questions: SHAP answers "*how much does this feature move the predictions?*", permutation answers "*how much does the model lose by ignoring it?*".

![SHAP summary: one point per customer (500 customers) and per feature; horizontal position = effect on the log-odds; color = value of the feature (red: high).](figures/ch05-shap-summary.png)

![Dependence of the SHAP value of recency on recency itself, colored by satisfaction.](figures/ch05-shap-dependence.png)

**How to read the summary.** Each row is a feature, each point a customer; the horizontal position is the effect on that customer's log-odds of churn (to the right: the risk increases) and the color is the value of the feature for that customer (red: high). We find again what was programmed. **Recency**: the red points (long absence) are on the right, up to $+1.9$; the blue points (recent purchase) on the left. **Satisfaction**: the dissatisfied customers (blue points) push the risk up by $+0.3$ to $+1.5$, the satisfied customers lower it slightly. **Annual spend**: a high spend protects (down to $-1.1$), a zero or low spend exposes. **Loyalty program**: the members (red) are on the protective side. Finally, **age** shows the **U-shaped** effect: the youngest customers (blue points) have strongly positive contributions, which reach $+2.1$, the central zone is negative, and a few older customers (red points, on the right) are back to positive contributions. An average curve, or a single importance, would not have shown this shape.

**How to read the dependence plot.** For recency, the contribution goes from about $-1$ (very recent purchase) to just under $0$ around 100 days, then climbs steeply after 150 days. Beyond 150 days, the points separate vertically by color: the **dissatisfied** customers (blue) reach $+1.3$ to $+1.9$, the **satisfied** customers (red or purple) stay between $+0.5$ and $+1.3$. This is the interaction spotted in 5.3.3, this time measured on each customer. The vertical stack at 365 days is made of the customers who placed no order during the year.

**Local reading.** Among the 500, let us take the riskiest customer. Their raw output is $2.398$ in log-odds (probability $0.917$), against $-2.993$ for the base value (probability $0.048$). The difference, $5.39$, is shared among the features:

- **recency** (365 days, that is, no order for a year): $+1.78$;
- **satisfaction** (2.4): $+1.21$;
- **age** (24): $+0.77$;
- **annual spend** (\$0): $+0.76$;
- **number of orders** (0): $+0.28$;
- **tenure** (38 months): $+0.22$, and other smaller ones.

Each contribution can be read by a non-specialist: "this customer is flagged because they have bought nothing for a year, they are not very satisfied and they are young".

![Decomposition of the prediction for the riskiest customer of the 500: from the base value through the 7 largest contributions and the sum of the others.](figures/ch05-shap-case.png)

### 5.3.7 The pitfalls of interpretation

**SHAP is not causality.** SHAP values describe how the *model* uses the features. They do not say what would happen if we *intervened* on a feature. The fact that satisfaction has a strong contribution does not say that raising satisfaction will reduce churn; that is a matter of causal inference (volume II, chapter 7, optional).

**Correlated features blur the reading.** As in 5.3.2, when two features carry the same information, SHAP shares it between them in a way that depends on the model. Reading "feature A weighs twice as much as B" makes sense only if A and B are more or less independent.

**An explanation can be wrong without the model being wrong.** Explanations depend on assumptions (the background distribution used to "remove" the features, the number of perturbations for LIME…). Two tools can give two different stories for the same prediction; you need to know it.

**But interpretability also helps to flush out mistakes.** Remember the trap of chapter 1: the column `orders_after_target`, which contains the orders of the *following* three months, that is, the future. Let us train the same kind of model with this column left among the features. The AUC on the test set goes up from 0.902 to **0.933**, which is tempting. But SHAP gives the model away at once: the top feature is `orders_after_target` (mean importance 1.394), far ahead of age (0.531) and annual spend (0.452). A forecasting model whose most important feature is a piece of information from the future is a model that cheats. **Always look at the features your model considers most important: if one of them is suspicious, you probably have a data leak.**

> ✅ **Key takeaways**
> - Distinguish **global** from **local** explanations, and remember what is being explained: the **model**, not the world.
> - **Permutation importance** measures the loss of performance without a feature; it is misled by correlated features.
> - **PDP** and **ICE** show *how* a feature acts; the ICE curves reveal the interactions that the PDP averages out.
> - **LIME** fits a local linear model: readable, but **unstable** (it varies with the seed).
> - **Shapley values** share out the prediction in a unique way (efficiency, symmetry, null player, additivity); **TreeSHAP** computes them exactly for trees. Their sum gives back the prediction.
> - Use interpretability as a **diagnostic tool**: it flushes out data leaks.

> 📒 **Practice.** Workbook, chapter 5: applications 5.6 and 5.7, exercises 5.9 and 5.10.


## 5.4 ➕ Going further: fairness, bias and ethics

> 🧭 **Optional section.** It assumes sections 5.1 (metrics) and 5.2 (calibration).

A model can be excellent "on average" and treat two groups of people very differently. When its decisions affect people (granting a loan, picking customers to follow up with, sorting job applications), this difference is no longer just a technical defect: it is a question of justice, and sometimes of law. This section does not claim to settle it. It teaches you to **measure** it, to understand why **no single measure is enough**, and to discuss the remedies honestly.

### 5.4.1 A real dataset, and a warning

For once, we leave the shop: the subject calls for **real** data, with sensitive attributes. We use the public dataset "Default of Credit Card Clients" (Yeh and Lien, 2009; CC0 license): **30,000 customers of a bank in Taiwan in 2005**, 22.1% of whom defaulted the following month. For each customer: the credit limit, **sex**, education level, marital status, **age**, six months of repayment history (delays, bills, payments) and the target (default). We train a gradient boosting model on 70% of the customers and evaluate it on the other 9,000.

> ⚠️ **What this study is, and is not.** It is a methodological illustration on an old and particular sample. The results describe *this model on these data*. They say nothing about the practices of a real institution, or about what should be done elsewhere. In several countries, using sex or age in a credit decision is restricted or forbidden: the legal framework varies by place and by field, and this is not legal advice.

The model reaches an AUC of **0.777** on the test set. To go from scores to decisions, we set a threshold that **flags 25% of the cases** (the riskiest), that is, a score above 0.271: for example, cases to be examined more closely.


### 5.4.2 Measuring: the fairness criteria

Let us split the test set into groups. Here is what the model gives by **sex** (1 = men, 2 = women in the original data):

| Group | Size | Default rate | Alert rate | Recall | False alarms | Precision | Mean predicted probability | AUC |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Women | 5,353 | 0.206 | 0.234 | 0.571 | 0.147 | 0.502 | 0.213 | 0.780 |
| Men | 3,647 | 0.244 | 0.273 | 0.574 | 0.176 | 0.513 | 0.230 | 0.771 |


```python
alert = s_with >= t_alert                                  # the 25% of cases judged the riskiest
audit = pd.DataFrame({"sex": g_sex, "default": y5, "alert": alert})
print(audit.groupby("sex").mean().round(3))                # default rate and alert rate, by group
```
<!--output-->
```text
        default  alert
sex                   
female    0.206  0.234
male      0.244  0.273
```

And by **age** (three classes):

| Group | Size | Default rate | Alert rate | Recall | False alarms | Precision | AUC |
|---|---:|---:|---:|---:|---:|---:|---:|
| Under 30 | 2,885 | 0.216 | 0.258 | 0.608 | 0.162 | 0.509 | 0.785 |
| 30 to 44 | 4,497 | 0.212 | 0.234 | 0.533 | 0.154 | 0.483 | 0.770 |
| 45 and over | 1,618 | 0.255 | 0.279 | 0.610 | 0.165 | 0.559 | 0.781 |

Several definitions of fairness are in circulation. Each one compares a quantity between the groups:

- **Demographic parity**: the **alert rate** is the same in all groups. It does not look at reality: it only compares the decisions.
- **Equal opportunity**: the **recall** (true positive rate) is the same. Among the customers who will default, each group is detected in the same proportion.
- **Equalized odds**: the recall **and** the false alarm rate are the same. Among those who will not default, each group is wrongly flagged in the same proportion.
- **Predictive parity**: the **precision** is the same. An alert has the same probability of being justified in all groups.
- **Calibration by group**: $P(Y=1\mid \hat p=p,\text{group})=p$ for each group.

Let us measure the largest gaps between groups. By **sex**, the recall is almost identical (0.571 against 0.574: a gap of **0.003**), so equal opportunity is almost achieved; but the alert rate differs by **0.039** (23.4% against 27.3%), and the false alarm rate by **0.030** (14.7% against 17.6%). By **age**, the picture is different: the gap in **recall** is **0.077** (the 30 to 44 group is detected less well: 53.3% against 61% for the others), and the gap in precision is **0.076**.

> 💡 **The same model looks fair or unfair depending on the criterion.** For sex, it almost passes equal opportunity and fails demographic parity; for age, it fails equal opportunity. No single criterion says whether "the model is fair". Choosing the criterion is a choice **of values**, not of statistics.

Part of the gap in alert rate between men and women has a simple explanation: **the default rates differ in the data** (24.4% against 20.6%). A well-calibrated model flags more often the group where default is more frequent; the gap in alert rate (0.039) is of the same order as the gap in default rate (0.038). Calibration by group is in fact good: the ECE is 0.0205 for men and 0.0144 for women; it is slightly worse for the 45 and over (0.039, on only 1,618 customers), while it is 0.016 and 0.020 for the other two age classes.

### 5.4.3 Removing the sensitive variable is not enough

The most common reaction is: "*let us remove sex from the variables, and the model will no longer be able to discriminate*". This is **fairness through unawareness**. Let us try it.

The AUC goes from 0.777 to 0.774: sex adds almost nothing to the predictive power. The gaps between groups shrink a little, without disappearing: the gap in alert rate by sex goes from 0.039 to **0.030**, that in false alarms from 0.030 to 0.019, but the gap in **precision** *increases*, from 0.011 to 0.025. And above all, the information about sex **has not disappeared from the other variables**: a model trained to recover sex from the remaining variables (education level, marital status, credit limit, payment habits…) reaches an AUC of **0.644**, well above 0.5. The variables that remain are **proxies** (substitutes) for sex.

> ⚠️ **Removing a sensitive variable erases neither the bias nor the information.** It only stops you from measuring it: without the "sex" column, you can no longer audit the gaps between groups. As a rule, you should **keep** the attribute for the audit, even if the model does not use it to decide.

### 5.4.4 Why you cannot have everything

Can we require **at the same time** equal opportunity (same recall), predictive parity (same precision) and equal false alarm rates? In general, **no**, as soon as the default rates differ between groups. This is a mathematical result, not a flaw of the model.

> 📐 **The identity that forbids equalizing everything.** For a group with default rate $p$, precision $\mathrm{PPV}$, recall $1-\mathrm{FNR}$ and false alarm rate $\mathrm{FPR}$, since these four quantities are functions of the same four counts (TP, FP, FN, TN), we have:
> $$\mathrm{FPR}=\frac{p}{1-p}\cdot\frac{1-\mathrm{PPV}}{\mathrm{PPV}}\cdot(1-\mathrm{FNR}).$$
> Indeed, $\mathrm{PPV}=\dfrac{TP}{TP+FP}$ gives $FP=TP\cdot\dfrac{1-\mathrm{PPV}}{\mathrm{PPV}}$; with $TP=(1-\mathrm{FNR})\cdot pn$ and $\mathrm{FPR}=FP/((1-p)n)$, we get the formula. **If two groups have the same precision and the same recall but different default rates $p$, they cannot have the same false alarm rate** (unless the model makes no mistakes at all).

Let us check on our data: for women ($p=0.2057$, precision 0.502, false negative rate 0.4287), the formula gives a false alarm rate of 0.1468, exactly the observed value; for men ($p=0.244$, precision 0.5125, false negative rate 0.4258), 0.1763, again exactly the observed value. Now imagine the two groups with the **same precision** (0.507) and the **same recall** (0.573), the means of the observed values: the formula imposes false alarm rates of 0.144 for women and 0.180 for men. This gap of 0.036 is required by the gap between the default rates.

> 💡 **What this means.** There is no imperfect model that is "fair" for every criterion when the base rates differ (this is the result known as the *impossibility theorem* of Alexandra Chouldechova and of Jon Kleinberg and his coauthors, 2016-2017). You must **choose** which type of error should be equalized, and own that choice.

### 5.4.5 Correcting: thresholds by group

One of the simplest corrections is a **post-processing** step: using a **different threshold for each group**. Let us compare three policies for sex, then for age, with costs where missing a default costs 5 units and flagging a case wrongly costs 1 unit:

| Policy | Variable | Thresholds by group | Alerts | Cost per 1,000 cases | Alert gap | Recall gap | Precision gap | False alarm gap |
|---|---|---|---:|---:|---:|---:|---:|---:|
| Single threshold | sex | 0.271 / 0.271 | 25.0% | 596.1 | 0.039 | 0.003 | 0.011 | 0.030 |
| Equal opportunity | sex | 0.267 (W) / 0.272 (M) | 25.1% | 597.0 | 0.036 | 0.001 | 0.016 | 0.025 |
| Demographic parity | sex | 0.256 (W) / 0.291 (M) | 25.0% | 594.9 | 0.000 | 0.040 | 0.052 | 0.009 |
| Single threshold | age | 0.271 for all | 25.0% | 596.1 | 0.044 | 0.077 | 0.076 | 0.011 |
| Equal opportunity | age | 0.235 / 0.294 / 0.307 | 25.5% | 601.1 | 0.036 | 0.002 | 0.143 | 0.054 |
| Demographic parity | age | 0.255 / 0.277 / 0.302 | 25.0% | 598.3 | 0.000 | 0.051 | 0.121 | 0.031 |

(For age, the thresholds are in the order 30 to 44, under 30, 45 and over.)

We can read three things. **Each policy equalizes what it aims at**: demographic parity cancels the gap in alert rate, equal opportunity brings the recall gap from 0.077 down to 0.002 for age. **Each policy damages something else**: when recall is equalized between age classes, the *precision* gap climbs from 0.076 to 0.143 and the false alarm gap from 0.011 to 0.054: this is the identity of 5.4.4 in action. Finally, **the average cost varies little** (between 595 and 601 units per 1,000 cases): here, correcting the gaps costs almost nothing in overall performance. This is not a general rule.

![Left: ROC curves by sex on the real dataset; right: calibration by age class. The gaps are small but not zero.](figures/ch05-fairness.png)

### 5.4.6 Ethics begins where the calculation stops

The figures above do not answer the questions that matter most.

- **Is the target neutral?** Here, the target is "defaulted". But default depends on past credit decisions (who got credit, and how much), which may themselves have been biased. A model trained on history sometimes reproduces what it inherited, with an appearance of objectivity.
- **Who is in the data?** The customers who were refused in the past do not appear in them: we do not know whether they would have repaid. The model is evaluated only on the cases it has seen.
- **Which criterion, and who chooses it?** The criteria of 5.4.2 correspond to different ideas of justice, which become incompatible as soon as the base rates differ. Arbitrating between them is not a decision the data scientist should make alone.
- **What about the people concerned?** Explaining the decision, the right to contest it, human intervention, monitoring over time: these belong to the **governance** of the model, not to its statistics.
- **Feedback loops.** A model that refuses loans changes tomorrow's data. Monitor the gaps between groups **after** deployment, not only before.

> ✅ **Key takeaways**
> - Audit the model **by group**: alert rate, recall, false alarms, precision, calibration. Keep the sensitive attribute for the audit.
> - The criteria (demographic parity, equal opportunity, equalized odds, predictive parity) measure **different** things; the same model can satisfy one and not another.
> - When the base rates differ, you **cannot** equalize everything: $\mathrm{FPR}=\frac{p}{1-p}\cdot\frac{1-\mathrm{PPV}}{\mathrm{PPV}}\cdot(1-\mathrm{FNR})$.
> - **Removing** the sensitive variable is not enough: proxies remain.
> - **Thresholds by group** equalize one quantity at the expense of another. The choice of the criterion is a choice of values, to be discussed with everyone concerned.

> 📒 **Practice.** Workbook, chapter 5: applications 5.8 and 5.9, exercises 5.11 and 5.12.


## 5.5 ➕ Going further: quantifying uncertainty with conformal prediction

> 🧭 **Optional section.** It extends 5.2 (calibration) and 5.1.10 (predicting a quantile).

A classification model announces "62% risk of churn". A regression model announces "\$83 of spend". In both cases, **the model does not say how wrong it may be**. Calibration (5.2) repairs the probabilities, but only approximately, and provided that the recalibration is good. **Conformal prediction** offers something else: turning *any* already fitted model into one that announces not a value but a **set** (in classification) or an **interval** (in regression), with a coverage **guarantee** that holds in finite samples, without any assumption on the distribution of the data.

### 5.5.1 The goal: a coverage guarantee

We choose an error level $\alpha$ (for example $0.10$). For a new customer, we want a set $C(x)$ of plausible answers such that
$$P\bigl(Y\in C(X)\bigr)\ \ge\ 1-\alpha.$$
In classification, $C(x)$ is a subset of the classes ({stay}, {churn}, or both). In regression, it is an interval $[\ell(x),u(x)]$. This probability is taken over the draw of the customer *and* of the calibration set: we speak of **marginal coverage**.

### 5.5.2 The recipe: "split" conformal prediction

The simplest version, called **split conformal**, uses three sets (those of our common thread): training (to fit the model), **calibration** (to measure its errors), and test (to check).

1. Fit the model on the training set.
2. Define a **nonconformity score** $s(x,y)$, which is large when the pair $(x,y)$ is "surprising" for the model. In classification, we take $s(x,y)=1-\hat p_y(x)$: one minus the probability that the model gave to the **true** class.
3. Compute this score for each of the $n$ customers of the calibration set, and take its **quantile** of order $\lceil(n+1)(1-\alpha)\rceil/n$: the $k$-th smallest score, with $k=\lceil(n+1)(1-\alpha)\rceil$. Call it $\hat q$.
4. For a new customer, the predicted set is $C(x)=\{y:\ s(x,y)\le\hat q\}$: all the classes whose score does not exceed $\hat q$.

**An example by hand.** Nine calibration customers ($n=9$), $\alpha=0.20$. Their scores, sorted: 0.05; 0.10; 0.14; 0.22; 0.31; 0.38; 0.47; 0.55; 0.71. We have $k=\lceil10\times0.8\rceil=8$: $\hat q$ is the 8th score, **0.55**. A customer for whom the model announces $\hat p_{\text{churn}}=0.62$ gives the score $0.38$ for the class "churn" and $0.62$ for "stay". The set is $\{y:s\le0.55\}=\{\text{churn}\}$. Another customer with $\hat p_{\text{churn}}=0.48$ gives $0.52$ and $0.48$: both are $\le0.55$, so the set is {stay, churn}: the model **admits that it hesitates**.

Let us apply this to the 2,400 calibration customers and to the gradient boosting model of the chapter, with $\alpha=0.10$:


```python
cal_scores = 1 - pcal[np.arange(len(ycal)), ycal]       # nonconformity: 1 - probability of the TRUE class, on the calibration set
k = int(np.ceil((len(cal_scores) + 1) * (1 - alpha)))   # rank of the quantile: ⌈(n + 1)(1 - α)⌉
q = np.sort(cal_scores)[k - 1]                          # the k-th smallest score
sets = (1 - ptest) <= q                                 # for each test customer: the classes whose score is <= q
covered = sets[np.arange(len(y5c)), y5c]                # is the true class in the set?
print("k =", k, "out of", len(cal_scores), "| q =", round(q, 4), "| coverage:", round(covered.mean(), 4))
```
<!--output-->
```text
k = 2161 out of 2400 | q = 0.5221 | coverage: 0.9025
```

It is the 2,161st smallest of the 2,400 scores ($k=\lceil2401\times0.9\rceil=2{,}161$): $\hat q=0.5221$. A customer receives a class in their set if the probability of that class is at least $1-0.5221=0.4779$. In binary classification, this amounts to saying: **if the probability of churn is between 0.478 and 0.522, answer "both"; otherwise, answer a single class**. On the test set, 99.4% of the customers receive a single answer, and 0.6% receive both; the **overall coverage is 0.9025**, in line with the 90% target.

### 5.5.3 Why it works

The guarantee is surprisingly simple to prove. It assumes **neither** that the model is good, **nor** that the probabilities are calibrated, **nor** any particular distribution: only that the calibration data and the new customer are **exchangeable** (for example, drawn independently from the same population).

> 📐 **Theorem (coverage of split conformal).** Let $(X_i,Y_i)$, $i=1,\dots,n+1$, be exchangeable, and let $s_i=s(X_i,Y_i)$ be the scores computed with a model fixed independently of them. Let $\hat q$ be the $k$-th smallest of the $n$ calibration scores, $k=\lceil(n+1)(1-\alpha)\rceil$ (by convention $\hat q=+\infty$ if $k>n$). Then
> $$1-\alpha\ \le\ P\bigl(s_{n+1}\le\hat q\bigr)\ \le\ 1-\alpha+\frac1{n+1},$$
> where the upper bound requires the scores to be almost surely distinct.
>
> *Proof.* The event $\{s_{n+1}\le\hat q\}$ means that $s_{n+1}$ is at most equal to the $k$-th smallest of the $n$ calibration scores, that is, that the **rank** of $s_{n+1}$ among the $n+1$ scores is at most $k$. By exchangeability, the $n+1$ scores play symmetric roles: if the scores are all distinct, the rank of $s_{n+1}$ is **uniform** on $\{1,\dots,n+1\}$. The probability is therefore $\dfrac{k}{n+1}=\dfrac{\lceil(n+1)(1-\alpha)\rceil}{n+1}\in\Bigl[1-\alpha,\ 1-\alpha+\dfrac1{n+1}\Bigr)$. If there are ties, the rank is no longer uniform but $P(\text{rank}\le k)\ge\dfrac{k}{n+1}$, and the lower bound still holds. $\blacksquare$

Notice what the proof does not use: the model, the calibration, the distribution of the data. The better the model, the **smaller** the sets; but the coverage is guaranteed whatever the model.

**The guarantee, seen by simulation.** The guaranteed coverage is a mean over the draw of the calibration set: for *one* given calibration set, the actual coverage fluctuates. We can even say how: it follows a **Beta**$(k,\,n+1-k)$ distribution. To see it, we shuffle the 4,800 customers of the calibration and test sets 1,000 times, take 300 customers each time to calibrate, and measure the coverage on the other 4,500.


![Coverage on the test set for 1,000 random splits (300 calibration customers each time), and density of the theoretical Beta distribution. The coverage fluctuates, but around 90%.](figures/ch05-conformal-coverage.png)

Here $n=300$ and $k=\lceil301\times0.9\rceil=271$: the theory gives a Beta(271, 30) distribution, with mean $0.9003$ and standard deviation $0.0172$. The simulation gives a mean of **0.9003** and a standard deviation of **0.0177**, with coverages ranging from 0.841 to 0.945. The mean coincides with the theory (0.9003, inside the guaranteed interval $[0.9,\ 0.9033]$) and the standard deviation is close to 0.0172. The theory describes the experiment faithfully.

> 💡 **How many calibration customers?** With $n=300$, the actual coverage of a given calibration set can easily fall to 87% or rise to 93% (± two standard deviations: ±3.5 points). With $n=2{,}400$, the standard deviation is about $0.006$. The guarantee is valid for any $n$, but the larger $n$ is, the closer the *actual* coverage gets to the *announced* coverage.

### 5.5.4 A marginal guarantee, not a conditional one

Here is the nuance that gets lost most often. Let us compute the coverage **separately** for each actual class:

| | Coverage | Mean size of the set |
|---|---:|---:|
| **Overall** | 0.9025 | 1.006 |
| Among the customers who **leave** | **0.4955** | |
| Among the customers who stay | 0.969 | |

The overall coverage is 90%, but it is **only 49.6% for the customers who leave**, the ones we care about. How is this possible? The guarantee is *marginal*: it averages over all customers. Now 86% of the customers stay, and the model covers them at 97%; that is enough to reach 90% on average, even while leaving one churner in two uncovered. It is the counterpart, for set prediction, of the accuracy trap of 5.1.2.

**The remedy: Mondrian conformal prediction (conditional on the class).** We compute one quantile **per class** (using only the calibration customers of that class). The guarantee then holds *within each class*. The table compares it with the global method used so far, known as LAC (*least ambiguous set-valued classifier*):

| | LAC (global) | Mondrian |
|---|---:|---:|
| Coverage among the churners | 0.4955 | **0.9021** |
| Coverage among the customers who stay | 0.969 | 0.9157 |
| Mean size of the sets | 1.006 | 1.213 |

The price: larger sets (1.21 classes on average instead of 1.01), that is, more hesitations on display. This is normal: you cannot be sure of covering the churners at 90% and stay precise at the same time, with a model whose AUC is 0.90.

There are other nonconformity scores. The **APS** score (*adaptive prediction sets*) accumulates the class probabilities in decreasing order; with a small dose of randomness, it gives here a coverage of 0.900 and a mean size of 1.107, with 4.5% of empty sets. The choice of the score is a compromise between the size of the sets and the evenness of the coverage.

### 5.5.5 In regression: intervals with a guarantee

The same principle applies to a numerical target, here the spend over six months. The score is the **absolute error** $s(x,y)=\lvert y-\hat f(x)\rvert$, and the interval is $[\hat f(x)-\hat q,\ \hat f(x)+\hat q]$ (cut at zero, since a spend cannot be negative).


With $\alpha=0.10$, the half-width is $\hat q=142.4$ dollars. The coverage on the test set is **0.910**, in line with the guarantee. But the defect is obvious: **the width is the same for all customers**, whether they are small or big spenders. Let us split the customers into three thirds by predicted spend:

| Third of the predicted spend | Coverage (constant-width interval) | Coverage (CQR) | Mean CQR width |
|---|---:|---:|---:|
| Low forecast | 0.994 | 0.922 | \$74 |
| Medium forecast | 0.975 | 0.916 | \$138 |
| High forecast | **0.760** | 0.892 | \$344 |

The constant-width intervals are **too wide** for the small customers (99% coverage, a waste of precision) and **too narrow** for the big ones (76%, well below the target). We prefer intervals that adapt. **Conformalized quantile regression** (CQR) offers a way: we first train two quantile regression models (at levels 5% and 95%, with the pinball loss of 5.1.10), which provide an interval $[\hat\ell(x),\hat u(x)]$ of variable width. But, as we saw in 5.1.10, an estimated quantile has no guarantee. We therefore correct by conformalization: the score is $s(x,y)=\max\bigl(\hat\ell(x)-y,\ y-\hat u(x)\bigr)$ (negative when $y$ is inside the interval), and the final interval is $[\hat\ell(x)-\hat q,\ \hat u(x)+\hat q]$.

Here, the correction is **exactly zero** ($\hat q=0$): the two quantile models already covered 90% of the calibration customers. (With 36% of customers at zero spend, the 5% quantile model predicts exactly 0 for every customer in the calibration set, so the nonconformity score of those who spend nothing is exactly 0.) The coverage is **0.910**, the mean width **\$185** (against \$210 for the constant interval: *shorter* intervals for equal coverage), and the coverages by third are much more even (0.92, 0.92 and 0.89). The width adapts: \$74 for the low spenders, \$344 for the big ones.

![90% intervals for one customer in 24, sorted by predicted spend: constant width (left) and CQR (right). The orange points are the actual spends.](figures/ch05-conformal-regression.png)

### 5.5.6 Limits and good practice

- **The coverage remains marginal.** Even with CQR, the coverage among the customers whose spend is strictly positive is only 0.860 (the 36% of customers who spend nothing are covered at 100% and raise the average). A guarantee that is *conditional* on a subgroup requires calibrating on that subgroup (like Mondrian) or more advanced methods.
- **Exchangeability is a real assumption.** If tomorrow's customers do not look like those of the calibration set (a change of season, of population), the guarantee falls. Monitor the empirical coverage in production, and recalibrate.
- **The guarantee does not replace a good model.** A bad model gives huge sets or very wide intervals: they are valid, but useless. The mean width is therefore, in itself, a measure of quality.
- **You need calibration data** (a few hundred at least) that you cannot reuse for training. The *cross-conformal* or *jackknife+* variants avoid sacrificing data, at the cost of heavier computation.

> ✅ **Key takeaways**
> - Conformal prediction turns **any model** into one that announces a **set** or an **interval** with a guaranteed coverage $\ge1-\alpha$.
> - Recipe: a nonconformity score, its quantile of order $\lceil(n+1)(1-\alpha)\rceil/n$ on a separate calibration set, then the set $\{y:s(x,y)\le\hat q\}$.
> - The proof needs only **exchangeability**: the rank of one score among $n+1$ is uniform.
> - The guarantee is **marginal**: it can hide a very low coverage for a rare class (49.6% for the churners!); the **Mondrian** version makes it valid class by class.
> - In regression, constant-width intervals are ill-suited; **CQR** makes them adaptive.

> 📒 **Practice.** Workbook, chapter 5: application 5.10, exercises 5.13 and 5.14.


## Chapter 5 summary

You can now:

- **choose the right measure**: accuracy compared with the "majority class" model, precision, recall, $F_\beta$ and MCC for a decision with a threshold; the **AUC** (the probability that a positive is ranked above a negative) and the **average precision** to judge a score, the latter being the only one of the two that sees the prevalence; the **log loss** and the **Brier score** to judge probabilities; MAE, RMSE, $R^2$ and the pinball loss in regression, avoiding the MAPE when the target contains zeros;
- **turn a score into a decision** through the costs, with the threshold $t^\star=c/(sV)$, and read the **gain** and the **lift** when you think in terms of budget;
- **check the calibration** of a model with a reliability diagram, understand why forests are underconfident, overfitted boosting overconfident and why class weights shift the prevalence, and **repair** it with Platt scaling, isotonic regression (both on a separate set) or the exact correction of a prevalence shift;
- **explain a model**: permutation importance (and its trap with correlated features), PDP and ICE, LIME (and its instability), **Shapley values** and SHAP, with the efficiency property that decomposes each prediction exactly; and use interpretability to **flush out a data leak**;
- (optionally) **audit the fairness** of a model by group, understand that recall, precision and false alarms cannot all be equalized at once when the base rates differ, and not confuse removing a sensitive variable with removing the bias;
- (optionally) **quantify uncertainty** with conformal prediction: a coverage guarantee that holds in finite samples for any model, but marginal, not conditional.

One thread runs through the chapter: **a metric, a threshold or an explanation is worth only as much as the question it is attached to**. The AUC that pleases the data scientist, the accuracy that reassures the client and the 0.5 threshold that everyone has always used answer three different questions; none of them is "the" question of the owner, which is in dollars.

The complementary chapters that follow apply these tools to particular problems: anomaly and fraud detection (chapter 6, where the positive class is extremely rare, and so where the precision-recall curve is king), recommender systems (chapter 7), semi-supervised and active learning (chapter 8) and reinforcement learning (chapter 9).

> 📒 **Practice.** Workbook, chapter 5: applications 5.1 to 5.10 and exercises 5.1 to 5.14.
