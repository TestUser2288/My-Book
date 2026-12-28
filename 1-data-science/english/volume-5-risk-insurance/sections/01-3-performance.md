## 1.3 Performance measures: Gini, KS, ROC

A score is judged on four separate questions that are too often confused: **does it rank well** (discrimination: AUC, Gini, KS), **does it announce the right probabilities** (calibration), **does it stay good when the customers change** (stability), and **with what uncertainty** do we know these measures? This section gives each question its tool, with the proofs that let you reread them, then takes a detour through a **real** dataset, so that we do not believe everything always goes as in our simulated data.

### 1.3.1 The ROC curve and the AUC

For a risk threshold $c$, an application is "flagged" if its risk score exceeds $c$. Two rates describe the rule:

- the **true positive rate** (TPR, the *sensitivity*): the share of the **bads** that are flagged;
- the **false positive rate** (FPR): the share of the **goods** that are wrongly flagged.

The **ROC** curve (*receiver operating characteristic*) plots the TPR against the FPR as the threshold runs through all its values. A random score gives the diagonal; a perfect score, a right angle at the top left. The **AUC**, the area under the curve, has a direct probabilistic interpretation that is easier to remember than the area:

$$\text{AUC}=P(S_{\text{bad}}>S_{\text{good}})+\tfrac12\,P(S_{\text{bad}}=S_{\text{good}}),$$

it is the probability that a **bad** drawn at random has a **higher** risk score than a **good** drawn at random. Let us compute it by hand on six applications: three bads (risk scores 0.9, 0.6, 0.4) and three goods (0.7, 0.3, 0.2). There are $3\times3=9$ pairs (one bad, one good); let us count those where the bad has the higher score:

| bad | against 0.7 | against 0.3 | against 0.2 | pairs won |
|---|---|---|---|---|
| 0.9 | yes | yes | yes | 3 |
| 0.6 | no | yes | yes | 2 |
| 0.4 | no | yes | yes | 2 |

Seven pairs out of nine: $\text{AUC}=7/9\approx0.778$.

### 1.3.2 The Gini and the CAP curve

Risk professionals often prefer the **Gini** (or *accuracy ratio*): $\text{Gini}=2\,\text{AUC}-1$. It is 0 for a random score and 1 for a perfect one. In the example, $2\times\frac79-1=\frac59\approx0.556$. Where does this formula come from? From another curve, the **CAP** (*cumulative accuracy profile*), which sorts the applications from the riskiest to the least risky and plots, against the share of the population examined, the share of the bads **captured**.

> 📐 **Proof: Gini = 2·AUC − 1.** Let $\pi$ be the proportion of bads in the population. When we examine the applications whose score exceeds a threshold, the share of the population examined is $x=\pi\,\text{TPR}+(1-\pi)\,\text{FPR}$ and the share of the bads captured is $y=\text{TPR}$. The area under the CAP is therefore
> $$A_{\text{CAP}}=\int \text{TPR}\;d\bigl[\pi\,\text{TPR}+(1-\pi)\,\text{FPR}\bigr]=\pi\int \text{TPR}\,d\text{TPR}+(1-\pi)\int\text{TPR}\,d\text{FPR}=\frac\pi2+(1-\pi)\,\text{AUC}.$$
> The random score has an area of $\frac12$; the perfect score captures all the bads within the first $\pi$ of the population, an area of $1-\frac\pi2$. The **accuracy ratio** is the ratio of two areas: the one between the score under study and the random score, and the one between the perfect score and the random score:
> $$\text{AR}=\frac{A_{\text{CAP}}-\frac12}{(1-\frac\pi2)-\frac12}=\frac{\frac\pi2+(1-\pi)\text{AUC}-\frac12}{\frac{1-\pi}{2}}=\frac{(1-\pi)(\text{AUC}-\frac12)}{\frac{1-\pi}{2}}=2\,\text{AUC}-1.$$
> The result **does not depend on $\pi$**: this is what allows us to compare Ginis from one portfolio to another... subject to the precautions of 1.3.9.

On our data, here are the Gini of the scorecard and the two curves:

