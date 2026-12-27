## 1.4 Baselines and experimental rigor

A score only means something when it is **compared** with something else. "Our model reaches an AUC of 0.89" does not say whether this is remarkable or mediocre, and even less whether the difference from the previous model is real or down to chance. This section gives three tools for rigor: **baseline models** (what we have to beat), **comparisons with uncertainty** (by how much do we beat it, and is it real?), and the **reporting protocol** (how to present a result honestly).

### 1.4.1 The baseline: the opponent to beat

Before training anything sophisticated, we build very simple **baseline models**, which set the level you get "for free". A complex model that does not beat them has no reason to exist.

| Baseline | Principle | What it tells you |
|---|---|---|
| **Naive** | always the majority class, or always the average probability (14% churn) | the "no information" level |
| **Business rule** | a score built from a single obvious feature (here: the older the last order, the riskier the customer) | what an expert gets without a model |
| **Simple model** | a logistic regression | what a standard, interpretable linear model brings |
| **Current model** | what is already in production, if there is one | the bar to clear for the project to be useful |

Let us measure them on the training data by 5-fold cross-validation, with four metrics: the AUC, the average precision (area under the precision-recall curve, which equals the prevalence of 14% for a model without information), the log loss and the accuracy.

```python
from sklearn.dummy import DummyClassifier

naive = cross_val_score(DummyClassifier(strategy="most_frequent"), X_tr, y_tr, cv=5, scoring="accuracy")
print("accuracy of the naive model:", naive.mean().round(3))
```
<!--output-->
```text
accuracy of the naive model: 0.86
```

```python hide
cv5 = StratifiedKFold(5, shuffle=True, random_state=0); rows = {}
def evaluate(model, name):
    r = cross_validate(model, X_tr, y_tr, cv=cv5, scoring=["roc_auc", "average_precision", "neg_log_loss", "accuracy"])
    rows[name] = [r["test_roc_auc"].mean(), r["test_average_precision"].mean(), -r["test_neg_log_loss"].mean(), r["test_accuracy"].mean()]
evaluate(DummyClassifier(strategy="prior"), "naive (prevalence)"); evaluate(logit_model(), "logistic regression"); evaluate(hgb_model(), "gradient boosting")
au, ap = [], []
for a, b in cv5.split(X_tr, y_tr):
    s = X_tr.iloc[b]["recency_days"]; au.append(roc_auc_score(y_tr.iloc[b], s)); ap.append(average_precision_score(y_tr.iloc[b], s))
rows["rule: recency alone"] = [np.mean(au), np.mean(ap), np.nan, np.nan]
tab = pd.DataFrame(rows, index=["AUC", "average precision", "log loss", "accuracy"]).T.loc[["naive (prevalence)", "rule: recency alone", "logistic regression", "gradient boosting"]]
p1 = y_tr.mean(); print("log loss of a naive model, by hand: -(p ln p + (1-p) ln(1-p)) =", round(-(p1 * np.log(p1) + (1 - p1) * np.log(1 - p1)), 3))
```
<!--output-->
```text
log loss of a naive model, by hand: -(p ln p + (1-p) ln(1-p)) = 0.406
```

```python hide-code
print(tab.round(3).to_string())
```
<!--output-->
```text
                       AUC  average precision  log loss  accuracy
naive (prevalence)   0.500              0.140     0.406     0.860
rule: recency alone  0.742              0.329       NaN       NaN
logistic regression  0.860              0.564     0.288     0.883
gradient boosting    0.888              0.617     0.270     0.892
```

Three readings:

1. The naive model gets an accuracy of **0.860** and an AUC of **0.500**: it has learned nothing and yet is "wrong" in only 14% of the cases. Its log loss (0.406) is that of a coin biased at 14.04%: $-[0.1404\ln0.1404+0.8596\ln0.8596]\approx0.406$, which you can check by hand.
2. The **business rule** (recency alone) already gives an AUC of 0.74: it captures a real part of the signal. This is the level of "an analyst with a spreadsheet".
3. Logistic regression climbs to 0.860, gradient boosting to 0.888. Accuracy, on the other hand, hardly moves (0.860 → 0.883 → 0.892): we see once more why **it is a poor judge** on an imbalanced problem.

