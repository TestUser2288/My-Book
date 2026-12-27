## 6.1 The problem and its evaluation

Before looking for *how* to detect anomalies, we have to agree on what we are looking for and on how to know whether we have succeeded. This section is the most important of the chapter: it explains why the reflexes of the previous chapters (accuracy, a simple training/test split) are no longer enough when 99% of the cases are normal.

### 6.1.1 What is an anomaly?

An **anomaly** is an observation that departs so much from what is usual that it seems to come from a different mechanism. There are three kinds, depending on what is strange:

| Type | What is strange | Example in the shop |
|---|---|---|
| **Point anomaly** | the observation, taken alone | an order of \$2,400 when the usual order is \$60 |
| **Contextual anomaly** | the observation *in its context* | an order of \$80 at three in the morning, placed from an account created the day before; the same order at noon, from an old account, is ordinary |
| **Collective anomaly** | a group of observations, each one ordinary | fifteen orders of \$20, within ten minutes, on the same account |

In our data, each row is an order, but several columns summarize its context (the age of the account, the number of orders in the last 24 hours): this is how a contextual or collective anomaly is turned into a *point anomaly in a space of good features*. Choosing these features is, here as elsewhere, half the work (chapter 4).

> ⚠️ **An anomaly is not a fraud.** An anomaly is a **statistical** fact ("it is rare"); a fraud is a **business** fact ("it is dishonest"). A loyal customer who buys a \$900 gift is an anomaly that is not a fraud (false alarm); a careful fraudster who orders \$40 worth of goods from an old hacked account is a fraud that is not an anomaly (missed fraud). An anomaly detector only ever produces **leads**: it is the check that settles the matter.

The figure below shows why the problem is hard. The two types of fraud differ from normal orders on several variables, but **the distributions overlap widely**: no single variable is enough.

```python hide
fig, axes = plt.subplots(1, 3, figsize=(11.5, 3.6))
groups = [(0, "normal orders", MUTED), (1, "type 1 fraud (new account)", ORANGE), (2, "type 2 fraud (account takeover)", VIOLET)]
panels = [("log_amount", "amount of the order", [10, 30, 100, 300, 1000], np.log, "$"),
          ("log_distance", "billing-delivery distance", [1, 10, 100, 1000], np.log1p, "km"),
          ("log_account_age", "age of the account", [1, 10, 100, 1000], np.log1p, "days")]
for ax, (col, title, ticks, f, unit) in zip(axes, panels):
    bins = np.linspace(X[col].min(), X[col].max(), 40)
    for g, name, color in groups:
        ax.hist(X.loc[t["fraud_type"] == g, col], bins=bins, density=True, histtype="stepfilled" if g == 0 else "step",
                color=color, alpha=0.35 if g == 0 else 1, lw=1.8, label=name)
    ax.set_xticks([f(v) for v in ticks]); ax.set_xticklabels([str(v) for v in ticks])
    ax.set_xlabel(f"{title} ({unit}, log scale)"); ax.set_yticks([])
axes[0].set_ylabel("density")
h_, l_ = axes[0].get_legend_handles_labels()
fig.legend(h_, l_, frameon=False, fontsize=8.5, loc="upper center", ncol=3, bbox_to_anchor=(0.5, 1.04))
plt.tight_layout(); plt.savefig("figures/ch06-fraud-types.png", dpi=200, bbox_inches="tight"); plt.close()
print("figure saved")
```
<!--output-->
```text
figure saved
```

![Distribution of the amount, of the distance between the addresses, and of the age of the account (logarithmic scales) for normal orders (gray) and the two types of fraud (orange and violet). The frauds are shifted, but their distributions overlap that of the normal orders.](figures/ch06-fraud-types.png)

### 6.1.2 Why supervised learning is not always enough

If we have labels ("fraud" or "normal"), why not simply train a classifier, as in chapter 2? It works, and we will do it in 6.1.4: when labels are plentiful and representative, it is often the **best** solution. But several obstacles arise, and they explain why a whole field of unsupervised methods exists:

1. **The extreme imbalance.** Out of 60,000 orders, 486 are frauds: about **one in 123**. The model sees very few positive examples, and a classifier that answers "normal" everywhere is hardly ever wrong (6.1.3). Chapter 4 (section 4.3) presents the remedies (weighting, resampling).
2. **The delay of the labels.** A fraud is only *confirmed* when the victim disputes the charge, often **one to three months later**. The labels therefore describe the world of two months ago: the model learns the past.
3. **The adversary adapts.** Fraudsters change their methods as soon as they get caught. A model trained on yesterday's frauds recognizes yesterday's frauds.
4. **The frauds never seen before.** A classifier only recognizes what looks like labeled examples. An anomaly detector flags *everything that is unusual*, including a brand new type of fraud.
5. **The labels are biased.** Only orders that were **examined** or **disputed** receive a label; the frauds that were never discovered appear in the data as "normal" (a selection bias, in the sense of Volume II, section 7.1).

