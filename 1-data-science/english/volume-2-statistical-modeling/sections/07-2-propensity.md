## 7.2 Propensity scores: comparing like with like

> 💡 **Intuition.** The owner did not draw lots; she **chose** who would receive the offer. But by observing how she chose (engagement, age, channel), we can reconstruct, for each customer, the **probability** that they received the offer: their *propensity score*. Two customers who had the **same** probability of receiving the offer, one of whom received it and the other not, are almost like two customers drawn at random: the difference between them is luck. The propensity score sums up in **a single number** everything that guided the choice.

We continue the study of section 7.1.9: the file `ch07-observational.csv`, 4,000 customers, and the back-door criterion, satisfied by the set $S=\{\text{age},\text{channel},\text{engagement}\}$. Regression adjustment gave an estimate close to the truth there. Why go further? For three reasons: regression assumes a particular **shape** for the link between covariates and outcome; it says nothing about the **overlap** between treated and untreated (can we really compare these customers?); and it does not let us target the ATE or the ATT explicitly.

### 7.2.1 Why a score? The curse of dimensionality

The natural idea would be to compare **exact matches**: for each combination of age, channel and engagement, compare the customers who received the offer with those who did not. Let us see what this gives in practice.

```python hide
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BLUE, ORANGE, AQUA, VIOLET, RED = "#2a78d6", "#eb6834", "#1baf7a", "#4a3aa7", "#e34948"
INK, MUTED = "#0b0b0b", "#898781"

obs = pd.read_csv("data/ch07-observational.csv")
truth = pd.read_csv("data/ch07-observational-truth.csv")
d = obs.merge(truth, on="customer_id")
true_ate = (d["y1"] - d["y0"]).mean()
true_att = (d["y1"] - d["y0"])[d["offer"] == 1].mean()

cells = d.groupby(["age", "channel", "engagement"])["offer"].agg(["size", "sum"])
mixed = cells[(cells["sum"] > 0) & (cells["sum"] < cells["size"])]
print(f"{len(d)} customers spread over {len(cells)} cells (age x channel x engagement)")
print(f"cells containing both a customer with the offer and one without: {len(mixed)}")
print(f"customers who are in such a cell: {int(mixed['size'].sum())} out of {len(d)}")
```
<!--output-->
```text
4000 customers spread over 2923 cells (age x channel x engagement)
cells containing both a customer with the offer and one without: 413
customers who are in such a cell: 1035 out of 4000
```

With only three covariates, the 4,000 customers scatter over 2,923 cells, and **only 413 of them** contain both a customer with the offer and a customer without it: 1,035 customers, a little over a quarter, can be compared "like for like". The remaining three quarters have no twin in the other group. With ten or twenty covariates, it would be hopeless. This is the **curse of dimensionality**. The **propensity score** of Rosenbaum and Rubin (1983) avoids it:

$$e(x)=\mathbb P(T=1\mid X=x).$$

> 📐 **Why one number is enough: the balancing score theorem.** We make two claims.
>
> **(1) The score balances the covariates.** By definition, $\mathbb P(T=1\mid X)=e(X)$, which is a function of $X$. So once $e(X)$ is fixed, $X$ carries no further information about $T$: $\mathbb P(T=1\mid X,e(X))=e(X)=\mathbb P(T=1\mid e(X))$, that is $T\perp X\mid e(X)$. Among customers with the **same score**, those who received the offer and the others have the **same distribution of covariates**.
>
> **(2) If ignorability holds with $X$, it holds with $e(X)$.** Suppose $T\perp Y(t)\mid X$. Then
> $$\mathbb P\big(T=1\mid Y(t),e(X)\big)=\mathbb E\big[\mathbb P(T=1\mid Y(t),X)\mid Y(t),e(X)\big]=\mathbb E\big[e(X)\mid Y(t),e(X)\big]=e(X),$$
> which does not depend on $Y(t)$: $T\perp Y(t)\mid e(X)$. **Comparing customers with the same score is enough** to remove the confounding bias.
>
> We have therefore replaced a problem in dimension $p$ with a problem in dimension 1. (The price to pay: we have to **estimate** $e(x)$, and everything depends on the quality of that estimate.)

Two assumptions are needed, and you should keep them in mind at every step:

1. **Conditional ignorability** ("no unmeasured confounding"): once $X$ is taken into account, the assignment is as good as random. It **cannot be verified** from the data: it is an assumption about the world, justified by knowledge of the business (the graph of 7.1.9).
2. **Overlap** (*positivity*): $0<e(x)<1$ for all the $x$ we encounter. If one type of customer *never* received the offer, we can say nothing about what would have happened if they had. This assumption, unlike the first, can be **partly checked** on the data.

### 7.2.2 Estimating the score and checking the overlap

The score is a probability that depends on covariates: this is a logistic regression problem (chapter 2, section 2.2). The model must include the variables that guided the assignment.