```python
from sklearn.metrics import roc_auc_score, roc_curve
auc = roc_auc_score(y_te, r_card)                    # r_card: risk = − score
fpr, tpr, _ = roc_curve(y_te, r_card)
print(f"AUC {auc:.3f}   Gini {2 * auc - 1:.3f}   KS {np.max(tpr - fpr):.3f}")
```
<!--output-->
```text
AUC 0.771   Gini 0.542   KS 0.406
```

```python hide
fig, axs = plt.subplots(1, 2, figsize=(9.4, 3.8))
ax = axs[0]
for name, v, col, ls in [("scorecard", r_card, BLUE, "-"), ("raw logistic", p_raw, ORANGE, "--"), ("monotonic boosting", p_gbm, VIOLET, ":")]:
    f_, t_, _ = roc_curve(y_te, v); ax.plot(f_, t_, color=col, lw=1.8, ls=ls, label=f"{name} (AUC {roc_auc_score(y_te, v):.3f})")
ax.plot([0, 1], [0, 1], color=MUTED, lw=1); ax.set_xlabel("false positive rate (goods flagged)"); ax.set_ylabel("true positive rate (bads flagged)")
ax.set_title("ROC curve"); ax.legend(frameon=False, fontsize=8.5, loc="lower right")
ax = axs[1]
o = np.argsort(-r_card); yy = y_te[o]; pi_ = y_te.mean()
x = np.r_[0, np.arange(1, len(yy) + 1) / len(yy)]; yc = np.r_[0, np.cumsum(yy) / yy.sum()]
ax.plot(x, yc, color=BLUE, lw=2, label="scorecard")
ax.plot([0, pi_, 1], [0, 1, 1], color=VIOLET, lw=1.3, ls="--", label="perfect score")
ax.plot([0, 1], [0, 1], color=MUTED, lw=1, label="random score")
for q in (0.1, 0.2):
    k = int(q * len(yy)); ax.plot([q], [yc[k]], "o", color=RED, ms=4.5); ax.annotate(f"riskiest {q:.0%}\n→ {yc[k]:.0%} of the bads", (q, yc[k]), xytext=(q + 0.12, yc[k] - 0.16), fontsize=8.5, color=INK, bbox=dict(facecolor=ax.get_facecolor(), edgecolor="none", pad=1.5), arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
ax.set_xlabel("share of the population examined (riskiest first)"); ax.set_ylabel("share of the bads captured"); ax.set_title("CAP curve"); ax.legend(frameon=False, fontsize=8.5, loc="lower right")
fig.tight_layout(); fig.savefig("figures/ch01-roc-cap.png", dpi=200, bbox_inches="tight"); plt.close(fig)
c10 = float(yc[int(0.1 * len(yy))]); c20 = float(yc[int(0.2 * len(yy))])
print("NUM cap10", round(c10, 3)); print("NUM cap20", round(c20, 3))
print("NUM auc_main", round(float(auc), 4)); print("NUM gini_main", round(float(2 * auc - 1), 4)); print("NUM ks_main", round(float(np.max(tpr - fpr)), 4))
```
<!--output-->
```text
NUM cap10 0.384
NUM cap20 0.571
NUM auc_main 0.7712
NUM gini_main 0.5425
NUM ks_main 0.4058
```

![Left, ROC curves of the three candidates on the test set; right, CAP curve of the scorecard: examining the riskiest 10% of applications captures far more than 10% of the bads.](figures/ch01-roc-cap.png)

The CAP curve can be read without an equation: by examining the 10% of applications that the scorecard considers riskiest, we capture **38% of the bads** (a random score would capture 10%); with 20% of the applications, 57%. The three ROC curves are **almost indistinguishable**: in terms of discrimination, the three models of section 1.2 are at a similar level.

### 1.3.3 The KS: the largest gap between goods and bads

The **Kolmogorov–Smirnov** statistic measures the largest vertical distance between the cumulative distribution functions of the scores of the goods and the bads:

$$\text{KS}=\max_c\,\bigl|F_{\text{bad}}(c)-F_{\text{good}}(c)\bigr|=\max_c\,\bigl(\text{TPR}(c)-\text{FPR}(c)\bigr).$$