None of these difficulties rules out supervised learning; but they justify having **several tools**, knowing how to compare them, and combining them (6.4.5).

### 6.1.3 Accuracy no longer means anything

Imagine a lazy detector that answers "normal" to every order. On our test set, its **accuracy** (the proportion of correct answers) is high:

```python hide
lazy_accuracy = 1 - y_test.mean()
print("accuracy of the lazy detector (never an alert):", round(100 * lazy_accuracy, 2), "%")
print("frauds detected:", 0, "out of", int(y_test.sum()))
```
<!--output-->
```text
accuracy of the lazy detector (never an alert): 99.19 %
frauds detected: 0 out of 146
```

The accuracy of the lazy detector is **99.19%**: nothing extraordinary there, it is simply the share of normal orders (1 − 0.0081). Yet it detects **no** fraud at all. A measure that gives 99.19% to a useless detector cannot be used to choose a detector.

A second, subtler pitfall concerns the **probability that an alert is correct**. Suppose we have a rather good detector: it spots **80%** of the frauds (recall) and raises a false alarm on only **1%** of the normal orders (false alarm rate). Out of 100,000 orders with one fraud in 123 orders (0.8%), how many alerts are real frauds? By Bayes' theorem (Volume I, section 2.1.6), with $F$ = "the order is a fraud" and $A$ = "the detector raises an alert":

$$P(F\mid A)=\frac{P(A\mid F)\,P(F)}{P(A\mid F)\,P(F)+P(A\mid \bar F)\,P(\bar F)}=\frac{0.80\times0.008}{0.80\times0.008+0.01\times0.992}=\frac{0.0064}{0.01632}\approx 0.39.$$

**Fewer than four alerts in ten are real frauds**, even though the detector is excellent on paper. The reason is the same as for the medical tests of Volume I: when the event is rare, even a low false alarm rate on the immense normal majority produces many more false alarms than true ones. That is why we must reason in terms of **precision** ("among the alerts, what share is correct?"), and not only in terms of error rates.

> 💡 **Remember this for any rare problem.** Accuracy mostly measures the majority class. We need two complementary questions: *"how many of the frauds do we find?"* (**recall**) and *"among the alerts, how many are real frauds?"* (**precision**).

### 6.1.4 A supervised reference model

Before looking at the unsupervised methods, let us set a point of comparison: a **supervised classifier** trained with the labels of the training set. It is the method of chapter 2 (gradient boosting, section 2.4), with **class weighting** to compensate for the imbalance (section 4.3). The details of such a model are those of chapters 2 and 4; here, all we need is to fit it and score the test set:

```python
from sklearn.ensemble import HistGradientBoostingClassifier

model = HistGradientBoostingClassifier(class_weight="balanced", max_iter=150, random_state=0)
model.fit(X_train, y_train)                           # the labels are used here
scores_gbm = model.predict_proba(X_test)[:, 1]        # estimated probability of fraud
```

```python hide
evaluate("Gradient boosting (supervised)", scores_gbm)
raw = HistGradientBoostingClassifier(max_iter=150, random_state=0).fit(X_train, y_train)
r_raw = evaluate("GBM without weighting", raw.predict_proba(X_test)[:, 1])
r = R["Gradient boosting (supervised)"]
print({k: round(float(v), 3) for k, v in r.items()})
print("without weighting: AUC", round(r_raw["AUC"], 3), "AP", round(r_raw["AP"], 3))
print("prevalence (AP of a random score):", round(y_test.mean(), 4))
```
<!--output-->
```text
{'AUC': 0.971, 'AP': 0.646, 'Pk': 0.616, 'precision': 0.55, 'recall1': 0.716, 'recall2': 0.631, 'recall': 0.678}
without weighting: AUC 0.962 AP 0.601
prevalence (AP of a random score): 0.0081
```

On the test set, this reference model reaches an area under the ROC curve of **0.971**: a result that looks almost perfect. We will see that this measure is misleading (6.1.5), because reality is much more modest: at the budget of 180 alerts (1% of the orders), **55%** of the alerts are real frauds and **68%** of the test frauds are found.

### 6.1.5 The right measuring tools

A detector produces a **score** (the higher it is, the more suspicious the order); we raise an alert above a threshold. For each threshold, we count four numbers: the true alerts ($TP$), the false alarms ($FP$), the missed frauds ($FN$), and the normal orders let through ($TN$). Here is an example by hand, with 10,000 orders including 80 frauds, and a detector that raises 100 alerts, 40 of them correct:

| | Fraud | Normal | Total |
|---|---:|---:|---:|
| **Alert** | $TP=40$ | $FP=60$ | 100 |
| **No alert** | $FN=40$ | $TN=9{,}860$ | 9,900 |
| **Total** | 80 | 9,920 | 10,000 |