```python
ps_model = smf.logit("offer ~ age + C(channel) + engagement", data=d).fit(disp=0)
d["ps"] = ps_model.predict(d)            # propensity score of each customer
```
```python hide
from sklearn.metrics import roc_auc_score

ps_model = smf.logit("offer ~ age + C(channel) + engagement", data=d).fit(disp=0)
print(ps_model.params.round(3).to_string())
d["ps"] = ps_model.predict(d)
print(f"\nAUC of the assignment model: {roc_auc_score(d['offer'], d['ps']):.3f}")
print(d.groupby("offer")["ps"].describe().round(3).to_string())
```
<!--output-->
```text
Intercept               -2.462
C(channel)[T.Social]     0.454
C(channel)[T.Website]   -0.060
age                     -0.032
engagement               0.063

AUC of the assignment model: 0.761
        count   mean    std    min    25%    50%    75%    max
offer                                                         
0      2150.0  0.368  0.198  0.021  0.207  0.342  0.502  0.966
1      1850.0  0.572  0.204  0.049  0.423  0.582  0.731  0.969
```

A positive coefficient on engagement and on Social, a negative one on age: the model recovers the way the owner made her choices. The AUC (area under the ROC curve: the probability that a randomly chosen customer with the offer has a higher score than a randomly chosen customer without it) measures how well we can *predict* the assignment: here 0.76, with an average score of 0.57 among customers with the offer against 0.37 among the others. Unlike in a prediction project, **we are not after a perfect score here**: an assignment model that predicted the offer perfectly would, on the contrary, signal a **lack of overlap**.

```python hide
fig, ax = plt.subplots(figsize=(8.5, 3.6))
bins = np.linspace(0, 1, 41)
ax.hist(d.loc[d.offer == 0, "ps"], bins=bins, color=BLUE, alpha=0.75, label="without offer")
ax.hist(d.loc[d.offer == 1, "ps"], bins=bins, color=ORANGE, alpha=0.75, label="with offer")
ax.set_xlabel("propensity score (estimated probability of receiving the offer)")
ax.set_ylabel("number of customers")
ax.legend(frameon=False)
ax.grid(axis="x", visible=False)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
plt.savefig("figures/ch07-overlap.png", dpi=200, bbox_inches="tight")

common_low = max(d.loc[d.offer == 1, "ps"].min(), d.loc[d.offer == 0, "ps"].min())
common_high = min(d.loc[d.offer == 1, "ps"].max(), d.loc[d.offer == 0, "ps"].max())
outside = ((d["ps"] < common_low) | (d["ps"] > common_high)).sum()
print(f"common support: [{common_low:.3f}, {common_high:.3f}]  -> {outside} customers outside")
```
<!--output-->
```text
common support: [0.049, 0.966]  -> 22 customers outside
```

![Distribution of the estimated propensity score for customers who received the offer and those who did not: the two distributions are shifted, but overlap widely.](figures/ch07-overlap.png)

Customers with the offer have higher scores, which is normal: it is the trace of the targeting. What matters is that **the two histograms overlap** over almost the whole range: for (almost) every customer with the offer, we can find customers without it who resemble them. Checking the bounds, only 22 customers out of 4,000 lie outside the common support (from 0.049 to 0.966): the overlap is good. This is the positivity diagnostic.

> ⚠️ **The most important diagnostic.** Before estimating anything, look at this plot. If the two distributions are almost disjoint, no method will be able to answer, and you have to say so (or restrict the population under study). Scores close to 0 or 1 for many customers mean huge weights and an unstable estimate ahead.

### 7.2.3 Matching

The first method is the most intuitive: for each customer **with** the offer, we look for a customer **without** it who **resembles** them (a similar score), and we compare what they spend. The estimated effect is then the average of these differences. Since we start from the treated, we estimate the **ATT**.

Here is the procedure. We work on the *logit* of the score (which spreads out better than the score itself). For each customer with the offer, we look for the customer without it whose logit is closest, **with replacement** (the same control can be used several times). We impose a **caliper**: we refuse matches that are too far apart (a logit gap above 0.2 standard deviations), otherwise we would be comparing customers who are not alike. The estimated effect is the average difference in spend between each matched treated customer and their control.

