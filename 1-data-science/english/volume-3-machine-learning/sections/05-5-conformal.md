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

```python hide
from sklearn.ensemble import HistGradientBoostingRegressor
alpha = 0.10
def q_conf(s, alpha):
    """k-th smallest score, k = ⌈(n+1)(1-α)⌉ (infinite if k > n): exactly the rule of the proof."""
    s = np.sort(s); k = int(np.ceil((len(s) + 1) * (1 - alpha)))
    return float(s[k - 1]) if k <= len(s) else float("inf")
y5c = yte.to_numpy(); ycal = yca.to_numpy()
pcal = gb.predict_proba(Xca); ptest = gb.predict_proba(Xte)
# --- LAC: score = 1 - probability of the true class
s_cal = 1 - pcal[np.arange(len(ycal)), ycal]
n_cal = len(s_cal); level = np.ceil((n_cal + 1) * (1 - alpha)) / n_cal
qhat = q_conf(s_cal, alpha)
sets_ = (1 - ptest) <= qhat
cover = sets_[np.arange(len(y5c)), y5c]; size = sets_.sum(axis=1)
print("n calibration", n_cal, "| level of the quantile", round(level, 4), "| qhat", round(qhat, 4), "-> a set contains class k if p_k >=", round(1 - qhat, 4))
print("overall coverage", round(float(cover.mean()), 4), "| coverage if churn", round(float(cover[y5c == 1].mean()), 4), "| if stay", round(float(cover[y5c == 0].mean()), 4))
print("distribution of the sets: empty", round(float((size == 0).mean()), 3), "| a single element", round(float((size == 1).mean()), 3), "| {stay, churn}", round(float((size == 2).mean()), 3))
# --- Mondrian: one quantile per class
qk = {}
for k in (0, 1):
    sk = s_cal[ycal == k]; nk = len(sk); qk[k] = q_conf(sk, alpha)
sets_m = np.column_stack([(1 - ptest[:, 0]) <= qk[0], (1 - ptest[:, 1]) <= qk[1]])
cm = sets_m[np.arange(len(y5c)), y5c]
print("Mondrian: coverage if churn", round(float(cm[y5c == 1].mean()), 4), "| if stay", round(float(cm[y5c == 0].mean()), 4), "| mean size", round(float(sets_m.sum(axis=1).mean()), 3), "(LAC:", round(float(size.mean()), 3), ")")
# --- randomized APS (binary case)
rng = np.random.default_rng(0)
def aps_scores(p, U):
    top = p.argmax(axis=1); ptop = p.max(axis=1); pmin = 1 - ptop
    s = np.empty_like(p); s[np.arange(len(p)), top] = U * ptop; s[np.arange(len(p)), 1 - top] = ptop + U * pmin
    return s
Ucal = rng.random(len(ycal)); Ute = rng.random(len(y5c))
sc_ = aps_scores(pcal, Ucal)[np.arange(len(ycal)), ycal]
qa = q_conf(sc_, alpha); sets_a = aps_scores(ptest, Ute) <= qa
print("APS: coverage", round(float(sets_a[np.arange(len(y5c)), y5c].mean()), 4), "| mean size", round(float(sets_a.sum(axis=1).mean()), 3), "| empty", round(float((sets_a.sum(axis=1) == 0).mean()), 3))
```
<!--output-->
```text
n calibration 2400 | level of the quantile 0.9004 | qhat 0.5221 -> a set contains class k if p_k >= 0.4779
overall coverage 0.9025 | coverage if churn 0.4955 | if stay 0.969
distribution of the sets: empty 0.0 | a single element 0.994 | {stay, churn} 0.006
Mondrian: coverage if churn 0.9021 | if stay 0.9157 | mean size 1.213 (LAC: 1.006 )
APS: coverage 0.9 | mean size 1.107 | empty 0.045
```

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

```python hide
# --- the guarantee seen by simulation: 1,000 random splits (n = 300 for calibration)
pool_p = np.vstack([pcal, ptest]); pool_y = np.concatenate([ycal, y5c]); pool_s = 1 - pool_p[np.arange(len(pool_y)), pool_y]
rng = np.random.default_rng(1); covs = []; n_ = 300
for _ in range(1000):
    perm = rng.permutation(len(pool_s)); cal, tst = perm[:n_], perm[n_:]
    q = q_conf(pool_s[cal], alpha); covs.append(float((pool_s[tst] <= q).mean()))
covs = np.array(covs); l_ = int(np.floor((n_ + 1) * alpha)); a_, b_ = n_ + 1 - l_, l_
from scipy.stats import beta as beta_
print("simulation: mean coverage", round(covs.mean(), 4), "standard deviation", round(covs.std(), 4), "min", round(covs.min(), 4), "max", round(covs.max(), 4),
      "| theory Beta(", a_, ",", b_, "): mean", round(a_ / (a_ + b_), 4), "standard deviation", round(float(beta_.std(a_, b_)), 4), "| guaranteed bounds: [", 1 - alpha, ",", round(1 - alpha + 1 / (n_ + 1), 4), "]")
fig, ax = plt.subplots(figsize=(7, 4)); ax.hist(covs, bins=30, density=True, color="#2a78d6", alpha=0.65)
xs = np.linspace(covs.min(), covs.max(), 300); ax.plot(xs, beta_.pdf(xs, a_, b_), color="#eb6834", lw=2); ax.axvline(1 - alpha, color="#898781", ls="--", lw=1)
ax.text(1 - alpha + 0.002, 1.5, "90% target", color="#898781", fontsize=9, bbox=dict(facecolor="white", edgecolor="none", pad=1.5)); ax.text(xs[0], 18, "theoretical Beta\ndistribution", color="#eb6834", fontsize=9)
ax.set_xlabel("coverage on the test set (one value per split)"); ax.set_ylabel("density"); ax.set_title("The coverage fluctuates, but around 90%")
plt.tight_layout(); plt.savefig("figures/ch05-conformal-coverage.png", dpi=200, bbox_inches="tight"); plt.close()
```
<!--output-->
```text
simulation: mean coverage 0.9003 standard deviation 0.0177 min 0.8411 max 0.9447 | theory Beta( 271 , 30 ): mean 0.9003 standard deviation 0.0172 | guaranteed bounds: [ 0.9 , 0.9033 ]
```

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

