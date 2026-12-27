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

```python hide
from sklearn.isotonic import IsotonicRegression
from sklearn.calibration import CalibratedClassifierCV

def reliability(yv, pv, n_bins=10):
    """Reliability diagram with bins of equal size: (mean predicted probability, observed rate, bin size)."""
    order = np.argsort(pv); groups = np.array_split(order, n_bins)
    return np.array([[pv[g].mean(), yv[g].mean(), len(g)] for g in groups])

def ece(yv, pv, n_bins=10):
    t = reliability(yv, pv, n_bins); return float(np.sum(t[:, 2] * np.abs(t[:, 0] - t[:, 1])) / t[:, 2].sum())

gb_over = HistGradientBoostingClassifier(max_iter=300, learning_rate=0.3, max_leaf_nodes=63, min_samples_leaf=5, early_stopping=False, random_state=0).fit(Xtr, ytr)
lr_weighted = LogisticRegression(max_iter=3000, class_weight="balanced").fit(sc.transform(Xtr), ytr)
models = {"logistic": (lambda Z: lr.predict_proba(sc.transform(Z))[:, 1]), "forest": (lambda Z: rf.predict_proba(Z)[:, 1]), "boosting": (lambda Z: gb.predict_proba(Z)[:, 1]),
          "overfitted boosting": (lambda Z: gb_over.predict_proba(Z)[:, 1]), "weighted logistic": (lambda Z: lr_weighted.predict_proba(sc.transform(Z))[:, 1])}
ste = {k: f(Xte) for k, f in models.items()}; sca = {k: f(Xca) for k, f in models.items()}
yt = yte.to_numpy(); yc = yca.to_numpy()
print(f"{'model':22s} {'AUC':>6s} {'Brier':>7s} {'log loss':>9s} {'ECE':>6s} {'mean proba':>14s}")
for k, pk in ste.items():
    print(f"{k:22s} {M.roc_auc_score(yt, pk):6.3f} {M.brier_score_loss(yt, pk):7.4f} {M.log_loss(yt, np.clip(pk, 1e-6, 1 - 1e-6)):9.4f} {ece(yt, pk):6.4f} {pk.mean():14.3f}")
print("observed prevalence:", round(yt.mean(), 3))
for k in ["forest", "overfitted boosting", "weighted logistic"]:
    t = reliability(yt, ste[k], 10)
    print(k, "| predicted probabilities by bin:", np.round(t[:, 0], 3).tolist(), "| observed rates:", np.round(t[:, 1], 3).tolist())
```
<!--output-->
```text
model                     AUC   Brier  log loss    ECE     mean proba
logistic                0.859  0.0872    0.2886 0.0120          0.136
forest                  0.888  0.0808    0.2687 0.0314          0.139
boosting                0.897  0.0758    0.2548 0.0137          0.128
overfitted boosting     0.876  0.1010    0.7143 0.0975          0.094
weighted logistic       0.857  0.1542    0.4588 0.2087          0.349
observed prevalence: 0.14
forest | predicted probabilities by bin: [0.003, 0.011, 0.022, 0.04, 0.062, 0.093, 0.135, 0.193, 0.284, 0.543] | observed rates: [0.004, 0.0, 0.008, 0.033, 0.038, 0.079, 0.1, 0.15, 0.317, 0.675]
overfitted boosting | predicted probabilities by bin: [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.056, 0.886] | observed rates: [0.0, 0.017, 0.017, 0.029, 0.021, 0.096, 0.092, 0.154, 0.35, 0.629]
weighted logistic | predicted probabilities by bin: [0.013, 0.041, 0.08, 0.138, 0.225, 0.335, 0.459, 0.596, 0.73, 0.873] | observed rates: [0.008, 0.008, 0.021, 0.017, 0.042, 0.092, 0.162, 0.183, 0.288, 0.583]
```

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

```python hide
fig, ax = plt.subplots(2, 3, figsize=(11, 7))
for a, (k, pk) in zip(ax.ravel(), list(ste.items()) + [("", None)]):
    if pk is None:
        a.hist(ste["forest"], bins=30, range=(0, 1), color="#1baf7a", alpha=0.7, label="forest"); a.hist(ste["overfitted boosting"], bins=30, range=(0, 1), color="#e34948", alpha=0.5, label="overfitted boosting")
        a.set_yscale("log"); a.set_xlabel("predicted probability"); a.set_ylabel("number of customers (log scale)"); a.legend(frameon=False, fontsize=8); a.set_title("Distribution of the probabilities", fontsize=10); continue
    t = reliability(yt, pk, 10); a.plot([0, 1], [0, 1], color="#898781", ls="--", lw=1); a.plot(t[:, 0], t[:, 1], "o-", color="#2a78d6", lw=1.6, ms=4)
    a.set_title(f"{k} (ECE {ece(yt, pk):.3f})", fontsize=10); a.set_xlim(0, 1); a.set_ylim(0, 1); a.set_xlabel("mean predicted probability"); a.set_ylabel("observed rate")
plt.tight_layout(); plt.savefig("figures/ch05-reliability.png", dpi=200, bbox_inches="tight"); plt.close()
```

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