```python hide
from sklearn.neighbors import NearestNeighbors

def match(df, caliper=0.2):
    """Returns (ATT effect, number of matched treated, indices of the matched treated, indices of the matched controls)."""
    logit_ps = np.log(df["ps"] / (1 - df["ps"])).to_numpy()
    T = df["offer"].to_numpy()
    treated, controls = np.where(T == 1)[0], np.where(T == 0)[0]
    nn = NearestNeighbors(n_neighbors=1).fit(logit_ps[controls].reshape(-1, 1))
    dist, pos = nn.kneighbors(logit_ps[treated].reshape(-1, 1))
    ok = dist[:, 0] <= caliper * logit_ps.std()
    matched_t = treated[ok]
    matched_c = controls[pos[ok, 0]]
    y = df["spend"].to_numpy()
    return (y[matched_t] - y[matched_c]).mean(), ok.sum(), matched_t, matched_c

att_match, n_match, idx_t, idx_c = match(d)
print(f"{n_match} treated customers matched out of {int(d['offer'].sum())}")
print(f"distinct controls used: {len(np.unique(idx_c))} (each one is used {len(idx_c) / len(np.unique(idx_c)):.1f} times on average)")
print(f"effect estimated by matching (ATT): ${att_match:.2f}   | true ATT: {true_att:.2f}")
```
<!--output-->
```text
1843 treated customers matched out of 1850
distinct controls used: 814 (each one is used 2.3 times on average)
effect estimated by matching (ATT): $14.41   | true ATT: 16.64
```

Almost all the treated customers (1,843 out of 1,850) found an acceptable neighbor, and the estimate (\$14.4) is of the right order of magnitude against the true ATT (\$16.6), without being exact: how wary should we be? This is the question of uncertainty.

The variance formula is not simple here (the procedure includes estimating the score *and* matching). A common solution is the **bootstrap** (Volume I, section 3.3.5), **redoing the whole procedure** on each resample, so that every source of randomness is taken into account. Strictly speaking, for nearest-neighbor matching the bootstrap is only an approximation: Abadie and Imbens (2008) showed that it can be wrong, even on large samples, and proposed a dedicated variance formula. Read the interval below as an order of magnitude.

```python hide
def ps_and_matching(df):
    m = smf.logit("offer ~ age + C(channel) + engagement", data=df).fit(disp=0)
    df = df.assign(ps=m.predict(df))
    return match(df)[0]

rng = np.random.default_rng(2)
boot = []
for _ in range(200):
    resample = d.sample(len(d), replace=True, random_state=int(rng.integers(1_000_000_000))).reset_index(drop=True)
    boot.append(ps_and_matching(resample))
boot = np.array(boot)
print(f"bootstrap standard error: {boot.std():.2f}   95% CI (percentiles): [{np.percentile(boot, 2.5):.1f}, {np.percentile(boot, 97.5):.1f}]")
```
<!--output-->
```text
bootstrap standard error: 3.66   95% CI (percentiles): [6.6, 20.2]
```

The confidence interval, from \$6.6 to \$20.2, contains the truth (16.6) but it is **wide**: the standard error of \$3.7 is almost twice that of the regression. This is typical of nearest-neighbor matching, which compares each treated customer with *only one* control and therefore wastes information.

Above all, let us check that matching really did **make the groups comparable**. We measure the SMD of each covariate **before** and **after** matching (controls are counted as many times as they are used).

```python hide
def weighted_smd(x, T, w):
    """Standardized mean difference between treated (T=1) and controls (T=0), with weights w."""
    x, T, w = np.asarray(x, float), np.asarray(T), np.asarray(w, float)
    m1 = np.average(x[T == 1], weights=w[T == 1])
    m0 = np.average(x[T == 0], weights=w[T == 0])
    v1 = np.average((x[T == 1] - m1) ** 2, weights=w[T == 1])
    v0 = np.average((x[T == 0] - m0) ** 2, weights=w[T == 0])
    return (m1 - m0) / np.sqrt((v1 + v0) / 2)

covariates = pd.DataFrame({
    "age": d["age"], "engagement": d["engagement"],
    "channel = Social": (d["channel"] == "Social").astype(float),
    "channel = Website": (d["channel"] == "Website").astype(float),
    "channel = Shop": (d["channel"] == "Shop").astype(float)})

match_weights = np.zeros(len(d))
match_weights[idx_t] += 1                                 # each matched treated customer counts once
np.add.at(match_weights, idx_c, 1)                        # each control counts as many times as it is used
before = {c: weighted_smd(covariates[c], d["offer"], np.ones(len(d))) for c in covariates}
after_match = {c: weighted_smd(covariates[c], d["offer"], match_weights) for c in covariates}
print(pd.DataFrame({"SMD before": before, "SMD after matching": after_match}).round(3).to_string())
```
<!--output-->
```text
                   SMD before  SMD after matching
age                    -0.336               0.003
engagement              0.915               0.006
channel = Social        0.306              -0.013
channel = Website      -0.204               0.041
channel = Shop         -0.118              -0.028
```

Before matching, engagement has an SMD of 0.92 (a considerable gap: the treated are almost one standard deviation more engaged than the controls), and age and the Social channel have SMDs of −0.34 and +0.31; afterwards, all the SMDs are below 0.05 in absolute value. Matching did produce groups that are comparable on what we measured. Note that this diagnostic covers only the **observed** covariates: it says nothing about those we may have forgotten to measure.