> 💡 **The right reflex.** Always present a result in the form "*X, against Y for the baseline*". A gain of 0.03 of AUC over a logistic regression can be worth thousands of dollars or nothing at all depending on the business: it is up to the owner, not the algorithm, to say so. But without the baseline, the question cannot even be asked.

### 1.4.2 Comparing two models: is the difference real?

Gradient boosting beats logistic regression by 0.03 of AUC. But we have seen (section 1.2.4) that a cross-validation is noisy: is this difference **real**, or could it have appeared by chance? Here are three tools, which answer slightly different questions.

**The common principle: paired comparison.** We evaluate **both models on the same splits** and study the **difference** of the scores, split by split. This removes the shared variability (an "easy" split is easy for both) and keeps only what really separates the models.

**(1) The corrected $t$-test (Nadeau and Bengio, 2003).** We repeat $J=15$ random 75% / 25% splits of the training set ($n_1=6{,}750$ customers to train, $n_2=2{,}250$ to validate) and record the AUC difference $d_j$ on each split. The usual $t$-test treats the $J$ differences as **independent**: $t=\bar d\big/\sqrt{s_d^2/J}$. This is wrong, because the training sets of the different splits overlap a lot: the differences are correlated, the variance of their mean is **underestimated**, and the tests conclude too often that there is a difference. Nadeau and Bengio correct the variance by enlarging it with a term linked to the ratio of the sizes:
$$t=\frac{\bar d}{\sqrt{\left(\dfrac1J+\dfrac{n_2}{n_1}\right)s_d^2}},\qquad\text{to be compared with a Student distribution with }J-1\text{ degrees of freedom.}$$
Here $\frac1J+\frac{n_2}{n_1}=\frac1{15}+\frac{2{,}250}{6{,}750}=0.067+0.333=0.4$: the correction multiplies the variance by about 6 compared with the naive formula ($0.4$ instead of $1/15=0.067$).

```python hide
from scipy import stats
ss = ShuffleSplit(15, test_size=0.25, random_state=0); al, ah = [], []
for a, b in ss.split(X_tr, y_tr):
    al.append(roc_auc_score(y_tr.iloc[b], logit_model().fit(X_tr.iloc[a], y_tr.iloc[a]).predict_proba(X_tr.iloc[b])[:, 1]))
    ah.append(roc_auc_score(y_tr.iloc[b], hgb_model().fit(X_tr.iloc[a], y_tr.iloc[a]).predict_proba(X_tr.iloc[b])[:, 1]))
d = np.array(ah) - np.array(al); J = 15; n1, n2 = len(a), len(b)
t_naive = d.mean() / np.sqrt(d.var(ddof=1) / J); fac = 1 / J + n2 / n1; t_corr = d.mean() / np.sqrt(fac * d.var(ddof=1))
se = np.sqrt(fac * d.var(ddof=1)); tq = stats.t.ppf(0.975, J - 1)
print("mean AUC difference", d.mean().round(4), "| standard deviation of the differences", d.std(ddof=1).round(4), "| n1, n2", n1, n2, "| factor", round(fac, 3))
print("naive t", t_naive.round(2), "| corrected t", t_corr.round(2), "| corrected p", stats.t.sf(abs(t_corr), J - 1) * 2, "| corrected CI95", (d.mean() - tq * se).round(4), (d.mean() + tq * se).round(4))
```
<!--output-->
```text
mean AUC difference 0.0296 | standard deviation of the differences 0.0065 | n1, n2 6750 2250 | factor 0.4
naive t 17.71 | corrected t 7.23 | corrected p 4.369614147413556e-06 | corrected CI95 0.0208 0.0384
```

