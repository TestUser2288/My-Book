## ➕ 4.7 Model monitoring and drift detection

*Supplementary section: it extends 4.3 (monitoring) by quantifying drift and deciding what to do about it.*

A model is trained on the **past** and applied to the **future**; it only stays right as long as the future resembles the past. **Drift** is any change that breaks this resemblance. Section 4.3 showed that we detect it late through the labels, and earlier, but imperfectly, through the inputs and the scores. Here we will distinguish its forms, build two measuring tools (the PSI and the Kolmogorov-Smirnov test), simulate a month in production, and see what to conclude from it.

### Three forms of drift

A churn model learns, roughly speaking, a relationship between features $x$ (recency, satisfaction, number of orders...) and a label $y$ (churns or not). The whole dataset comes down to the joint distribution, which factors in two ways:
$$
P(x, y) \;=\; P(y \mid x)\, P(x) \;=\; P(x \mid y)\, P(y).
$$
The first factorization points to two places where the world can change, and the second to a third one.

| Form | What changes | Example in the shop | Visible without labels? | Effect on the model |
|---|---|---|---|---|
| **Feature drift** (*covariate shift*) | $P(x)$: the customers are no longer the same | arrival of customers attracted by promotions | **yes** (the inputs change) | often moderate, if $P(y \mid x)$ remains true; strong if we leave the region covered in training |
| **Label drift** (*label shift*) | $P(y)$: the churn rate changes | a competitor opens, churn goes from 14% to 20% | partly (the scores rise) | calibration distorted, ranking sometimes preserved |
| **Concept drift** | $P(y \mid x)$: **the relationship** changes | a retention campaign keeps the customers the model flags; a change of returns policy | **no** | the model becomes wrong, without the inputs moving |

The last one is the most dangerous and the most subtle: it happens in particular **when the model is used to act**. If the shop contacts the customers with a high score, and the contact works, these customers do not churn in the end: **the model has changed the world it predicts**, and the relationship that its training data described no longer exists. We simulate this below.

### Measuring a change in distribution: the PSI

The **population stability index** (PSI) compares the distribution of a feature in the reference population (the training one) with that of a recent period. We first cut the range of the feature into $k$ **bins** (usually the 10 deciles of the reference), so that each holds 10% of the reference. If $p_i$ is the share of the reference in bin $i$ and $q_i$ that of the recent period, the PSI is
$$
\text{PSI} \;=\; \sum_{i=1}^{k} (q_i - p_i)\,\ln\frac{q_i}{p_i}.
$$
This formula is not arbitrary: it is the sum of the two **Kullback-Leibler divergences**, one in each direction, because
$$
\underbrace{\sum_i q_i \ln\frac{q_i}{p_i}}_{\mathrm{KL}(q \,\|\, p)} + \underbrace{\sum_i p_i \ln\frac{p_i}{q_i}}_{\mathrm{KL}(p \,\|\, q)} \;=\; \sum_i (q_i - p_i)\ln\frac{q_i}{p_i}.
$$
The PSI is therefore **symmetric**, zero if the two distributions are identical and positive otherwise, and each term $(q_i - p_i)\ln(q_i/p_i)$ is itself nonnegative (the two factors have the same sign), which lets us see **which bin** contributes the most. An example by hand, with three bins: the reference has shares $(0.5,\ 0.3,\ 0.2)$ and the recent period $(0.3,\ 0.3,\ 0.4)$.

```python hide
p_ref, q_new = np.array([0.5, 0.3, 0.2]), np.array([0.3, 0.3, 0.4])
terms = (q_new - p_ref) * np.log(q_new / p_ref)
NUM("t1", round(terms[0], 4)); NUM("t2", round(terms[1], 4)); NUM("t3", round(terms[2], 4)); NUM("psi_hand", round(terms.sum(), 4))
kl_qp, kl_pq = (q_new * np.log(q_new / p_ref)).sum(), (p_ref * np.log(p_ref / q_new)).sum()
assert abs(kl_qp + kl_pq - terms.sum()) < 1e-12
```
<!--output-->
```text
NUM t1 0.1022
NUM t2 0.0
NUM t3 0.1386
NUM psi_hand 0.2408
```

The three terms are $(0.3-0.5)\ln(0.3/0.5) = 0.1022$, $0$ (the middle bin has not moved) and $(0.4-0.2)\ln(0.4/0.2) = 0.1386$, for a PSI of **0.2408**. The usual conventions (inherited from credit scoring, and to be taken as **rules of thumb** rather than laws) read: PSI below 0.1: stable; between 0.1 and 0.25: moderate change, worth a look; above 0.25: major change. Two precautions: the PSI depends on the **binning** (10 bins or 20) and it is noisy on small samples; and a feature that changes a lot but **carries little weight** in the model matters less than an important feature that changes a little.