### 7.2.4 Inverse probability weighting (IPW)

Matching throws data away (the treated without a neighbor, the controls never used). Another way to make the groups comparable is to **reweight** them: we give more weight to customers who are **unlikely** in their group (a customer with the offer who had little chance of receiving it "represents" many similar customers who did not receive it). This technique, **inverse probability of treatment weighting** (IPW), can be shown by hand.

Imagine two types of customers, 10 of each. Type A customers (young, very engaged) receive the offer with probability $0.8$ (8 out of 10); type B customers, with probability $0.2$ (2 out of 10). The real effect of the offer is $+30$ dollars for both types. The observed average amounts are:

| | Type A ($e=0.8$) | Type B ($e=0.2$) |
|---|---|---|
| with offer | \$200 (8 customers) | \$120 (2 customers) |
| without offer | \$170 (2 customers) | \$90 (8 customers) |

The raw comparison gives

$$\frac{8\times200+2\times120}{10}-\frac{2\times170+8\times90}{10}=184-106=78\text{ dollars},$$

again very far from the real 30, because the treated are mostly of type A. Let us weight each customer by $1/e$ for the treated and $1/(1-e)$ for the controls:

- type A treated: weight $1/0.8=1.25$; type B treated: weight $1/0.2=5$;
- type A controls: weight $1/(1-0.8)=5$; type B controls: weight $1/(1-0.2)=1.25$.

The "weighted population" then has, within each type, **10 treated and 10 controls**: $8\times1.25=10$ and $2\times5=10$ for the treated, and symmetrically for the controls. The confounding bias is gone: the type no longer predicts the assignment.

```python
w = np.where(d["offer"] == 1, 1 / d["ps"], 1 / (1 - d["ps"]))      # IPW weight of each customer
treated, controls = d["offer"] == 1, d["offer"] == 0
ate_ipw = (np.average(d.loc[treated, "spend"], weights=w[treated])
           - np.average(d.loc[controls, "spend"], weights=w[controls]))
print(f"ATE estimated by IPW (normalized version): ${ate_ipw:.2f}")
```
<!--output-->
```text
ATE estimated by IPW (normalized version): $14.36
```

We get \$13.4 with the Horvitz-Thompson estimator and \$14.4 with the normalized version for the ATE (truth: \$15.5), and \$11.8 for the ATT (truth: \$16.6).

```python hide
groups = pd.DataFrame({
    "type": ["A", "A", "B", "B"], "offer": [1, 0, 1, 0],
    "n": [8, 2, 2, 8], "spend": [200, 170, 120, 90], "e": [0.8, 0.8, 0.2, 0.2]})
groups["weight"] = np.where(groups["offer"] == 1, 1 / groups["e"], 1 / (1 - groups["e"]))
groups["weighted_size"] = groups["n"] * groups["weight"]
print(groups.to_string(index=False))

def weighted_mean(g):
    return (g["n"] * g["weight"] * g["spend"]).sum() / (g["n"] * g["weight"]).sum()

m1 = weighted_mean(groups[groups.offer == 1])
m0 = weighted_mean(groups[groups.offer == 0])
raw = ((groups.n * groups.spend)[groups.offer == 1].sum() / groups.n[groups.offer == 1].sum()
       - (groups.n * groups.spend)[groups.offer == 0].sum() / groups.n[groups.offer == 0].sum())
print(f"\nraw difference: {raw}   |   after weighting: {m1} - {m0} = {m1 - m0}")
```
<!--output-->
```text
type  offer  n  spend   e  weight  weighted_size
   A      1  8    200 0.8    1.25           10.0
   A      0  2    170 0.8    5.00           10.0
   B      1  2    120 0.2    5.00           10.0
   B      0  8     90 0.2    1.25           10.0

raw difference: 78.0   |   after weighting: 160.0 - 130.0 = 30.0
```

The weighted means are, for the treated, $(8\times1.25\times200+2\times5\times120)/20=160$ dollars; for the controls, $(2\times5\times170+8\times1.25\times90)/20=130$ dollars. The difference $160-130=30$ dollars recovers the real effect **exactly**. Here is the general justification.

> 📐 **Why IPW is unbiased.** If ignorability holds with $X$, then
> $$\mathbb E\!\left[\frac{T\,Y}{e(X)}\right]=\mathbb E\!\left[\frac{T\,Y(1)}{e(X)}\right]=\mathbb E\!\left[\mathbb E\!\left[\frac{T}{e(X)}\,\Big|\,X,Y(1)\right]Y(1)\right]=\mathbb E\big[Y(1)\big],$$
> because $\mathbb E[T\mid X,Y(1)]=e(X)$. Likewise $\mathbb E\big[(1-T)Y/(1-e(X))\big]=\mathbb E[Y(0)]$. Hence the (Horvitz-Thompson) estimator of the ATE
> $$\widehat{\text{ATE}}_{\text{IPW}}=\frac1n\sum_i\left(\frac{T_iY_i}{\hat e(X_i)}-\frac{(1-T_i)Y_i}{1-\hat e(X_i)}\right).$$
> In practice, we prefer the **normalized** version (Hájek), which divides by the sum of the weights in each group:
> $$\frac{\sum_i w_iT_iY_i}{\sum_i w_iT_i}-\frac{\sum_i w_i(1-T_i)Y_i}{\sum_i w_i(1-T_i)}.$$
> It is less sensitive to extreme weights. For the ATT, the treated keep a weight of 1 and the controls receive $e/(1-e)$.