On our data: mean AUC difference $\bar d=0.030$, standard deviation of the differences $s_d=0.0065$. The naive test gives $t=17.7$ (absurdly significant). The corrected test gives **$t=7.2$**, still very significant, with a **95% confidence interval of 0.021 to 0.038** for the AUC difference. Honest conclusion: boosting is better than logistic regression, by **two to four points of AUC** on these data; it is not down to chance.

**(2) McNemar's test.** It compares two **classifiers** (decisions, not scores) on the **same** dataset. We look only at the customers on whom the two models **disagree**: $b$ customers where model A is right and B wrong, $c$ customers where A is wrong and B right. Under the hypothesis "the two models have the same accuracy", these disagreements fall on either side like coin flips, and
$$\chi^2=\frac{(|b-c|-1)^2}{b+c}\quad\text{approximately follows a }\chi^2\text{ distribution with 1 degree of freedom.}$$
On a validation set of 2,700 customers, with the rule "contact the customer if the estimated risk exceeds 25%":

```python hide
a, b, ya, yb = train_test_split(X_tr, y_tr, test_size=0.3, stratify=y_tr, random_state=2)
pl = logit_model().fit(a, ya).predict_proba(b)[:, 1]; ph = hgb_model().fit(a, ya).predict_proba(b)[:, 1]
threshold = 0.25; ok_l = (pl > threshold).astype(int) == yb.values; ok_h = (ph > threshold).astype(int) == yb.values
bb = int((ok_l & ~ok_h).sum()); cc = int((~ok_l & ok_h).sum()); chi = (abs(bb - cc) - 1) ** 2 / (bb + cc)
print("validation:", len(yb), "customers | agreement (both right)", int((ok_l & ok_h).sum()), "| (both wrong)", int((~ok_l & ~ok_h).sum()), "| regression right, boosting wrong (b)", bb, "| regression wrong, boosting right (c)", cc)
print("accuracies", ok_l.mean().round(4), ok_h.mean().round(4), "| chi2", round(chi, 2), "| p", stats.chi2.sf(chi, 1))
rng = np.random.default_rng(0); diffs = []
for _ in range(1000):
    i = rng.choice(len(yb), len(yb)); diffs.append(roc_auc_score(yb.values[i], ph[i]) - roc_auc_score(yb.values[i], pl[i]))
d_obs = roc_auc_score(yb, ph) - roc_auc_score(yb, pl)
print("bootstrap: observed AUC difference", round(d_obs, 4), "| CI95", np.percentile(diffs, [2.5, 97.5]).round(4))
```
<!--output-->
```text
validation: 2700 customers | agreement (both right) 2143 | (both wrong) 226 | regression right, boosting wrong (b) 120 | regression wrong, boosting right (c) 211
accuracies 0.8381 0.8719 | chi2 24.47 | p 7.54250626803909e-07
bootstrap: observed AUC difference 0.0235 | CI95 [0.0112 0.0364]
```

The two models disagree on $b+c=331$ customers: logistic regression is right and boosting wrong for 120 of them; it is the other way around for 211. If the two models were equivalent, we would expect about 165 on each side. The calculation gives $\chi^2=\dfrac{(|120-211|-1)^2}{331}=\dfrac{90^2}{331}=24.5$, that is, a p-value of the order of $10^{-6}$: the difference is real. (The accuracy goes from 83.8% to 87.2%.)

**(3) The bootstrap of the validation set.** We draw 1,000 validation sets "of the same size" **with replacement** from the 2,700 customers, and for each one we recompute the AUC difference between the two models, **on the same draw** (pairing). The scatter of these 1,000 differences gives a confidence interval. Here, the observed difference is 0.0235, and the 95% interval runs from **0.011 to 0.036**: it excludes zero.

**Which tool for which question?**