It is the largest difference that a single threshold can make between the share of bads and the share of goods caught. The point where it is reached is a **natural cutoff** when we have no information on costs. The KS is widely read in banking, because it boils down to one number and one threshold.

```python hide
fig, axs = plt.subplots(1, 2, figsize=(9.4, 3.5))
ax = axs[0]
edges_h = np.linspace(470, 660, 40)
ax.hist(s_te[y_te == 0], bins=edges_h, density=True, color=BLUE, alpha=0.6, label="goods")
ax.hist(s_te[y_te == 1], bins=edges_h, density=True, color=RED, alpha=0.6, label="bads")
ax.set_xlabel("score (points)"); ax.set_ylabel("density"); ax.set_title("Distributions of the score"); ax.legend(frameon=False, fontsize=9)
ax = axs[1]
g_ = np.sort(s_te[y_te == 0]); m_ = np.sort(s_te[y_te == 1]); grid = np.linspace(470, 660, 400)
Fg = np.searchsorted(g_, grid) / len(g_); Fm = np.searchsorted(m_, grid) / len(m_)
k = int(np.argmax(np.abs(Fm - Fg)))
ax.plot(grid, Fg, color=BLUE, lw=1.8, label="goods"); ax.plot(grid, Fm, color=RED, lw=1.8, label="bads")
ax.plot([grid[k]] * 2, [Fg[k], Fm[k]], color=INK, lw=1.6)
ax.annotate(f"KS = {T.ks(y_te, -s_te):.2f}\nat score {grid[k]:.0f}", (grid[k], (Fg[k] + Fm[k]) / 2), xytext=(grid[k] + 18, 0.30), fontsize=9, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
ax.set_xlabel("score (points)"); ax.set_ylabel("cumulative share"); ax.set_title("Cumulative distribution functions and KS"); ax.legend(frameon=False, fontsize=9, loc="upper left")
fig.tight_layout(); fig.savefig("figures/ch01-ks.png", dpi=200, bbox_inches="tight"); plt.close(fig)
print("NUM ks_score", round(float(grid[k]), 0))
```
<!--output-->
```text
NUM ks_score 567.0
```

![Distributions of the score of the goods and the bads (left) and their cumulative distribution functions (right): the KS is the largest vertical gap.](figures/ch01-ks.png)

### 1.3.4 From the score to the acceptance policy

A ranking measure does not say **where to cut**. The acceptance policy can be read in a table of trade-offs: at each cutoff, what share of applications do we accept, what default rate do we pay among the accepted, and what rate would the declined have had?

```python hide-code
tab = []
for cutoff in (540, 560, 580, 600):
    ok = s_te >= cutoff
    tab.append((cutoff, ok.mean(), y_te[ok].mean(), y_te[~ok].mean()))
tab = pd.DataFrame(tab, columns=["cutoff", "share accepted", "default, accepted", "default, declined"]).round(4)
print(tab.to_string(index=False))
```
<!--output-->
```text
 cutoff  share accepted  default, accepted  default, declined
    540          0.9116             0.0417             0.2451
    560          0.7828             0.0312             0.1623
    580          0.5392             0.0202             0.1058
    600          0.2431             0.0154             0.0739
```

```python hide
for i, r in tab.iterrows():
    print("NUM cut", int(r["cutoff"]), r["share accepted"], r["default, accepted"], r["default, declined"])
```
<!--output-->
```text
NUM cut 540 0.9116 0.0417 0.2451
NUM cut 560 0.7828 0.0312 0.1623
NUM cut 580 0.5392 0.0202 0.1058
NUM cut 600 0.2431 0.0154 0.0739
```

A cutoff of 560 points accepts 78% of applications for a default rate of 3.1% among the accepted (against 6.0% without a score) and declines applications that would have had 16% defaults. Going up to 600 points brings the default rate of the accepted down to 1.5%, at the price of **declining three quarters** of the customers. The right cutoff is not a statistical matter: it depends on the **cost of a default** (the loss on the exposure, section 1.5) and on the **gain from a good customer** (the interest), hence on the bank's margin. The AUC does not choose the cutoff; it only says whether the curve of this trade-off is good.