```python hide
e = d["ps"].to_numpy()
T = d["offer"].to_numpy()
Y = d["spend"].to_numpy()

w_ate = np.where(T == 1, 1 / e, 1 / (1 - e))
ht = np.mean(T * Y / e - (1 - T) * Y / (1 - e))                                  # Horvitz-Thompson
hajek = np.average(Y[T == 1], weights=w_ate[T == 1]) - np.average(Y[T == 0], weights=w_ate[T == 0])
w_att = np.where(T == 1, 1.0, e / (1 - e))
att_ipw = np.average(Y[T == 1]) - np.average(Y[T == 0], weights=w_att[T == 0])

print(f"ATE by IPW (Horvitz-Thompson): {ht:.2f}")
print(f"ATE by IPW (normalized)      : {hajek:.2f}   | true ATE: {true_ate:.2f}")
print(f"ATT by IPW                   : {att_ipw:.2f}   | true ATT: {true_att:.2f}")
```
<!--output-->
```text
ATE by IPW (Horvitz-Thompson): 13.44
ATE by IPW (normalized)      : 14.36   | true ATE: 15.53
ATT by IPW                   : 11.84   | true ATT: 16.64
```

First diagnostic for the weights: the **effective sample size**, $n_{\text{eff}}=(\sum w_i)^2/\sum w_i^2$. Very unequal weights mean that a few customers count enormously and that the real information is well below $n$.

```python hide
def effective_size(w):
    return w.sum() ** 2 / (w ** 2).sum()

for name, mask in [("with offer", T == 1), ("without offer", T == 0)]:
    w = w_ate[mask]
    print(f"{name}: n = {mask.sum()}, min/median/max weight = {w.min():.2f} / {np.median(w):.2f} / {w.max():.1f}, effective sample size = {effective_size(w):.0f}")

# Truncation: we cap the weights at the 1st and 99th percentiles
low, high = np.percentile(w_ate, [1, 99])
w_truncated = np.clip(w_ate, low, high)
hajek_truncated = np.average(Y[T == 1], weights=w_truncated[T == 1]) - np.average(Y[T == 0], weights=w_truncated[T == 0])
print(f"\nATE by IPW with weights truncated to [{low:.2f}, {high:.1f}]: {hajek_truncated:.2f}")
```
<!--output-->
```text
with offer: n = 1850, min/median/max weight = 1.03 / 1.72 / 20.5, effective sample size = 1261
without offer: n = 2150, min/median/max weight = 1.02 / 1.52 / 29.3, effective sample size = 1508

ATE by IPW with weights truncated to [1.06, 7.4]: 17.52
```

The weights are unequal (from 1 to almost 30, with a median around 1.6), but not dramatically so: the effective sample size is about 1,260 for the 1,850 treated and 1,510 for the 2,150 controls, a loss of information of the order of a quarter to a third. The good overlap spares us the worst; if a few weights exceeded 50 or 100, we would truncate them or restrict the population, accepting a slight bias to gain a lot of stability.

Notice that **truncation moved the estimate from \$14.4 to \$17.5**: IPW is sensitive to a few high weights. This is its Achilles heel: an almost unbiased estimator, but **more variable** than regression. Let us measure this variability with the bootstrap, re-estimating the score on each resample.

```python hide
def ipw_ate_att(df):
    e_b = smf.logit("offer ~ age + C(channel) + engagement", data=df).fit(disp=0).predict(df).to_numpy()
    Tb, Yb = df["offer"].to_numpy(), df["spend"].to_numpy()
    w = np.where(Tb == 1, 1 / e_b, 1 / (1 - e_b))
    ate_b = np.average(Yb[Tb == 1], weights=w[Tb == 1]) - np.average(Yb[Tb == 0], weights=w[Tb == 0])
    att_b = Yb[Tb == 1].mean() - np.average(Yb[Tb == 0], weights=(e_b / (1 - e_b))[Tb == 0])
    return ate_b, att_b

rng = np.random.default_rng(4)
boot_ipw = np.array([ipw_ate_att(d.sample(len(d), replace=True, random_state=int(rng.integers(1_000_000_000))).reset_index(drop=True))
                     for _ in range(200)])
for name, i, true_value in [("ATE", 0, true_ate), ("ATT", 1, true_att)]:
    b = boot_ipw[:, i]
    print(f"IPW {name}: bootstrap standard error {b.std():.2f}   95% CI: [{np.percentile(b, 2.5):.1f}, {np.percentile(b, 97.5):.1f}]   (truth {true_value:.1f})")
```
<!--output-->
```text
IPW ATE: bootstrap standard error 2.50   95% CI: [9.6, 19.1]   (truth 15.5)
IPW ATT: bootstrap standard error 3.37   95% CI: [4.7, 17.8]   (truth 16.6)
```