```python hide
# --- conformal regression: spend over 6 months
yr = c["spend_6m"]; ytr_r, ycal_r, yte_r = yr.loc[Xtr.index].to_numpy(), yr.loc[Xca.index].to_numpy(), yr.loc[Xte.index].to_numpy()
reg5 = HistGradientBoostingRegressor(max_iter=150, random_state=0).fit(Xtr, ytr_r)
res_cal = np.abs(ycal_r - reg5.predict(Xca)); nr = len(res_cal)
q_r = q_conf(res_cal, alpha)
mu_te = reg5.predict(Xte); lo, hi = np.maximum(mu_te - q_r, 0), mu_te + q_r
ok = (yte_r >= lo) & (yte_r <= hi)
tert = pd.qcut(mu_te, 3, labels=["low forecast", "medium forecast", "high forecast"])
print("absolute interval: half-width", round(q_r, 2), "| coverage", round(float(ok.mean()), 4), "| mean width", round(float((hi - lo).mean()), 2))
print("coverage by tertile of the forecast:", {t: round(float(ok[(tert == t)].mean()), 3) for t in tert.categories}, "| zeros:", round(float(ok[yte_r == 0].mean()), 3), "| spends > 0:", round(float(ok[yte_r > 0].mean()), 3))
# --- CQR: conformalized quantile regression
gl = HistGradientBoostingRegressor(loss="quantile", quantile=alpha / 2, max_iter=150, random_state=0).fit(Xtr, ytr_r)
gh = HistGradientBoostingRegressor(loss="quantile", quantile=1 - alpha / 2, max_iter=150, random_state=0).fit(Xtr, ytr_r)
lo_c, hi_c = gl.predict(Xca), gh.predict(Xca)
E = np.maximum(lo_c - ycal_r, ycal_r - hi_c); q_c = q_conf(E, alpha)
lo2, hi2 = np.maximum(gl.predict(Xte) - q_c, 0), gh.predict(Xte) + q_c; ok2 = (yte_r >= lo2) & (yte_r <= hi2)
print("CQR: correction", round(q_c, 4), "| coverage", round(float(ok2.mean()), 4), "| mean width", round(float((hi2 - lo2).mean()), 2))
print("coverage by tertile:", {t: round(float(ok2[(tert == t)].mean()), 3) for t in tert.categories}, "| zeros:", round(float(ok2[yte_r == 0].mean()), 3), "| > 0:", round(float(ok2[yte_r > 0].mean()), 3),
      "| width by tertile:", {t: round(float((hi2 - lo2)[(tert == t)].mean()), 1) for t in tert.categories})
fig, ax = plt.subplots(1, 2, figsize=(10.5, 4.2)); o = np.argsort(mu_te)[::24]
for a, (l_, h_, tt) in zip(ax, [(lo, hi, "Constant-width intervals"), (lo2, hi2, "Conformalized quantile regression (CQR)")]):
    a.fill_between(np.arange(len(o)), l_[o], h_[o], color="#2a78d6", alpha=0.25); a.plot(np.arange(len(o)), mu_te[o], color="#2a78d6", lw=1.2); a.plot(np.arange(len(o)), yte_r[o], ".", color="#eb6834", ms=5)
    a.set_title(tt, fontsize=10); a.set_xlabel("customers sorted by predicted spend"); a.set_ylabel("spend over 6 months ($)"); a.set_ylim(-5, 400)
plt.tight_layout(); plt.savefig("figures/ch05-conformal-regression.png", dpi=200, bbox_inches="tight"); plt.close()
```
<!--output-->
```text
absolute interval: half-width 142.44 | coverage 0.9096 | mean width 210.1
coverage by tertile of the forecast: {'low forecast': 0.994, 'medium forecast': 0.975, 'high forecast': 0.76} | zeros: 0.935 | spends > 0: 0.895
CQR: correction 0.0 | coverage 0.9104 | mean width 185.35
coverage by tertile: {'low forecast': 0.922, 'medium forecast': 0.916, 'high forecast': 0.892} | zeros: 1.0 | > 0: 0.86 | width by tertile: {'low forecast': 74.1, 'medium forecast': 138.1, 'high forecast': 343.9}
```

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