| Tool | Question | What it captures | Limitation |
|---|---|---|---|
| Corrected $t$-test | is **method** A better than B on this type of data? | variability due to training **and** to evaluation | assumes many splits; approximate |
| McNemar | do two **decisions** differ? | variability of the evaluation, at a fixed threshold | a single threshold, does not measure the quality of the scores |
| Bootstrap of the evaluation set | by how much do the **scores** (AUC, loss…) differ? | variability due to the **size** of the evaluation set | **ignores** the variability due to training |

None of them is "the right one": we choose according to the question, and it is better to present two that agree. Above all, remember the habit: **always give an interval along with a performance difference**, and conclude only if it excludes negligible values.

### 1.4.3 Seeds, reproducibility and variability

Many algorithms use randomness: initialization, subsampling of rows or features, internal split for early stopping. Their result depends on a random **seed**. Let us measure what this changes: we train the same gradient boosting model 10 times (with early stopping, which draws an internal validation part at random) on the same training set, with 10 different seeds, and evaluate it each time on the same validation set.

```python hide
sc = []
for s in range(10):
    m = HistGradientBoostingClassifier(categorical_features="from_dtype", early_stopping=True, validation_fraction=0.15, n_iter_no_change=10, max_iter=300, random_state=s).fit(a, ya)
    sc.append(roc_auc_score(yb, m.predict_proba(b)[:, 1]))
print("10 seeds: mean AUC", np.mean(sc).round(4), "| standard deviation", np.std(sc).round(4), "| min", np.min(sc).round(4), "| max", np.max(sc).round(4))
```
<!--output-->
```text
10 seeds: mean AUC 0.8859 | standard deviation 0.0025 | min 0.8814 | max 0.8899
```

The AUC ranges from 0.881 to 0.890 depending on the seed (standard deviation 0.0025): **a spread of nine thousandths for one and the same model**. Two practical consequences:

- A performance difference **below about 0.005 of AUC** between two randomized models is within the noise of the seeds: draw no conclusion from it.
- For a published result, we **fix the seed** (reproducibility: everyone gets the same number) **and** report the mean and standard deviation over several seeds (honesty: the number is not a constant of nature).

Reproducibility also requires **recording everything**: library versions, splits (saved, not redrawn on the fly), parameters, and a **pipeline** that chains the preprocessing and the model so that no step is forgotten or applied in the wrong order.

### 1.4.4 The test set, only once

After all this work on the training set (comparisons, cross-validation, seeds), it remains to put the model to the test on the **test set** of 3,000 customers set aside in section 1.1, **once**. The protocol is strict:

1. all decisions (model, features, settings, threshold) are made **beforehand**, on the training and validation data;
2. we train the final model on **the whole training set**;
3. we evaluate it **only once** on the test set, and report the result **with its interval** (bootstrap of the test set);
4. we change nothing afterwards on the basis of this result.

```python hide
ml = logit_model().fit(X_tr, y_tr); mh = hgb_model().fit(X_tr, y_tr)
pl = ml.predict_proba(X_te)[:, 1]; ph = mh.predict_proba(X_te)[:, 1]
rng = np.random.default_rng(1); bh, bl, bd = [], [], []
for _ in range(1000):
    i = rng.choice(len(y_te), len(y_te)); u = roc_auc_score(y_te.values[i], ph[i]); v = roc_auc_score(y_te.values[i], pl[i]); bh.append(u); bl.append(v); bd.append(u - v)
res = {"logistic regression": (roc_auc_score(y_te, pl), np.percentile(bl, [2.5, 97.5])), "gradient boosting": (roc_auc_score(y_te, ph), np.percentile(bh, [2.5, 97.5]))}
for k, (v, ci) in res.items(): print(f"{k}: test AUC {v:.4f}, CI95 [{ci[0]:.4f}, {ci[1]:.4f}]")
print("difference", round(roc_auc_score(y_te, ph) - roc_auc_score(y_te, pl), 4), "CI95", np.percentile(bd, [2.5, 97.5]).round(4))
cv_ref = {"logistic regression": tab.loc["logistic regression", "AUC"], "gradient boosting": tab.loc["gradient boosting", "AUC"]}
fig, ax = plt.subplots(figsize=(7.4, 2.9))
for k, (name, (v, ci)) in enumerate(res.items()):
    ax.errorbar(v, k, xerr=[[v - ci[0]], [ci[1] - v]], fmt="o", color=[BLUE, ORANGE][k], capsize=5, lw=2, ms=7)
    ax.plot(cv_ref[name], k, marker="D", color=MUTED, ms=6, ls="none", label="cross-validation estimate" if k == 0 else None)
ax.set_yticks([0, 1]); ax.set_yticklabels(list(res)); ax.set_ylim(-0.6, 1.6); ax.set_xlabel("AUC on the test set (3,000 customers), with 95% confidence interval"); ax.legend(frameon=False, loc="lower right", fontsize=8.5); ax.grid(axis="y", visible=False)
plt.tight_layout(); plt.savefig("figures/ch01-final-test.png", dpi=200, bbox_inches="tight"); plt.close()
```
<!--output-->
```text
logistic regression: test AUC 0.8656, CI95 [0.8476, 0.8829]
gradient boosting: test AUC 0.8996, CI95 [0.8829, 0.9137]
difference 0.034 CI95 [0.022  0.0456]
```