Both intervals contain the truth. But look at the standard errors: \$2.5 for the ATE and \$3.4 for the ATT, more than the \$2.0 of the regression in 7.1.9. The gap of \$4.8 between the ATT estimated by IPW (11.8) and the true ATT (16.6) is about 1.4 standard errors: nothing abnormal, but a good illustration of the method's limited precision. The ATT is more uncertain than the ATE here, because it relies only on the 1,850 treated customers and on very unequally weighted controls.

The same balance diagnostic as for matching applies, and is displayed in a **Love plot**: one row per covariate, with the SMD before weighting (gray dot) and after (blue dot).

```python hide
after_ipw = {c: weighted_smd(covariates[c], T, w_ate) for c in covariates}
fig, ax = plt.subplots(figsize=(7.5, 3.4))
names = list(covariates.columns)
y = np.arange(len(names))[::-1]
ax.axvline(0, color=MUTED, lw=1)
ax.axvspan(-0.1, 0.1, color="#e1e0d9", alpha=0.6, lw=0)
ax.scatter([before[c] for c in names], y, color=MUTED, s=45, label="before weighting", zorder=3)
ax.scatter([after_ipw[c] for c in names], y, color=BLUE, s=45, label="after weighting (IPW)", zorder=3)
ax.set_yticks(y)
ax.set_yticklabels(names)
ax.set_xlabel("standardized mean difference (SMD)")
ax.legend(frameon=False, loc="lower right", fontsize=9)
ax.grid(axis="y", visible=False)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
plt.savefig("figures/ch07-love.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
figure saved
```

![Love plot: the standardized mean difference of each covariate before and after inverse probability weighting; the gray band marks the ±0.1 interval.](figures/ch07-love.png)

All the covariates, which were clearly imbalanced (engagement above all), fall within the $\pm0.1$ band after weighting: the pseudo-population is balanced.

### 7.2.5 The best of both worlds: the doubly robust estimator

Two strategies, two bets. **Regression adjustment** bets on a good model of the **outcome** ($Y$ given $X$ and $T$). **IPW** bets on a good model of the **assignment** ($T$ given $X$). The **doubly robust** estimator (AIPW, for *augmented* IPW) uses **both**:

$$\widehat{\text{ATE}}_{\text{AIPW}}=\frac1n\sum_i\Big[\hat\mu_1(X_i)-\hat\mu_0(X_i)+\frac{T_i\,(Y_i-\hat\mu_1(X_i))}{\hat e(X_i)}-\frac{(1-T_i)\,(Y_i-\hat\mu_0(X_i))}{1-\hat e(X_i)}\Big],$$

where $\hat\mu_t(x)$ is the estimated expected outcome under treatment $t$. Read the estimator this way: we **impute** the effect with the outcome model ($\hat\mu_1-\hat\mu_0$), then we **correct** the prediction with the weighted residuals of IPW. Its name comes from its remarkable property: the estimator is **consistent if at least one of the two models is correct** (they do not both have to be). It is insurance against misspecification.

> 📐 **Why "doubly"?** If $\hat\mu_t=\mu_t$ (correct outcome model), the residuals $Y-\mu_t(X)$ have mean zero for fixed $X$ and $T$, so the correction term vanishes on average whatever $e$ is, and what remains is $\mathbb E[\mu_1-\mu_0]=\text{ATE}$. If instead $\hat e=e$ (correct score), the correction term compensates exactly for the error of a bad outcome model: $\mathbb E\big[\tfrac{T}{e}(Y-\hat\mu_1)\big]=\mathbb E[Y(1)-\hat\mu_1(X)]$, which cancels the bias of $\hat\mu_1$. In both cases, we recover $\mathbb E[Y(1)]-\mathbb E[Y(0)]$.

Let us test this promise with an **experiment**: we estimate the ATE in four configurations, deliberately spoiling one model, the other, or both. A "bad" outcome model here is one that ignores the covariates (one constant per group); a "bad" assignment model is a constant score (it ignores the targeting).