### 1.3.5 The uncertainty of the measure

```python hide
bi = T.bootstrap_auc(y_te, r_card, 500, 0)
print("NUM boot_lo", round(float(bi[0]), 3)); print("NUM boot_hi", round(float(bi[1]), 3)); print("NUM n_bads_te", int(y_te.sum()))
```
<!--output-->
```text
NUM boot_lo 0.752
NUM boot_hi 0.791
NUM n_bads_te 716
```

An AUC is an **estimate** based on 12,000 loans, 716 of them bad (Volume III, section 5.1: it is the number of bads that counts). What is its margin of error? A **bootstrap** (Volume III, section 1.4) resamples the test rows with replacement and recomputes the AUC: the 95% interval for the scorecard is **[0.752, 0.791]**. The uncertainty is almost **two points of AUC** on each side, whereas the gaps between the models of section 1.2 are one point. This is why we compare two models with an **interval of the difference** on **paired** resamples (the same rows for both models), narrower than each interval taken separately.

⚠️ There are three separate sources of uncertainty: the **test sample** (what the bootstrap measures), the **development sample** (another sample would give another scorecard; we measure this by redoing the whole process on resamples of the development set) and the future **drift** of the population. Only the first is easy to quantify, which explains why real-world performance is generally lower than on the test set.

### 1.3.6 Stability: the population changes

A scorecard is used for years. The customers, meanwhile, change: the bank expands toward young people, the economy worsens, a campaign attracts another profile. The **PSI** (*population stability index*, Volume IV, section 4.7) compares the distribution of a feature, or of the score, between the development population and the current population:

$$\text{PSI}=\sum_{j}(p_j^{\text{current}}-p_j^{\text{dev.}})\,\ln\frac{p_j^{\text{current}}}{p_j^{\text{dev.}}}.$$

Common practice sets **benchmarks**: below 0.10, the population is stable; between 0.10 and 0.25, a change to examine; above that, a major change. These are conventions, not laws.

Let us simulate an influx of young borrowers and heavily indebted applications: we draw 6,000 loans from the **test set**, with a higher probability when the customer is under 30 or has a debt ratio above 40%.

```python hide-code
w = np.exp(1.2 * (te["age"] < 30) + 0.8 * (te["debt_ratio"] > 0.4)); w = w / w.sum()
nv = te.sample(6000, replace=True, weights=w, random_state=3)
s_nv = G.score(nv); y_nv = nv["default_12m"].values
psi_tab = pd.DataFrame({"PSI": [T.psi(s_tr, s_nv, 10), T.psi(tr["age"], nv["age"], 10), T.psi(tr["debt_ratio"], nv["debt_ratio"], 10)]},
                       index=["score", "age", "debt ratio"]).round(3)
print(psi_tab.to_string())
print(f"observed default: {y_nv.mean():.4f}   announced PD: {G.predicted_pd(nv).mean():.4f}   AUC: {T.auc(y_nv, -s_nv):.3f}")
```
<!--output-->
```text
              PSI
score       0.129
age         0.246
debt ratio  0.149
observed default: 0.0893   announced PD: 0.0873   AUC: 0.788
```

```python hide
print("NUM psi_score", psi_tab.loc["score", "PSI"]); print("NUM psi_age", psi_tab.loc["age", "PSI"]); print("NUM psi_dti", psi_tab.loc["debt ratio", "PSI"])
print("NUM nv_def", round(float(y_nv.mean()), 4)); print("NUM nv_pd", round(float(G.predicted_pd(nv).mean()), 4)); print("NUM nv_auc", round(T.auc(y_nv, -s_nv), 4))
```
<!--output-->
```text
NUM psi_score 0.129
NUM psi_age 0.246
NUM psi_dti 0.149
NUM nv_def 0.0893
NUM nv_pd 0.0873
NUM nv_auc 0.7875
```

The PSI of the score exceeds 0.10 and that of age exceeds 0.20: the alarm goes off. And yet the **ranking power holds** (the AUC of 0.788 is at the level of the test set), and the announced probability of default (8.7%) stays close to the observed default rate (8.9%): the scorecard **saw the extra risk coming**, because its features describe the new customers well. What would break the score is a change in the **relationship** between the features and default (the concept drift of Volume IV, section 4.7), which the PSI does not see.