![Final AUC of the two models on the test set (colored dots, with 95% bootstrap confidence interval), and cross-validation estimate (gray diamonds).](figures/ch01-final-test.png)

Final result, on customers nobody had looked at: **logistic regression 0.866** (95% interval: 0.848 to 0.883); **gradient boosting 0.900** (0.883 to 0.914); difference of **0.034** (0.022 to 0.046). The cross-validation estimates (0.860 and 0.888, gray diamonds) do fall within these intervals: the workflow has kept its promise. Notice the **width** of the intervals: despite 3,000 test customers, the AUC is known only to within about ±0.016 (there are only about 420 churners). A model announced at "0.8996" is announced with two digits too many: "0.90 ± 0.015" is the right way to present it.

> ⚠️ **If the test result disappoints you.** The temptation is to "touch up" the model and test again. But as soon as a test result guides a decision, the test set is used up: we no longer have an honest estimate. In a real study, you document the disappointing result as it is, or you set aside a **new**, fresh test set.

### 1.4.5 Reporting honestly: a checklist

Let us sum up the rigor of the chapter in a list, to go through before presenting a result to a colleague or to management.

| Item | Question to ask yourself | Example in this chapter |
|---|---|---|
| **Problem** | what is a row? the prediction date? the target, and when is it known? | customer on December 31, churn within 90 days |
| **Leakage** | is every feature known on the prediction date? is the preprocessing inside the pipeline? | `orders_after_target` excluded |
| **Split** | does it imitate real use (time, groups, strata)? | 75% / 25% stratified |
| **Baseline** | what are we comparing with? | naive, recency rule, logistic regression |
| **Metric** | suited to the business? completed beyond accuracy? | AUC, average precision, log loss |
| **Uncertainty** | interval? differences tested? multiple seeds? | bootstrap, corrected $t$-test, 10 seeds |
| **Test** | opened only once? | yes, section 1.4.4 |
| **Limitations** | what can the model not do? | simulated data; 420 churners in the test |

> ✅ **Key takeaways.**
> - A score is judged against a **baseline**: naive, business rule, simple model. The accuracy of a naive model (0.860) puts that of boosting (0.892) back in perspective.
> - Comparing two models means comparing **paired differences** and attaching an **interval** to them: **corrected** $t$-test (the naive $t$ is too optimistic: 17.7 instead of 7.2), McNemar for decisions, bootstrap of the evaluation set for scores.
> - A randomized model varies with its **seed** (standard deviation of 0.0025 of AUC here): fix it, but report the variability too.
> - The **test set** is opened **once**, with its interval; the AUC on a set of 3,000 customers is known to within about ±0.016.

> 📒 **Practice.** Workbook, chapter 1: application 1.7, exercises 1.9 and 1.10.