```python hide-code
X = np.column_stack([np.ones(len(d)), d["age"], (d["channel"] == "Social"), (d["channel"] == "Website"), d["engagement"]]).astype(float)

def mu_hat(X, Y, T, good_model):
    """Predictions of E[Y | X, T=t] for t = 0 and 1, by separate least squares in each group."""
    outputs = []
    for t in (0, 1):
        cols = slice(None) if good_model else slice(0, 1)          # bad model = constant only
        beta, *_ = np.linalg.lstsq(X[T == t][:, cols], Y[T == t], rcond=None)
        outputs.append(X[:, cols] @ beta)
    return outputs

def e_hat(X, T, good_model):
    if not good_model:
        return np.full(len(T), T.mean())
    m = smf.logit("offer ~ age + C(channel) + engagement", data=d).fit(disp=0)
    return m.predict(d).to_numpy()

def estimators(good_outcome, good_score):
    mu0, mu1 = mu_hat(X, Y, T, good_outcome)
    e = e_hat(X, T, good_score)
    regression = np.mean(mu1 - mu0)
    ipw = np.average(Y[T == 1], weights=1 / e[T == 1]) - np.average(Y[T == 0], weights=1 / (1 - e[T == 0]))
    aipw = np.mean(mu1 - mu0 + T * (Y - mu1) / e - (1 - T) * (Y - mu0) / (1 - e))
    return regression, ipw, aipw

rows = []
for go in (True, False):
    for gs in (True, False):
        reg, ipw, aipw = estimators(go, gs)
        rows.append({"outcome model": "correct" if go else "wrong", "assignment model": "correct" if gs else "wrong",
                     "regression": reg, "IPW": ipw, "doubly robust": aipw})
print(pd.DataFrame(rows).round(1).to_string(index=False))
print(f"\ntrue ATE: {true_ate:.1f}   (naive difference: {Y[T == 1].mean() - Y[T == 0].mean():.1f})")
```
<!--output-->
```text
outcome model assignment model  regression  IPW  doubly robust
      correct          correct        15.0 14.4           14.9
      correct            wrong        15.0 50.5           15.0
        wrong          correct        50.5 14.4           14.3
        wrong            wrong        50.5 50.5           50.5

true ATE: 15.5   (naive difference: 50.5)
```

Let us read the table. When the outcome model is wrong, **regression** fails (it gives the naive difference); when the assignment model is wrong, **IPW** fails; but the **doubly robust** estimator stays close to the truth as soon as **one of the two** is correct, and fails only when **both** are wrong. It is insurance, not a guarantee. Now let us compute the "main" estimate, with its uncertainty from the bootstrap:

```python hide
def full_aipw(df):
    Xb = np.column_stack([np.ones(len(df)), df["age"], (df["channel"] == "Social"), (df["channel"] == "Website"), df["engagement"]]).astype(float)
    Tb, Yb = df["offer"].to_numpy(), df["spend"].to_numpy()
    mu0, mu1 = mu_hat(Xb, Yb, Tb, True)
    eb = smf.logit("offer ~ age + C(channel) + engagement", data=df).fit(disp=0).predict(df).to_numpy()
    return np.mean(mu1 - mu0 + Tb * (Yb - mu1) / eb - (1 - Tb) * (Yb - mu0) / (1 - eb))

est = full_aipw(d)
rng = np.random.default_rng(3)
boot = np.array([full_aipw(d.sample(len(d), replace=True, random_state=int(rng.integers(1_000_000_000))).reset_index(drop=True))
                 for _ in range(200)])
print(f"doubly robust ATE: {est:.2f}   bootstrap standard error: {boot.std():.2f}   95% CI: [{est - 1.96 * boot.std():.1f}, {est + 1.96 * boot.std():.1f}]")
print(f"true ATE: {true_ate:.2f}")
```
<!--output-->
```text
doubly robust ATE: 14.89   bootstrap standard error: 2.44   95% CI: [10.1, 19.7]
true ATE: 15.53
```

We find **\$14.9** (bootstrap standard error \$2.4; 95% confidence interval from \$10.1 to \$19.7), for a truth of \$15.5.

Let us gather all the estimates of the **ATE** and the **ATT** in this section, next to the truth:

```python hide-code
recap = pd.DataFrame({
    "method": ["naive difference", "regression (7.1.9)", "IPW (ATE)", "doubly robust (ATE)", "matching (ATT)", "IPW (ATT)"],
    "estimate": [Y[T == 1].mean() - Y[T == 0].mean(),
                 smf.ols("spend ~ offer + age + C(channel) + engagement", d).fit().params["offer"],
                 hajek, est, att_match, att_ipw],
    "truth": [true_ate, true_ate, true_ate, true_ate, true_att, true_att]}).round(1)
print(recap.to_string(index=False))
```
<!--output-->
```text
             method  estimate  truth
   naive difference      50.5   15.5
 regression (7.1.9)      14.8   15.5
          IPW (ATE)      14.4   15.5
doubly robust (ATE)      14.9   15.5
     matching (ATT)      14.4   16.6
          IPW (ATT)      11.8   16.6
```