### Testing a change in distribution: Kolmogorov-Smirnov

The two-sample **Kolmogorov-Smirnov test** (Volume I) compares two **empirical cumulative distribution functions** $F_{\text{ref}}$ and $F_{\text{new}}$. Its statistic is the largest vertical gap between them:
$$
D = \sup_x \bigl| F_{\text{ref}}(x) - F_{\text{new}}(x) \bigr|.
$$
To compute it, it is enough to look at the gaps at the points of the pooled sample.

```python
def ks_stat(a, b):
    pooled = np.sort(np.concatenate([a, b]))
    Fa = np.searchsorted(np.sort(a), pooled, side="right") / len(a)
    Fb = np.searchsorted(np.sort(b), pooled, side="right") / len(b)
    return np.abs(Fa - Fb).max()
```

```python hide
from scipy import stats
rng = np.random.default_rng(3)
a_ks, b_ks = rng.normal(0, 1, 800), rng.normal(0.3, 1, 800)
D_hand, D_scipy = ks_stat(a_ks, b_ks), stats.ks_2samp(a_ks, b_ks).statistic
NUM("D_hand", round(D_hand, 4)); NUM("p_hand", f"{stats.ks_2samp(a_ks, b_ks).pvalue:.1e}")
assert abs(D_hand - D_scipy) < 1e-12
```
<!--output-->
```text
NUM D_hand 0.1612
NUM p_hand 1.7e-09
```

On two samples of 800 values, with expected values 0 and 0.3 (standard deviation 1), our function gives $D = 0.1612$, exactly the value returned by `scipy.stats.ks_2samp`; the distribution of $D$ under the hypothesis "same distributions" gives the p-value. The p-value says whether the gap is **statistically distinguishable from chance**, not whether it is **important**. The contrast is clear when the sample grows: a tiny shift (0.05 standard deviation) always ends up being "significant", while the PSI remains negligible:

```python hide
rng = np.random.default_rng(3)
fmt_p = lambda p: f"{p:.2f}" if p >= 0.001 else f"{p:.0e}"
rows = []
for n in (500, 5000, 50000):
    a_, b_ = rng.normal(0, 1, n), rng.normal(0.05, 1, n)
    rows.append((n, stats.ks_2samp(a_, b_).pvalue, psi(a_, b_)))
    NUM(f"ks_p_{n}", fmt_p(rows[-1][1])); NUM(f"ks_psi_{n}", round(rows[-1][2], 4))
tab_ks = pd.DataFrame({"size of each sample": [l[0] for l in rows], "KS p-value": [fmt_p(l[1]) for l in rows], "PSI": [round(l[2], 4) for l in rows]})
assert rows[2][1] < 0.05 and rows[2][2] < 0.01
```
<!--output-->
```text
NUM ks_p_500 0.96
NUM ks_psi_500 0.0277
NUM ks_p_5000 0.12
NUM ks_psi_5000 0.0032
NUM ks_p_50000 7e-06
NUM ks_psi_50000 0.0015
```

```python hide-code
print(tab_ks.to_string(index=False))
```
<!--output-->
```text
 size of each sample KS p-value    PSI
                 500       0.96 0.0277
                5000       0.12 0.0032
               50000      7e-06 0.0015
```

With 500 values per sample, the test sees nothing (p = 0.96); with 50,000, it rejects equality ($p \approx 7\times10^{-6}$) for a PSI of 0.0015, well below any threshold of concern. **So in production we look at the size of the change (PSI, difference in means), and we keep the test for small samples**, where it prevents us from reacting to noise.

### A simulated month in production

Let us go back to the version 2 model and simulate four weeks of 800 customers drawn from the production pool, in two scenarios, with a drift that grows stronger from one week to the next:

- **feature drift**: the population changes (more customers who are sensitive to promotions, fewer satisfied customers), the relationship between features and churn stays the same;
- **concept drift**: the population is identical, but a retention campaign keeps a growing share of the customers **the model flags** (score of at least 0.30): they do not churn in the end.

For each week, we measure the PSI of two features against the training data, the p-value of the KS test on the share of purchases on promotion, the precision expected without labels (4.3), and, once the labels have arrived, the real precision and the AUC.