### 1.3.7 Calibration: is the announced probability the right one?

Calibration is checked **risk class by risk class**. Banks group their customers into a few **ratings** (a *master scale*), each with a probability of default attached. Let us cut the test applications into seven ratings by announced PD, and test, for each rating, the hypothesis "the true probability of default is the announced one" with a **binomial test**: under this hypothesis, the number of defaults in a rating with $n$ applications follows a binomial distribution $\mathcal{B}(n,\text{PD})$.

```python hide-code
from scipy.stats import binomtest, chi2
pd_edges = [0, 0.01, 0.02, 0.035, 0.06, 0.10, 0.20, 1.0]
pp = G.predicted_pd(te)
rating = np.digitize(pp, pd_edges[1:-1]) + 1
rows = []
for k in range(1, 8):
    m = rating == k; n_k = int(m.sum()); d_k = int(y_te[m].sum()); p_k = float(pp[m].mean())
    rows.append((k, n_k, p_k, d_k / n_k, binomtest(d_k, n_k, p_k).pvalue))
tn = pd.DataFrame(rows, columns=["rating", "loans", "announced PD", "observed default", "p-value"]).round(4)
print(tn.to_string(index=False))
dd = pd.DataFrame({"p": pp, "y": y_te, "g": pd.qcut(pp, 10, labels=False)}).groupby("g").agg(n=("y", "size"), o=("y", "sum"), e=("p", "sum"))
hl = float((((dd.o - dd.e) ** 2) / (dd.e * (1 - dd.e / dd.n))).sum()); p_hl = float(1 - chi2.cdf(hl, 10))
print(f"Hosmer-Lemeshow (10 groups, 10 degrees of freedom): {hl:.2f}   p-value {p_hl:.3f}")
```
<!--output-->
```text
 rating  loans  announced PD  observed default  p-value
      1    648        0.0077            0.0093   0.6484
      2   2373        0.0152            0.0169   0.5019
      3   2958        0.0269            0.0216   0.0780
      4   2628        0.0458            0.0498   0.3269
      5   1647        0.0766            0.0826   0.3542
      6   1200        0.1367            0.1300   0.5285
      7    546        0.3299            0.3352   0.7850
Hosmer-Lemeshow (10 groups, 10 degrees of freedom): 10.50   p-value 0.398
```

```python hide
print("NUM hl", round(hl, 2)); print("NUM p_hl", round(p_hl, 3)); print("NUM min_p", float(tn["p-value"].min()))
```
<!--output-->
```text
NUM hl 10.5
NUM p_hl 0.398
NUM min_p 0.078
```

The p-values are high (no rating is rejected at the 5% level), and the **Hosmer–Lemeshow** test, which gathers the applications into ten groups and adds up the terms $(O_g-E_g)^2/[E_g(1-E_g/n_g)]$ ($\chi^2$ distribution with 10 degrees of freedom, since the scorecard was not fitted on these applications; we count 8 on the development sample), does not reject calibration either. The scorecard is calibrated **on this sample**. The reach of this test is limited, however, and we are about to see why.

#### The economic cycle ruins the binomial test

The file `macro_default_rates.csv` gives 80 quarters of default rates for a portfolio of 20,000 loans (an assumed number). The average rate is 3.06%. Let us apply the binomial test, quarter by quarter, to the PD "averaged over the cycle":