Reading the table: all the methods that take engagement into account bring the ATE back toward the truth (between 14.4 and 14.9 against 15.5, whereas the naive difference is at 50.5), and the ATT estimated by matching (14.4) or by IPW (11.8) is lower than the true ATT (16.6) but within the statistical uncertainty of each method. These estimates are not identical, and there is no reason why they should be: each has its own variance and its own assumptions. What matters is that they **converge** on the same order of magnitude, very far from the naive estimate.

> ✅ **Key takeaways (7.2.1 to 7.2.5).** The propensity score sums up the assignment in one number. Three uses: **match**, **weight**, or combine with an outcome model (**doubly robust**). In every case: (1) check the **overlap**, (2) check the **balance** after adjustment (SMD), (3) report the estimate with an interval (bootstrap of the *whole* procedure). These methods correct only the confounding due to **observed** covariates.

### 7.2.6 What the propensity score does not do

Let us end with the most important warning of the section. All the results above relied on the fact that **engagement was observed**. What happens if it is not? Let us redo the analysis while hiding it from all the models, or measuring it only with **noise** (the typical case: an engagement score is only an imperfect reflection of the customer's real enthusiasm).

```python hide-code
def aipw_with_engagement(noise_sd, seed=5):
    """AIPW when engagement is known only up to Gaussian noise of standard deviation noise_sd (None = engagement hidden)."""
    df = d.copy()
    if noise_sd is None:
        ps_formula = "offer ~ age + C(channel)"
        cols = [np.ones(len(df)), df["age"], (df["channel"] == "Social"), (df["channel"] == "Website")]
    else:
        r = np.random.default_rng(seed)
        df["eng_measured"] = df["engagement"] + r.normal(0, noise_sd, len(df))
        ps_formula = "offer ~ age + C(channel) + eng_measured"
        cols = [np.ones(len(df)), df["age"], (df["channel"] == "Social"), (df["channel"] == "Website"), df["eng_measured"]]
    Xb = np.column_stack(cols).astype(float)
    Tb, Yb = df["offer"].to_numpy(), df["spend"].to_numpy()
    mu0, mu1 = mu_hat(Xb, Yb, Tb, True)
    eb = smf.logit(ps_formula, data=df).fit(disp=0).predict(df).to_numpy()
    return np.mean(mu1 - mu0 + Tb * (Yb - mu1) / eb - (1 - Tb) * (Yb - mu0) / (1 - eb))

results = [("engagement measured perfectly", aipw_with_engagement(0.0))]
for sd in (15, 30, 60):
    results.append((f"engagement measured with noise (std dev {sd})", aipw_with_engagement(sd)))
results.append(("engagement not observed", aipw_with_engagement(None)))
print(pd.DataFrame(results, columns=["situation", "doubly robust ATE"]).round(1).to_string(index=False))
print(f"\ntrue ATE: {true_ate:.1f}")
print(f"standard deviation of engagement itself: {d['engagement'].std():.1f}")
```
<!--output-->
```text
                                  situation  doubly robust ATE
              engagement measured perfectly               14.9
engagement measured with noise (std dev 15)               32.5
engagement measured with noise (std dev 30)               41.8
engagement measured with noise (std dev 60)               45.6
                    engagement not observed               46.9

true ATE: 15.5
standard deviation of engagement itself: 15.5
```

As engagement is measured less and less well, the estimate, "doubly robust" though it is, **drifts** toward the naive difference. Sophisticated methods do not replace missing information: a poorly measured confounder leaves **residual confounding**. Compare the noise standard deviations (15, 30, 60) with the standard deviation of engagement itself (15.5, last line of the output): with a noise of 15, the measurement contains as much noise as signal, and the estimate is already at \$32.5, halfway between the truth (15.5) and the naive difference (50.5).

One honest question remains: in real life, how do we know that we have measured all the important confounders? **We do not.** All we can do is (1) rely on knowledge of the assignment process ("how did the owner decide?"), (2) run **sensitivity analyses** (how strong would a hidden confounder have to be to cancel the result?), (3) look for situations that sidestep the problem: that is the role of the next two sections.

> ⚠️ **The three classic mistakes with propensity scores.** (1) **Tuning the score to predict well**: the goal is covariate balance, not the AUC. (2) **Including post-treatment variables**, or variables that cause only the treatment (this inflates the variance without correcting the bias). (3) **Forgetting to check the balance** after adjustment. A propensity score analysis without a balance table is incomplete.

> 📒 **Practice.** Workbook, chapter 7: applications 7.6 and 7.7, exercises 7.5 and 7.6.

> ✅ **Key takeaways (7.2).** With ignorability and overlap, we can estimate a causal effect without randomization, **provided we have measured the confounders**. This condition is an assumption about the world, which no diagnostic fully confirms.