```python hide
def track_weeks(scenario):
    rows = []
    for k in range(1, 5):
        Xw, yw = week(d, v2, k, scenario)
        p = v2.predict_proba(Xw)[:, 1]; flag = p >= 0.30
        rows.append({"week": k, "PSI promo": psi(Xtr["promo_share"], Xw["promo_share"]),
                     "PSI satisf.": psi(Xtr["average_satisfaction"], Xw["average_satisfaction"]),
                     "KS p (promo)": f"{stats.ks_2samp(Xtr['promo_share'].dropna(), Xw['promo_share'].dropna()).pvalue:.0e}",
                     "expected prec.": p[flag].mean(), "real prec.": yw[flag].mean(), "AUC": roc_auc_score(yw, p)})
    return pd.DataFrame(rows)
month = {s: track_weeks(s) for s in ("covariate", "concept")}
cov, con = month["covariate"], month["concept"]
for k in range(4):
    NUM(f"cov_psi{k + 1}", round(cov.loc[k, "PSI promo"], 2)); NUM(f"cov_auc{k + 1}", round(cov.loc[k, "AUC"], 3))
    NUM(f"con_psi{k + 1}", round(con.loc[k, "PSI promo"], 2)); NUM(f"con_auc{k + 1}", round(con.loc[k, "AUC"], 3))
NUM("con_exp4", round(100 * con.loc[3, "expected prec."])); NUM("con_real4", round(100 * con.loc[3, "real prec."]))
assert cov.loc[3, "PSI promo"] > 0.1 > con.loc[3, "PSI promo"] and cov["AUC"].min() > 0.85 and con.loc[3, "AUC"] < cov.loc[3, "AUC"] - 0.05
```
<!--output-->
```text
NUM cov_psi1 0.02
NUM cov_auc1 0.876
NUM con_psi1 0.02
NUM con_auc1 0.876
NUM cov_psi2 0.11
NUM cov_auc2 0.859
NUM con_psi2 0.02
NUM con_auc2 0.847
NUM cov_psi3 0.35
NUM cov_auc3 0.869
NUM con_psi3 0.01
NUM con_auc3 0.808
NUM cov_psi4 0.79
NUM cov_auc4 0.857
NUM con_psi4 0.0
NUM con_auc4 0.776
NUM con_exp4 63
NUM con_real4 10
```

**Feature** drift (the population changes):

```python hide-code
print(cov.round(3).to_string(index=False))
```
<!--output-->
```text
 week  PSI promo  PSI satisf. KS p (promo)  expected prec.  real prec.   AUC
    1      0.015        0.014        9e-02           0.618       0.655 0.876
    2      0.106        0.074        1e-12           0.609       0.553 0.859
    3      0.345        0.384        4e-45           0.635       0.571 0.869
    4      0.795        0.713       7e-103           0.637       0.552 0.857
```

**Concept** drift (the population is the same, the relationship changes):

```python hide-code
print(con.round(3).to_string(index=False))
```
<!--output-->
```text
 week  PSI promo  PSI satisf. KS p (promo)  expected prec.  real prec.   AUC
    1      0.015        0.014        9e-02           0.618       0.655 0.876
    2      0.023        0.008        8e-01           0.655       0.467 0.847
    3      0.008        0.007        5e-01           0.647       0.269 0.808
    4      0.002        0.006        9e-01           0.633       0.100 0.776
```

The two scenarios tell **opposite stories**.

- When the **population changes**, the PSI of the promotion share climbs from 0.02 to 0.79 in four weeks: the alarm is unmistakable. But **the AUC hardly moves** (0.876, then 0.857): the model has learned a relationship that remains true, and it applies it to different customers. The drift is real but **without serious consequence**; there is no need to rush into retraining, the main thing is to keep watching.
- When the **concept changes**, the PSI stays below 0.03: **no alarm on the inputs**. The estimate without labels still announces a precision of about 63%, while the real precision of week 4 is 10% and the AUC falls from 0.876 to 0.776. This is the blind spot of input monitoring: **the most costly drift is precisely the one it does not see**.