```python hide
# --- class weights: exact correction by a change of prevalence
pi = ytr.mean(); pi_eff = 0.5                                  # with class_weight="balanced", everything happens as if the prevalence were 1/2
s = ste["weighted logistic"]
odds = s / (1 - s) * (pi / (1 - pi)) / (pi_eff / (1 - pi_eff)); corr = odds / (1 + odds)
print("training prevalence", round(pi, 4), "| raw mean probability", round(s.mean(), 3), "-> corrected", round(corr.mean(), 3), "| test prevalence", round(yt.mean(), 3))
print("raw Brier", round(M.brier_score_loss(yt, s), 4), "-> corrected", round(M.brier_score_loss(yt, corr), 4), "| raw ECE", round(ece(yt, s), 4), "-> corrected", round(ece(yt, corr), 4),
      "| Brier of the unweighted logistic model", round(M.brier_score_loss(yt, ste["logistic"]), 4), "| AUC unchanged:", round(M.roc_auc_score(yt, s), 4), round(M.roc_auc_score(yt, corr), 4))
```
<!--output-->
```text
training prevalence 0.1404 | raw mean probability 0.349 -> corrected 0.135 | test prevalence 0.14
raw Brier 0.1542 -> corrected 0.0881 | raw ECE 0.2087 -> corrected 0.0153 | Brier of the unweighted logistic model 0.0872 | AUC unchanged: 0.8571 0.8571
```

```python hide
# --- Platt and isotonic recalibration of the three damaged models: the table and the figure
def logit_(s): s = np.clip(s, 1e-4, 1 - 1e-4); return np.log(s / (1 - s)).reshape(-1, 1)
fig, ax = plt.subplots(1, 3, figsize=(11, 3.8))
for a, k in zip(ax, ["forest", "overfitted boosting", "weighted logistic"]):
    platt = LogisticRegression(C=1e6, max_iter=1000).fit(logit_(sca[k]), yc)
    iso = IsotonicRegression(out_of_bounds="clip").fit(sca[k], yc)
    versions = {"raw": ste[k], "Platt": platt.predict_proba(logit_(ste[k]))[:, 1], "isotonic": iso.predict(ste[k])}
    print(f"{k:20s} slope a = {platt.coef_[0, 0]:.2f}  intercept b = {platt.intercept_[0]:.2f}")
    a.plot([0, 1], [0, 1], color="#898781", ls="--", lw=1)
    for (name, pk), col in zip(versions.items(), ["#e34948", "#2a78d6", "#1baf7a"]):
        print(f"    {name:9s} Brier {M.brier_score_loss(yt, pk):.4f}  log loss {M.log_loss(yt, np.clip(pk, 1e-6, 1 - 1e-6)):.4f}  ECE {ece(yt, pk):.3f}")
        t = reliability(yt, pk, 10); a.plot(t[:, 0], t[:, 1], "o-", color=col, lw=1.4, ms=3.5, label=name)
    a.set_title(k, fontsize=10); a.set_xlim(0, 1); a.set_ylim(0, 1); a.set_xlabel("mean predicted probability")
ax[0].set_ylabel("observed rate"); ax[0].legend(frameon=False, fontsize=8)
plt.tight_layout(); plt.savefig("figures/ch05-recalibration.png", dpi=200, bbox_inches="tight"); plt.close()
```
<!--output-->
```text
forest               slope a = 1.42  intercept b = 0.55
    raw       Brier 0.0808  log loss 0.2687  ECE 0.031
    Platt     Brier 0.0785  log loss 0.2629  ECE 0.009
    isotonic  Brier 0.0780  log loss 0.2741  ECE 0.014
overfitted boosting  slope a = 0.28  intercept b = -0.19
    raw       Brier 0.1010  log loss 0.7143  ECE 0.098
    Platt     Brier 0.0842  log loss 0.2911  ECE 0.042
    isotonic  Brier 0.0821  log loss 0.2734  ECE 0.012
weighted logistic    slope a = 1.06  intercept b = -1.79
    raw       Brier 0.1542  log loss 0.4588  ECE 0.209
    Platt     Brier 0.0881  log loss 0.2906  ECE 0.014
    isotonic  Brier 0.0887  log loss 0.3129  ECE 0.019
```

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