```python hide
import statsmodels.api as sm
mac = pd.read_csv("data/macro_default_rates.csv")
n_p = 20000; pd_cycle = mac["default_rate"].mean()
rej = np.array([binomtest(int(round(r * n_p)), n_p, pd_cycle).pvalue < 0.05 for r in mac["default_rate"]])
rng_m = np.random.default_rng(0); rho = 0.03; from scipy.stats import norm
rej0 = 0
for _ in range(2000):
    z_ = rng_m.normal(); pc = norm.cdf((norm.ppf(0.03) - np.sqrt(rho) * z_) / np.sqrt(1 - rho))
    rej0 += binomtest(int(rng_m.binomial(n_p, pc)), n_p, 0.03).pvalue < 0.05
test_size = rej0 / 2000
fig, ax = plt.subplots(figsize=(8.6, 3.4))
ax.plot(mac["quarter"], mac["default_rate"] * 100, color=BLUE, lw=1.8, label="observed default rate")
band = 1.96 * np.sqrt(pd_cycle * (1 - pd_cycle) / n_p) * 100
ax.axhline(pd_cycle * 100, color=INK, lw=1.2); ax.fill_between([1, 80], pd_cycle * 100 - band, pd_cycle * 100 + band, color=ORANGE, alpha=0.45, label="interval of the binomial test (95%)")
ax.axvspan(48, 55, color=RED, alpha=0.10); ax.text(55.6, 12.3, "recession", ha="left", color=RED, fontsize=9)
ax.set_xlabel("quarter"); ax.set_ylabel("default rate (%)"); ax.legend(frameon=False, fontsize=9, loc="upper left")
fig.tight_layout(); fig.savefig("figures/ch01-binomial-cycle.png", dpi=200, bbox_inches="tight"); plt.close(fig)
print("NUM pd_cycle", round(float(pd_cycle), 4)); print("NUM rej", int(rej.sum())); print("NUM test_size", round(test_size, 3))
print("NUM max_macro", round(float(mac["default_rate"].max()), 4)); print("NUM min_macro", round(float(mac["default_rate"].min()), 4)); print("NUM band", round(float(band), 3))
```
<!--output-->
```text
NUM pd_cycle 0.0306
NUM rej 65
NUM test_size 0.848
NUM max_macro 0.1283
NUM min_macro 0.0099
NUM band 0.239
```

![Quarterly default rate of a portfolio and (95%) confidence band of the binomial test around the average PD: most quarters fall outside the band.](figures/ch01-binomial-cycle.png)

The test **rejects 65 quarters out of 80**: the confidence band of the binomial test is narrow (± 0.24 point), while the default rate swings between 1.0% and 12.8%. These rejections do not say that the PD is badly estimated: they say that **the test assumes independent defaults**. But the defaults of a portfolio are **correlated through the economic cycle**: a recession hits all borrowers at once. We model this dependence with a **common factor** (the Vasicek model, which we meet again in chapter 4 in the Basel capital formula): with an asset correlation of only 3%, a binomial test at the 5% level wrongly rejects the true PD **in 85% of cases** (simulation of 2,000 portfolios of 20,000 loans, true PD of 3%). The nominal size of the test is blown to pieces.

Two lessons to remember:

- a **through-the-cycle PD** (the average over the years) and a **point-in-time PD** (which follows the economy) answer two different questions; the first serves capital, the second serves provisions (section 1.5);
- the **binomial test** is **too severe** for an aggregate portfolio: validators use variants that build in a correlation (Blochwitz tests, Vasicek tests) or simply tolerance thresholds fixed in advance. The names of the variants differ from one practice to another; the point to remember is the assumed independence.

### 1.3.8 A detour through real data

So as not to conclude on data that we made ourselves, here are the same measures on a **real dataset**: 30,000 credit card holders (UCI source, CC0 license, Yeh and Lien, 2009; 22% default the following month). The features are the credit limit, age, education level, six months of **payment statuses** (`pay_1` to `pay_6`: −2 = no consumption, −1 = paid in full, 0 = minimum payment, 1 to 8 = months of delay), and the amounts billed and paid. The models are trained on 70% and measured on 30%:

```python hide-code
rr = pd.read_csv("data/credit_default.csv")
Xr, yr = rr.drop(columns="default"), rr["default"]
from sklearn.model_selection import train_test_split
ra, rb, rya, ryb = train_test_split(Xr, yr, test_size=0.3, random_state=7, stratify=yr)
lr_r = LogisticRegression(max_iter=5000).fit((ra - ra.mean()) / ra.std(), rya); pr_lr = lr_r.predict_proba((rb - ra.mean()) / ra.std())[:, 1]
gb_r = lgb.LGBMClassifier(n_estimators=200, learning_rate=0.05, num_leaves=8, min_child_samples=100, verbose=-1).fit(ra, rya); pr_gb = gb_r.predict_proba(rb)[:, 1]
# logistic regression with the latest payment status treated as categories, not as a number
def cat_pay(d):
    D = pd.get_dummies(d["pay_1"].clip(-2, 4).astype(str), prefix="pay1").astype(float)
    return pd.concat([d.drop(columns=["pay_1"]), D], axis=1)
ca, cb = cat_pay(ra), cat_pay(rb)
lr_c = LogisticRegression(max_iter=5000).fit((ca - ca.mean()) / ca.std().replace(0, 1), rya); pr_c = lr_c.predict_proba((cb - ca.mean()) / ca.std().replace(0, 1))[:, 1]
rt = pd.DataFrame({m: [T.auc(ryb, p_), T.gini(ryb, p_), T.ks(ryb, p_)] for m, p_ in [("pay_1 alone (number)", rb["pay_1"]), ("logistic, all numbers", pr_lr), ("logistic, pay_1 as categories", pr_c), ("boosting", pr_gb)]},
                  index=["AUC", "Gini", "KS"]).T.round(3)
print(rt.to_string())
```
<!--output-->
```text
                                 AUC   Gini     KS
pay_1 alone (number)           0.694  0.388  0.383
logistic, all numbers          0.728  0.457  0.381
logistic, pay_1 as categories  0.768  0.536  0.424
boosting                       0.791  0.582  0.448
```

```python hide
print("NUM real_rate", round(float(yr.mean()), 3))
for k, v in rt.iterrows(): print("NUM real", k, v["AUC"], v["KS"])
```
<!--output-->
```text
NUM real_rate 0.221
NUM real pay_1 alone (number) 0.694 0.383
NUM real logistic, all numbers 0.728 0.381
NUM real logistic, pay_1 as categories 0.768 0.424
NUM real boosting 0.791 0.448
```

The numbers are of a different order from those of our simulated loans (default is almost four times more frequent, the information on recent behavior is direct), and the story is different: the logistic regression that takes `pay_1` as a **number** (from −2 to 8) loses a lot, because the effect is not linear (−2, −1 and 0 are the statuses of good payers, 2 is already a warning); **treating `pay_1` as categories**, as a binned scorecard does, recovers most of the gain, and boosting does a little better still (it also finds interactions). The lesson is that of 1.2: **it is the shapes that matter**, and we discover them by looking at the data; a scorecard is a good way not to miss them.

### 1.3.9 The pitfalls of measurement

- **The AUC says nothing about calibration.** A score that announced twice the true probability everywhere would rank just as well (the order does not change) and be wrong on every price.
- **The AUC ignores costs.** Two scores with the same AUC can be very different in the zone where the decision is made (the riskiest 20% of applications, or the acceptance cutoff).
- **The Gini depends on the population.** A Gini of 55% on one lender's customers is not comparable with a Gini of 45% on a more homogeneous portfolio: with customers who are more alike, ranking is harder. We compare Ginis **only on comparable populations**.
- **The development Gini is optimistic.** It is measured on the sample where the bins were chosen; the honest measure is that of the **test set** (and, better, of a later period).
- **A falling Gini does not always mean an aging model**: it can reflect a change in the acceptance policy (1.1.7).

> ✅ **Key takeaways.**
> - **AUC** = probability that a bad has a higher risk score than a good; **Gini** = 2·AUC − 1 (proved with the CAP curve, independent of the proportion of bads); **KS** = largest gap TPR − FPR.
> - All three measure **discrimination**, not **calibration**, not the **decision**: the cutoff is chosen from a table of trade-offs and from costs.
> - An AUC comes with its **interval** (bootstrap), and two models are compared on **paired** resamples.
> - The **PSI** detects a change in the population; it does not see concept drift.
> - The **binomial test** of calibration assumes independent defaults and wrongly rejects a portfolio exposed to the economic cycle; it must be complemented by variants that take correlation into account.
> - On real data too, **the shapes of the effects** decide the performance: measure, look at the effects, do not assume.

> 📒 **Practice.** Workbook, chapter 1: application 1.4, exercises 1.6 to 1.8.