```python hide
fig, axes = plt.subplots(1, 3, figsize=(12.4, 3.9))
wk = np.arange(1, 5)
a, b, c = axes
a.plot(wk, cov["PSI promo"], "o-", color=ORANGE, lw=2, label="feature drift")
a.plot(wk, con["PSI promo"], "s-", color=BLUE, lw=2, label="concept drift")
a.axhline(0.1, color=MUTED, ls="--", lw=1); a.axhline(0.25, color=RED, ls="--", lw=1)
a.text(1.05, 0.105, "0.1", fontsize=8, color=MUTED); a.text(1.05, 0.255, "0.25", fontsize=8, color=RED)
a.set_xticks(wk); a.set_xlabel("week"); a.set_ylabel("PSI (share of purchases on promotion)"); a.legend(fontsize=8); a.set_title("What the inputs see", fontsize=10)
b.plot(wk, cov["AUC"], "o-", color=ORANGE, lw=2); b.plot(wk, con["AUC"], "s-", color=BLUE, lw=2)
b.set_xticks(wk); b.set_xlabel("week"); b.set_ylabel("AUC (once the labels have arrived)"); b.set_ylim(0.7, 0.95); b.set_title("What happens to the model", fontsize=10)
Xw4, _ = week(d, v2, 4, "covariate")
bins = np.linspace(0, 1, 21)
c.hist(Xtr["promo_share"].dropna(), bins, density=True, alpha=0.55, color=MUTED, label="training")
c.hist(Xw4["promo_share"].dropna(), bins, density=True, alpha=0.55, color=ORANGE, label="week 4")
c.set_xlabel("share of purchases on promotion"); c.set_ylabel("density"); c.legend(fontsize=8); c.set_title("Feature drift: the distribution", fontsize=10)
fig.tight_layout(); style.save(fig, "ch04-drift.png")
```
<!--output-->
```text
figure: ch04-drift.png
```

![Left: PSI of the share of purchases on promotion over four weeks for the two scenarios, with the conventional thresholds of 0.1 and 0.25. Center: AUC measured once the labels have arrived. Right: distribution of this feature in training and in week 4 of the feature drift scenario.](figures/ch04-drift.png)

> 💡 **Intuition.** The inputs answer the question "**have the customers changed?**", the labels the question "**is the model wrong?**". The two questions are independent: the answers can be yes/no, no/yes, yes/yes or no/no. Hence the rule: we monitor **both**, and we only trigger a costly action on the second, or on the first **together with** a sign of impact (estimate without labels, important feature).

### What to do about a confirmed drift?

Observing the drift is only half of the work. Before retraining, we **diagnose**: is it an upstream **bug** (a unit that changed, as in 4.1)? In that case we fix the source; we do not retrain on wrong data. Is it a **real change**? Only then do we choose a retraining policy:

| Policy | Principle | Strengths | Limits |
|---|---|---|---|
| **Scheduled** | retrain every month / quarter | simple, predictable | wasteful if nothing has changed; too slow if there is a sudden break |
| **Triggered** | when the measured or estimated performance falls below a threshold, or a major PSI hits an important feature | reacts to what matters | needs good monitoring (4.3) and well-tuned thresholds |
| **Continuous** | the model is updated gradually with each new batch | adapts fast | risk of instability, harder to test |

A retrained model is still a **new model**: it goes back through the quality gate of 4.6 and through a gradual deployment (4.2). Let us test this on the concept drift scenario: the frozen model (trained on the original data) is compared with two versions retrained with the labels that **arrived in the meantime** (weeks 2 and 3), all evaluated on week 4, then on customers that none of them has ever seen.