- **Accuracy**: $(40+9{,}860)/10{,}000=99.0\%$ (worse than that of the lazy detector, 99.2%, although this one is far more useful).
- **Precision**: $TP/(TP+FP)=40/100=40\%$: out of ten alerts, four are correct.
- **Recall**: $TP/(TP+FN)=40/80=50\%$: half of the frauds are found.
- **F1 score** (the harmonic mean of the two): $2\times0.4\times0.5/(0.4+0.5)\approx 0.44$.

Precision and recall move in opposite directions when we shift the threshold: lowering the threshold raises recall (we find more frauds) but lowers precision (we raise more false alarms). The **precision-recall curve** (PR curve) traces this tension for all thresholds, and its area is the **average precision** (AP). The **ROC** curve, seen in chapter 5 (section 5.1), plots recall against the false alarm rate, and its area is the AUC.

> ⚠️ **On imbalanced data, the AUC is too optimistic.** The false alarm rate is computed relative to the 59,500 or so normal orders: even 1,000 false alarms are only about 2% of that total, and the ROC curve stays glued to the upper left corner. Precision, on the other hand, is computed relative to the **alerts**: 1,000 false alarms swamp the few hundred true ones. The PR curve is therefore much harsher, and so more informative. A **random** detector has an AUC of 0.5 but an AP equal to the prevalence (here 0.008): the AP is read against this floor.

```python hide
fpr, tpr, _ = roc_curve(y_test, scores_gbm)
prec, rec, _ = precision_recall_curve(y_test, scores_gbm)
r = R["Gradient boosting (supervised)"]
fp_budget = budget * (1 - r["precision"]) / (len(y_test) - y_test.sum())
fig, ax = plt.subplots(1, 2, figsize=(10.5, 4.1))
ax[0].plot(fpr, tpr, color=BLUE, lw=2); ax[0].plot([0, 1], [0, 1], color=MUTED, ls="--", lw=1)
ax[0].scatter([fp_budget], [r["recall"]], color=ORANGE, zorder=3, s=36)
ax[0].annotate("budget of 180 alerts", (fp_budget, r["recall"]), xytext=(0.09, 0.52), color=ORANGE, arrowprops=dict(arrowstyle="-", color=ORANGE))
ax[0].set_xlabel("false alarm rate"); ax[0].set_ylabel("recall (frauds found)")
ax[0].set_title(f"ROC curve: AUC = {r['AUC']:.3f}")
ax[1].plot(rec, prec, color=BLUE, lw=2); ax[1].axhline(y_test.mean(), color=MUTED, ls="--", lw=1)
ax[1].text(0.02, y_test.mean() + 0.03, "random score (precision = 0.8%)", color=MUTED, fontsize=8)
ax[1].scatter([r["recall"]], [r["precision"]], color=ORANGE, zorder=3, s=36)
ax[1].annotate("budget of 180 alerts", (r["recall"], r["precision"]), xytext=(0.2, 0.2), color=ORANGE, arrowprops=dict(arrowstyle="-", color=ORANGE))
ax[1].set_xlabel("recall (frauds found)"); ax[1].set_ylabel("precision (correct alerts)")
ax[1].set_title(f"Precision-recall curve: AP = {r['AP']:.3f}"); ax[1].set_ylim(0, 1.02)
plt.tight_layout(); plt.savefig("figures/ch06-pr-roc.png", dpi=200, bbox_inches="tight"); plt.close()
print("false alarms at the budget:", int(round(budget * (1 - r["precision"]))), "or a rate of", round(100 * fp_budget, 2), "%")
```
<!--output-->
```text
false alarms at the budget: 81 or a rate of 0.45 %
```

![The same supervised detector, seen through the ROC curve (left) and through the precision-recall curve (right). The AUC of 0.971 suggests an almost perfect detector, whereas precision drops as soon as we want to find more than half of the frauds. The orange point is the operating point at the budget of 180 alerts.](figures/ch06-pr-roc.png)

The same detector gets an AUC of **0.971** and an AP of **0.646**. At the budget of 180 alerts, we have only 99 true alerts and 81 false ones: the false alarm rate is just **0.45%** (which looks negligible on the ROC curve), whereas **45% of the alerts are false** (which is what matters to the owner). It is the PR curve that tells the operational truth.

Three measures are used throughout the chapter, with a detector evaluated **at a fixed budget**:

- the **AP** (average precision), which summarizes the whole PR curve;
- the **precision at $k$**: the share of real frauds among the $k$ most suspicious orders, where $k$ is the number of frauds in the test set;
- the **recall at the budget**: the share of the frauds found among the 180 alerts (1% of the orders), broken down by type of fraud.

### 6.1.6 From score to money

The alert budget is a constraint of the owner, not a law of nature. The right number of alerts depends on the **costs**. Let us make simple assumptions:

- an undetected fraud **costs the amount of the order** (refund and lost goods);
- an alert **costs \$4** of checking (whether the order is fraudulent or not, someone has to look at it);
- a detected fraud is blocked: it costs nothing more than its check.

If we raise the $n$ most suspicious alerts, the total cost is the sum of the amounts of the frauds that slip through the net, plus $4n$. We can plot this cost as a function of $n$:

```python hide
def cost_curve(score, review=4.0):
    """Total cost ($) as a function of the number of alerts n = 1, 2, 3...: missed frauds + cost of the checks."""
    order = np.argsort(-score)
    missed = (y_test * amount_test).sum() - np.cumsum(y_test[order] * amount_test[order])
    return missed + review * np.arange(1, len(order) + 1)

c = cost_curve(scores_gbm)
cost_no_alert = (y_test * amount_test).sum()
n_opt = int(c.argmin() + 1)
fig, ax = plt.subplots(figsize=(8, 3.9))
n = np.arange(1, 1501)
ax.plot(n, c[:1500], color=BLUE, lw=2)
ax.axhline(cost_no_alert, color=MUTED, ls="--", lw=1); ax.text(900, cost_no_alert - 700, f"no alert: ${cost_no_alert:,.0f}", color=MUTED, fontsize=8.5)
ax.scatter([n_opt], [c[n_opt - 1]], color=ORANGE, zorder=3); ax.annotate(f"minimum: {n_opt} alerts\n${c[n_opt - 1]:,.0f}", (n_opt, c[n_opt - 1]), xytext=(n_opt + 150, c[n_opt - 1] + 2800), color=ORANGE, arrowprops=dict(arrowstyle="-", color=ORANGE))
ax.scatter([budget], [c[budget - 1]], color=VIOLET, zorder=3); ax.annotate(f"budget of 180 alerts\n${c[budget - 1]:,.0f}", (budget, c[budget - 1]), xytext=(budget - 10, c[budget - 1] + 3800), color=VIOLET, arrowprops=dict(arrowstyle="-", color=VIOLET))
ax.set_xlabel("number of alerts examined (most suspicious first)"); ax.set_ylabel("total cost on the test set ($)")
ax.set_ylim(0, cost_no_alert * 1.12)
plt.tight_layout(); plt.savefig("figures/ch06-cost.png", dpi=200, bbox_inches="tight"); plt.close()
print("cost with no alert:", round(cost_no_alert), "| minimum:", round(c[n_opt - 1]), "at", n_opt, "alerts | at the budget:", round(c[budget - 1]))
print("reduction at the minimum:", round(100 * (1 - c[n_opt - 1] / cost_no_alert)), "%; at the budget:", round(100 * (1 - c[budget - 1] / cost_no_alert)), "%")
```
<!--output-->
```text
cost with no alert: 14404 | minimum: 4453 at 461 alerts | at the budget: 5230
reduction at the minimum: 69 %; at the budget: 64 %
```

![Total cost (missed frauds plus checks) as a function of the number of alerts examined, with the supervised detector. With no alert at all, the shop loses the full amount of the frauds. The cost goes through a minimum, then climbs again when the checks cost more than the frauds they find.](figures/ch06-cost.png)

With no alert at all, the frauds of the test set cost **\$14,404**. With the 180 alerts of the budget, the cost falls to **\$5,230**; it is lowest at **461 alerts** (about 2.6% of the orders), at **\$4,453**, or **69% less** than without a detector. Beyond that, each additional alert costs more (\$4) than it brings in (the further down the list we go, the less likely the alerts are to be frauds).

Two remarks about this curve. It depends entirely on the **assumptions** (the cost of a check, the cost of a missed fraud): the owner knows them better than the modeler, and we have to ask her. And it tells us where to stop: a threshold is chosen on the **cost**, not on an abstract statistical measure (chapter 5, section 5.1, discusses the choice of a threshold for a classifier).

> ✅ **Key takeaways.**
> - An anomaly is a statistical fact ("it is rare"); a fraud is a business fact. The detector produces ranked **leads**, which we then check.
> - Supervised learning is often the best choice when labels are plentiful; it suffers from the imbalance, the delay of the labels, the adaptation of the fraudsters, and brand new frauds.
> - **Accuracy is useless** (99.19% for a detector that detects nothing). We need **precision** and **recall**, summarized by the PR curve and the **AP**, compared with the floor given by the prevalence.
> - The ROC curve is too optimistic when positive cases are extremely rare.
> - A threshold is chosen by comparing the **costs** (missed fraud versus check).

> 📒 **Practice.** Workbook, chapter 6: application 6.1, exercises 6.1 to 6.4.