```python hide
Xs, ys, seen = [], [], np.zeros(len(Xpool), dtype=bool)
for k in (2, 3):
    Xw, yw = week(d, v2, k, "concept"); Xs.append(Xw); ys.append(yw)
def drawn(k):                                                       # the customers drawn by week(..., k, "concept")
    idx = np.random.default_rng(100 + k).choice(len(Xpool), 800, p=np.full(len(Xpool), 1 / len(Xpool)))
    assert week(d, v2, k, "concept")[0].equals(Xpool.iloc[idx].reset_index(drop=True))
    return idx
seen[np.concatenate([drawn(2), drawn(3)])] = True
X4, y4 = week(d, v2, 4, "concept")
d_plus = dict(d, Xtr=pd.concat([d["Xtr"]] + Xs), ytr=pd.Series(np.concatenate([d["ytr"].to_numpy()] + ys)))
d_only = dict(d, Xtr=pd.concat(Xs).reset_index(drop=True), ytr=pd.Series(np.concatenate(ys)))
v2_plus, v2_only = model_v2(d_plus), model_v2(d_only)
models = (v2, v2_plus, v2_only)
auc_frozen, auc_plus, auc_only = (roc_auc_score(y4, m.predict_proba(X4)[:, 1]) for m in models)
# honest evaluation: pool customers absent from weeks 2 and 3, same campaign as in week 4 (average over 200 draws)
s_new, y_new = [m.predict_proba(Xpool[~seen])[:, 1] for m in models], d["ypool"][~seen]
flag_old = s_new[0] >= 0.30
aucs = []
for g in range(200):
    y_c = y_new.copy(); y_c[flag_old & (np.random.default_rng(g).random(len(y_c)) < 0.75)] = 0
    aucs.append([roc_auc_score(y_c, s) for s in s_new])
new_frozen, new_plus, new_only = np.mean(aucs, axis=0)
score_old, score_plus, score_only = (s[flag_old].mean() for s in s_new)
NUM("auc_frozen", round(auc_frozen, 3)); NUM("auc_plus", round(auc_plus, 3)); NUM("auc_only", round(auc_only, 3))
NUM("n_already_seen", int(seen[drawn(4)].sum())); NUM("n_new", int((~seen).sum()))
NUM("new_frozen", round(new_frozen, 3)); NUM("new_plus", round(new_plus, 3)); NUM("new_only", round(new_only, 3))
NUM("score_old", round(100 * score_old)); NUM("score_plus", round(100 * score_plus)); NUM("score_only", round(100 * score_only))
assert auc_plus > auc_frozen and auc_only > auc_frozen and new_only < new_frozen < new_plus < new_frozen + 0.03 and score_only < 0.30 < score_plus < score_old
tab_retrain = pd.DataFrame({"model": ["frozen (original data)", "retrained: original + weeks 2-3", "retrained: weeks 2-3 only"],
                            "AUC week 4": [auc_frozen, auc_plus, auc_only], "AUC customers never seen": [new_frozen, new_plus, new_only]})
```
<!--output-->
```text
NUM auc_frozen 0.776
NUM auc_plus 0.891
NUM auc_only 0.909
NUM n_already_seen 389
NUM n_new 1248
NUM new_frozen 0.768
NUM new_plus 0.782
NUM new_only 0.745
NUM score_old 59
NUM score_plus 52
NUM score_only 23
```

```python hide-code
print(tab_retrain.round(3).to_string(index=False))
```
<!--output-->
```text
                          model  AUC week 4  AUC customers never seen
         frozen (original data)       0.776                     0.768
retrained: original + weeks 2-3       0.891                     0.782
      retrained: weeks 2-3 only       0.909                     0.745
```

At first sight, retraining brings the AUC back up from 0.776 to 0.891 (or 0.909 with the recent weeks alone). **This success is an illusion**, and once again it is data leakage: the four weeks are drawn from the same pool, and 389 of the 800 rows of week 4 concern customers who were **already there, with their labels, in weeks 2 and 3**. The retrained models have memorized them. The last column repeats the measurement on the 1,248 customers of the pool that they have never seen, put through the same campaign (average over 200 draws): the gain melts to almost nothing (from 0.768 to 0.782), and the model trained on the recent weeks alone, with 1,600 rows, does **no better** than the old one (0.745 here; when the experiment is repeated on 30 other draws, the two come out about level). In production, where the same customers come back from one week to the next, we therefore always evaluate a retrained model on customers it has not seen.

**There is a second reason to be wary.** The labels of these weeks are the ones that **the retention campaign has changed**: the customers the old model flagged were kept, and so labeled "did not churn". The new model learns to recognize this pattern: among the never-seen customers whom the old model flagged, the mean score goes from 59% to 52% with the original data plus the recent weeks, and to 23% with the recent weeks alone, below the 30% threshold that triggers the retention offer. The more weight the recent data carry, the more the model predicts **what happened after the campaign**, and not **who would be likely to leave without a campaign**. Used to target retention, it would stop pointing out the very customers we want to keep: this is a **feedback loop**.

> ⚠️ **Pitfall.** When the model triggers an action that changes the outcome, the labels collected afterwards no longer measure the original risk. The classic remedy is to **set aside at random a small control group** (5%, for example) that never receives the action, and to use only that group to measure the real performance and to retrain. This is the causal reasoning of Volume II, chapter 7: we are after the effect of the offer, and not just the prediction of the observed outcome.

> 🧭 **In practice.** Complete monitoring comes down to four elements: **tracking the inputs** (PSI on the important features, tuned thresholds), **tracking the scores** (distribution, estimate without labels), **tracking the labels** when they arrive (with a control group if the model acts), and a **written decision process** (who is alerted, who diagnoses, who decides to retrain, with which gates).

> 📒 **Practice.** The workbook has you simulate a month in production while measuring PSI, KS and AUC (application 4.8), compute a PSI by hand and show that it splits into two Kullback-Leibler divergences (exercise 4.10), and write a retraining policy with a control group (exercises 4.11 and 4.12).
