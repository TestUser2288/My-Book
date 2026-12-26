# Chapter 7: ➕ Causal Inference — exercises and applications

> 🧭 This workbook chapter goes with chapter 7 of the book (causal inference, entirely optional). The **applications** redo, with their full code, the analyses for which the book gives only the reasoning and the results: they use `customers.csv` (the randomized experiment) and the simulated files `ch07-*.csv` produced by `build/sim_ch07.py`. The **exercises** (12 of them, rated ⭐ to ⭐⭐⭐) are to be done by hand first; the solutions follow. Since the data are simulated, we know the truth and can judge each method.

## Applications

### Common setup

All the blocks of this workbook chapter share the same namespace: run them in order.

```python
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats
from scipy.special import expit
```

### Application 7.1 — Potential outcomes for eight customers (section 7.1.2)

**Goal.** See the "fundamental problem" on a small table where we know, exceptionally, both potential amounts of each customer, then compute the ATE, the ATT, the ATU and the decomposition of the naive difference.

**Step 1: the table and the individual effects.**

```python
import itertools
import numpy as np
import pandas as pd

customers = pd.DataFrame({
    "customer": list("ABCDEFGH"),
    "y0": [100, 150, 180, 130, 50, 80, 60, 90],      # spend WITHOUT the offer ($)
    "y1": [120, 165, 190, 145, 60, 85, 75, 100],     # spend WITH the offer ($)
    "offer": [1, 1, 1, 1, 0, 0, 0, 0],               # what the owner decided
})
customers["effect"] = customers["y1"] - customers["y0"]
print("The table as God sees it:")
print(customers.to_string(index=False))
print()
print("The table as the owner sees it (half of the table is always missing):")
seen = customers.assign(y0=customers["y0"].where(customers["offer"] == 0),
                        y1=customers["y1"].where(customers["offer"] == 1))
print(seen[["customer", "offer", "y0", "y1"]].to_string(index=False))
```
<!--output-->
```text
The table as God sees it:
customer  y0  y1  offer  effect
       A 100 120      1      20
       B 150 165      1      15
       C 180 190      1      10
       D 130 145      1      15
       E  50  60      0      10
       F  80  85      0       5
       G  60  75      0      15
       H  90 100      0      10

The table as the owner sees it (half of the table is always missing):
customer  offer   y0    y1
       A      1  NaN 120.0
       B      1  NaN 165.0
       C      1  NaN 190.0
       D      1  NaN 145.0
       E      0 50.0   NaN
       F      0 80.0   NaN
       G      0 60.0   NaN
       H      0 90.0   NaN
```

**Step 2: ATE, ATT, ATU, naive difference.** The individual effects are known here; the owner, for her part, observes only one column per customer.

```python
ate = customers["effect"].mean()
att = customers.loc[customers["offer"] == 1, "effect"].mean()
atu = customers.loc[customers["offer"] == 0, "effect"].mean()
print(f"ATE = {ate}   ATT = {att}   ATU = {atu}")

observed = np.where(customers["offer"] == 1, customers["y1"], customers["y0"])
mean_offer = observed[customers["offer"] == 1].mean()
mean_no_offer = observed[customers["offer"] == 0].mean()
print(f"\nObserved average spend with offer: {mean_offer}   without offer: {mean_no_offer}")
print(f"Naive difference (what the owner computes): {mean_offer - mean_no_offer}")
```
<!--output-->
```text
ATE = 12.5   ATT = 15.0   ATU = 10.0

Observed average spend with offer: 155.0   without offer: 70.0
Naive difference (what the owner computes): 85.0
```

**Step 3: the selection bias.** We check that "naive difference = ATT + selection bias" (section 7.1.2).

```python
y0_treated = customers.loc[customers["offer"] == 1, "y0"].mean()
y0_untreated = customers.loc[customers["offer"] == 0, "y0"].mean()
print("Without the offer, the treated would have spent:", y0_treated, "| the untreated spend:", y0_untreated)
print("Selection bias:", y0_treated - y0_untreated)
print("ATT + bias =", att + (y0_treated - y0_untreated), "= naive difference", mean_offer - mean_no_offer)
```
<!--output-->
```text
Without the offer, the treated would have spent: 140.0 | the untreated spend: 70.0
Selection bias: 70.0
ATT + bias = 85.0 = naive difference 85.0
```

**Reading the results.** The ATT is 15, the ATU 10, the ATE 12.5; the naive difference is 85 because the chosen customers would have spent \$70 more than the others **even without the offer**: 15 + 70 = 85.

> **Going further.** Change the `offer` column (for example by giving the offer to customers A, C, E, G): what is the new selection bias?

### Application 7.2 — Randomization, exhaustively and then on 4,000 customers (section 7.1.3)

**Goal.** Check that the naive difference is unbiased when the assignment is drawn at random, first by listing the 70 possible assignments of the eight customers, then by simulation on the observational study (`ch07-observational.csv`, **targeted** offer).

**Step 1: the 70 possible assignments** (we reuse the table of application 7.1).

```python
estimates = []
for offer_group in itertools.combinations(range(8), 4):
    T = np.zeros(8, dtype=int)
    T[list(offer_group)] = 1
    y = np.where(T == 1, customers["y1"], customers["y0"])
    estimates.append(y[T == 1].mean() - y[T == 0].mean())
estimates = np.array(estimates)
print(len(estimates), "possible assignments")
print("mean of the 70 naive differences:", estimates.mean(), "  | true ATE:", ate)
print("smallest / largest:", estimates.min(), "/", estimates.max())
```
<!--output-->
```text
70 possible assignments
mean of the 70 naive differences: 12.5   | true ATE: 12.5
smallest / largest: -60.0 / 85.0
```

**Step 2: the observational study, the owner's targeting versus random assignments.** The file `ch07-observational-truth.csv` contains the two potential amounts (information that is out of reach in practice).

```python
obs = pd.read_csv("data/ch07-observational.csv")
truth = pd.read_csv("data/ch07-observational-truth.csv")
d = obs.merge(truth, on="customer_id")
true_ate = (d["y1"] - d["y0"]).mean()
true_att = (d["y1"] - d["y0"])[d["offer"] == 1].mean()
print(f"{len(d)} customers; {d['offer'].mean():.1%} received the offer")
print(f"true ATE = ${true_ate:.2f}   true ATT = ${true_att:.2f}")

naive = d.loc[d["offer"] == 1, "spend"].mean() - d.loc[d["offer"] == 0, "spend"].mean()
print(f"Naive difference with the owner's targeting: ${naive:.2f}")

rng = np.random.default_rng(1)
random_diffs = []
for _ in range(2000):
    T = rng.permutation(d["offer"].to_numpy())           # same proportion of treated, but drawn at random
    y = np.where(T == 1, d["y1"], d["y0"])
    random_diffs.append(y[T == 1].mean() - y[T == 0].mean())
random_diffs = np.array(random_diffs)
print(f"With random assignment: mean {random_diffs.mean():.2f}, standard deviation {random_diffs.std():.2f}")
print(f"  95% of the draws between {np.percentile(random_diffs, 2.5):.1f} and {np.percentile(random_diffs, 97.5):.1f}")
```
<!--output-->
```text
4000 customers; 46.2% received the offer
true ATE = $15.53   true ATT = $16.64
Naive difference with the owner's targeting: $50.50
With random assignment: mean 15.46, standard deviation 2.26
  95% of the draws between 11.1 and 19.9
```

**Reading the results.** With the owner's targeting, the naive difference is \$50.5 whereas the true ATE is \$15.5; with assignments drawn at random, it spreads around 15.5 (standard deviation 2.3). The table `d` built here is used in applications 7.5 to 7.7.

### Application 7.3 — Analyzing the welcome offer experiment (section 7.1.4)

**Goal.** Analyze a randomized experiment the way a data scientist would: check the balance, estimate the effect on repurchase and on spend, with confidence intervals, then compare with the truth.

**Step 1: did the randomization "work"?** Balance table (standardized mean differences, SMD) and tests.

```python
from scipy import stats

c = pd.read_csv("data/customers.csv")
treated = c[c["welcome_offer"] == 1]
control = c[c["welcome_offer"] == 0]
print("group sizes: offer =", len(treated), "| no offer =", len(control))

def smd(x1, x0):
    return (x1.mean() - x0.mean()) / np.sqrt((x1.var(ddof=1) + x0.var(ddof=1)) / 2)

rows = [("age", smd(treated["age"], control["age"]), treated["age"].mean(), control["age"].mean())]
for category in ["Social", "Website", "Shop"]:
    u1 = (treated["acquisition_channel"] == category).astype(float)
    u0 = (control["acquisition_channel"] == category).astype(float)
    rows.append((f"channel = {category}", smd(u1, u0), u1.mean(), u0.mean()))
for v in sorted(c["city"].unique()):
    u1 = (treated["city"] == v).astype(float)
    u0 = (control["city"] == v).astype(float)
    rows.append((f"city = {v}", smd(u1, u0), u1.mean(), u0.mean()))
balance = pd.DataFrame(rows, columns=["variable", "SMD", "mean offer", "mean control"]).round(3)
print(balance.to_string(index=False))
print()
print("p-value (Welch) for age:", round(stats.ttest_ind(treated["age"], control["age"], equal_var=False).pvalue, 3))
print("p-value (chi-squared) for channel:", round(stats.chi2_contingency(pd.crosstab(c["acquisition_channel"], c["welcome_offer"]))[1], 3))
print("p-value (chi-squared) for city:", round(stats.chi2_contingency(pd.crosstab(c["city"], c["welcome_offer"]))[1], 3))
```
<!--output-->
```text
group sizes: offer = 1015 | no offer = 985
           variable    SMD  mean offer  mean control
                age -0.068      35.397        36.114
   channel = Social  0.020       0.413         0.403
  channel = Website  0.029       0.347         0.333
     channel = Shop -0.054       0.240         0.264
city = Another city -0.021       0.147         0.154
      city = City A  0.016       0.106         0.102
      city = City B -0.011       0.124         0.128
      city = City C -0.012       0.139         0.143
      city = City D -0.011       0.167         0.171
      city = City E  0.032       0.317         0.303

p-value (Welch) for age: 0.128
p-value (chi-squared) for channel: 0.473
p-value (chi-squared) for city: 0.976
```

**Step 2: the effect on repurchase within 12 months** (difference in proportions and Wald interval).

```python
n1, n0 = len(treated), len(control)
p1, p0 = treated["repurchase_12m"].mean(), control["repurchase_12m"].mean()
ate_repurchase = p1 - p0
se = np.sqrt(p1 * (1 - p1) / n1 + p0 * (1 - p0) / n0)
print(f"repurchase with offer: {p1:.3f}   without offer: {p0:.3f}")
print(f"average effect: {ate_repurchase:.3f}  (95% CI: {ate_repurchase - 1.96 * se:.3f} to {ate_repurchase + 1.96 * se:.3f})")
print(f"relative effect: {ate_repurchase / p0:+.1%}   | one more offer = {ate_repurchase:.3f} more repurchases on average,")
print(f"that is, about 1 more customer buying again for every {1 / ate_repurchase:.1f} offers sent")
```
<!--output-->
```text
repurchase with offer: 0.569   without offer: 0.448
average effect: 0.122  (95% CI: 0.078 to 0.165)
relative effect: +27.2%   | one more offer = 0.122 more repurchases on average,
that is, about 1 more customer buying again for every 8.2 offers sent
```

**Step 3: the same effect by logistic regression**, going from the odds ratio to a difference in probabilities (average marginal effect).

```python
import statsmodels.formula.api as smf

logit = smf.logit("repurchase_12m ~ welcome_offer", data=c).fit(disp=0)
print("coefficient (log-odds):", round(logit.params["welcome_offer"], 3), "| odds ratio:", round(np.exp(logit.params["welcome_offer"]), 2))
marg = logit.get_margeff(dummy=True).summary_frame().iloc[0]      # dummy=True: true difference in probabilities 1 - 0
print(f"average marginal effect: {marg['dy/dx']:.3f}  (95% CI: {marg['Conf. Int. Low']:.3f} to {marg['Cont. Int. Hi.']:.3f})")
```
<!--output-->
```text
coefficient (log-odds): 0.49 | odds ratio: 1.63
average marginal effect: 0.122  (95% CI: 0.078 to 0.165)
```

**Step 4: the effect on annual spend** (Welch's test), then **adjusting for covariates**, which here improves only the precision.

```python
d1, d0 = treated["annual_spend"], control["annual_spend"]
res = stats.ttest_ind(d1, d0, equal_var=False)
ci = res.confidence_interval(0.95)
print(f"average spend with offer: ${d1.mean():.1f}   without offer: ${d0.mean():.1f}")
print(f"average effect: {d1.mean() - d0.mean():+.1f} $  (95% CI: {ci.low:.1f} to {ci.high:.1f})   p = {res.pvalue:.2f}")
```
<!--output-->
```text
average spend with offer: $243.5   without offer: $250.5
average effect: -7.0 $  (95% CI: -33.1 to 19.0)   p = 0.60
```

```python
simple = smf.ols("repurchase_12m ~ welcome_offer", data=c).fit(cov_type="HC1")
adjusted = smf.ols("repurchase_12m ~ welcome_offer + age + C(acquisition_channel) + C(city)", data=c).fit(cov_type="HC1")
for name, m in [("without covariates", simple), ("with covariates   ", adjusted)]:
    b, s = m.params["welcome_offer"], m.bse["welcome_offer"]
    print(f"{name}: effect = {b:.3f}   standard error = {s:.4f}   95% CI = [{b - 1.96 * s:.3f}, {b + 1.96 * s:.3f}]")
```
<!--output-->
```text
without covariates: effect = 0.122   standard error = 0.0222   95% CI = [0.078, 0.165]
with covariates   : effect = 0.121   standard error = 0.0221   95% CI = [0.077, 0.164]
```

**Step 5: the truth.** In the simulator, the offer adds 0.55 to the log-odds of repurchase and has no effect on spend. We compute the true average effect on the probability scale over a large simulated population.

```python
rng = np.random.default_rng(1)
N = 400_000
age = np.clip(np.round(rng.normal(36, 11, N)), 18, 75)
channel = rng.choice(["Social", "Website", "Shop"], N, p=[0.40, 0.35, 0.25])
z = rng.normal(size=(N, 2))
F1 = z[:, 0]                                    # latent factors of the simulator (correlation 0.3)
F2 = 0.3 * z[:, 0] + np.sqrt(1 - 0.3 ** 2) * z[:, 1]
eta = -0.35 + 0.45 * F1 + 0.35 * F2 - 0.015 * (age - 36) + 0.3 * (channel == "Shop")
expit = lambda x: 1 / (1 + np.exp(-x))
print(f"true average effect on the probability of repurchase: {(expit(eta + 0.55) - expit(eta)).mean():.4f}")
print("true effect on annual spend: 0 (by construction of the simulator)")
```
<!--output-->
```text
true average effect on the probability of repurchase: 0.1239
true effect on annual spend: 0 (by construction of the simulator)
```

**Reading the results.** The experimental estimate (0.122) is very close to the truth (0.124); the effect on spend (−\$7.0, interval from −33.1 to +19.0) is compatible with zero, and here we know that it is zero.

> **Going further.** Estimate the effect of the offer on repurchase in each channel (this is exercise 7.2), and ask yourself what the comparison between channels is worth.

### Application 7.4 — Simpson, mediator and collider: simulating the three traps (sections 7.1.6 to 7.1.8)

**Goal.** See the three elementary structures of a causal graph at work on simulated data, and what regression adjustment does (or does not do).

**Step 1: the fork (Simpson's paradox).** The table of section 7.1.6 (240 customers), analyzed with and without adjustment for the channel.

```python
simpson = pd.DataFrame({
    "channel": ["Shop", "Shop", "Social", "Social"],
    "offer": [1, 0, 1, 0],
    "customers": [20, 100, 100, 20],
    "repurchases": [18, 80, 40, 6],
})
simpson["rate"] = simpson["repurchases"] / simpson["customers"]
overall = simpson.groupby("offer")[["customers", "repurchases"]].sum()
print("overall:", (overall["repurchases"] / overall["customers"]).round(3).to_dict())

by_channel = simpson.pivot(index="channel", columns="offer", values="rate")
by_channel["effect"] = by_channel[1] - by_channel[0]
weights = simpson.groupby("channel")["customers"].sum() / simpson["customers"].sum()
print(by_channel.round(3))
print("channel weights:", weights.round(2).to_dict())
print("standardized effect:", round((by_channel["effect"] * weights).sum(), 3))

# The same thing with a logistic regression on the 240 customers (one row per customer)
rows = pd.DataFrame([{"channel": r.channel, "offer": r.offer, "repurchase": int(k < r.repurchases)}
                     for r in simpson.itertuples() for k in range(r.customers)])
print(len(rows), "customers, overall repurchase rate:", round(rows["repurchase"].mean(), 3))
m_raw = smf.logit("repurchase ~ offer", rows).fit(disp=0)
m_adjusted = smf.logit("repurchase ~ offer + C(channel)", rows).fit(disp=0)
print(f"\noffer coefficient WITHOUT adjusting for channel: {m_raw.params['offer']:+.2f}")
print(f"offer coefficient WITH adjustment for channel  : {m_adjusted.params['offer']:+.2f}")
```
<!--output-->
```text
overall: {0: 0.717, 1: 0.483}
offer      0    1  effect
channel                  
Shop     0.8  0.9     0.1
Social   0.3  0.4     0.1
channel weights: {'Shop': 0.5, 'Social': 0.5}
standardized effect: 0.1
240 customers, overall repurchase rate: 0.6

offer coefficient WITHOUT adjusting for channel: -0.99
offer coefficient WITH adjustment for channel  : +0.56
```

**Step 2: the chain, do not adjust for a mediator.** The offer is randomized; it acts through a promotional code (\$30) and directly (\$8).

```python
rng = np.random.default_rng(71)
n = 100_000
motivation = rng.normal(size=n)                               # unobserved in real life
offer = rng.integers(0, 2, n)                                 # randomized
p_code = expit(0.4 + 0.9 * motivation)                        # a code exists only if the offer was received
code_if_offer = rng.random(n) < p_code
code = offer * code_if_offer                                  # mediator: 1 if offer AND code used
noise = rng.normal(0, 25, n)
spend = 100 + 8 * offer + 30 * code + 20 * motivation + noise

y1 = 100 + 8 + 30 * code_if_offer + 20 * motivation + noise
y0 = 100 + 20 * motivation + noise
print(f"true total effect: ${(y1 - y0).mean():.2f}   (= 8 + 30 x {code_if_offer.mean():.2f}, where {code_if_offer.mean():.0%} of customers use the code if they receive the offer)")

df_m = pd.DataFrame({"spend": spend, "offer": offer, "code": code})
total = smf.ols("spend ~ offer", df_m).fit()
over_adjusted = smf.ols("spend ~ offer + code", df_m).fit()
print(f"without adjusting for the mediator: effect of the offer = {total.params['offer']:.2f}  (standard error {total.bse['offer']:.2f})")
print(f"adjusting for the mediator        : effect of the offer = {over_adjusted.params['offer']:.2f}  (standard error {over_adjusted.bse['offer']:.2f})")

# Why? Among the customers WITHOUT a code, the treated and the untreated do not have the same motivation:
m_treated_no_code = motivation[(offer == 1) & (code == 0)].mean()
m_controls = motivation[offer == 0].mean()
print(f"average motivation, offer received but code not used: {m_treated_no_code:+.2f}   | no offer: {m_controls:+.2f}")
print(f"gap in spend due to this difference in motivation alone: {20 * (m_treated_no_code - m_controls):+.1f} $")
```
<!--output-->
```text
true total effect: $25.47   (= 8 + 30 x 0.58, where 58% of customers use the code if they receive the offer)
without adjusting for the mediator: effect of the offer = 25.62  (standard error 0.22)
adjusting for the mediator        : effect of the offer = -0.80  (standard error 0.26)
average motivation, offer received but code not used: -0.45   | no offer: -0.00
gap in spend due to this difference in motivation alone: -9.0 $
```

**Step 3: the collider, do not condition on a common effect.** Quality and appeal are independent, but only the successful prototypes are kept in the catalog.

```python
rng = np.random.default_rng(72)
n = 6000
quality = rng.normal(size=n)
appeal = rng.normal(size=n)                                   # independent by construction
score = quality + appeal + rng.normal(0, 0.5, n)
kept = score > 0.8                                            # only the successful prototypes are kept

print(f"quality-appeal correlation, all prototypes : {np.corrcoef(quality, appeal)[0, 1]:+.3f}")
print(f"quality-appeal correlation, products kept  : {np.corrcoef(quality[kept], appeal[kept])[0, 1]:+.3f}")
print(f"({kept.sum()} products kept out of {n})")

# What an analyst would do if they saw ONLY the catalog:
cat = pd.DataFrame({"quality": quality, "appeal": appeal, "kept": kept})
raw = smf.ols("quality ~ appeal", cat).fit()
in_catalog = smf.ols("quality ~ appeal", cat[cat.kept]).fit()
print(f"slope of quality on appeal, all: {raw.params['appeal']:+.3f} | catalog only: {in_catalog.params['appeal']:+.3f}")
```
<!--output-->
```text
quality-appeal correlation, all prototypes : +0.011
quality-appeal correlation, products kept  : -0.479
(1811 products kept out of 6000)
slope of quality on appeal, all: +0.012 | catalog only: -0.494
```

**Reading the results.** Without adjusting for the channel, the offer coefficient is −0.99; with the channel, +0.56. When we adjust for the mediator, the estimate falls to −\$0.8 whereas the total effect is \$25.5 and the direct effect \$8. On the products kept only, the quality-appeal correlation goes from +0.01 to −0.48.

### Application 7.5 — The adjustment ladder on the observational study (section 7.1.9)

**Goal.** Show, with a series of regressions, that only the adjustment set that blocks all the confounding paths (age, channel **and** engagement) recovers the truth. We reuse the table `d` of application 7.2.

```python
models = [
    ("no adjustment", "spend ~ offer"),
    ("+ age", "spend ~ offer + age"),
    ("+ age + channel", "spend ~ offer + age + C(channel)"),
    ("+ age + channel + engagement", "spend ~ offer + age + C(channel) + engagement"),
]
rows = []
for name, formula in models:
    m = smf.ols(formula, d).fit()
    b, s = m.params["offer"], m.bse["offer"]
    rows.append({"adjustment set": name, "estimated effect": b, "CI95 low": b - 1.96 * s, "CI95 high": b + 1.96 * s})
tab = pd.DataFrame(rows).round(1)
print(tab.to_string(index=False))
print(f"\ntruth: ATE = {true_ate:.1f}   ATT = {true_att:.1f}")
```
<!--output-->
```text
              adjustment set  estimated effect  CI95 low  CI95 high
               no adjustment              50.5      46.3       54.7
                       + age              46.1      41.9       50.3
             + age + channel              47.0      42.8       51.2
+ age + channel + engagement              14.8      11.0       18.7

truth: ATE = 15.5   ATT = 16.6
```

**Reading the results.** As long as engagement is missing, the estimate stays between \$46 and \$51 (truth: ATE = \$15.5); with the three variables, it falls to \$14.8 with an interval from 11.0 to 18.7.

### Application 7.6 — The propensity score: estimation, overlap, matching (sections 7.2.1 to 7.2.3)

**Goal.** Estimate the effect of the targeted offer with a propensity score: curse of dimensionality, score estimation, overlap diagnostic, nearest-neighbor matching with a caliper, bootstrap and covariate balance.

**Step 1: why a score?** With only three covariates, how many customers have a "twin" in the other group?

```python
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

**Step 2: estimate the score and look at the overlap.**

```python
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

```python
common_low = max(d.loc[d.offer == 1, "ps"].min(), d.loc[d.offer == 0, "ps"].min())
common_high = min(d.loc[d.offer == 1, "ps"].max(), d.loc[d.offer == 0, "ps"].max())
outside = ((d["ps"] < common_low) | (d["ps"] > common_high)).sum()
print(f"common support: [{common_low:.3f}, {common_high:.3f}]  -> {outside} customers outside")
```
<!--output-->
```text
common support: [0.049, 0.966]  -> 22 customers outside
```

**Step 3: matching** (nearest neighbor on the logit of the score, with replacement and a caliper of 0.2 standard deviations).

```python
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

**Step 4: the uncertainty by bootstrap.** We redo the *whole* procedure (score estimation included) on each resample. For nearest-neighbor matching, the bootstrap is only an approximation (Abadie and Imbens, 2008; see section 7.2.3 of the book): read the interval as an order of magnitude.

```python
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

**Step 5: the balance before and after matching** (weighted standardized mean differences).

```python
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

**Reading the results.** 1,843 of the 1,850 treated customers are matched; the estimated ATT is \$14.4 (truth: \$16.6) with a bootstrap interval from \$6.6 to \$20.2; after matching, all the SMDs are below 0.05 in absolute value.

### Application 7.7 — Weighting, the doubly robust estimator and badly measured confounding (sections 7.2.4 to 7.2.6)

**Goal.** Estimate the ATE and the ATT by inverse probability weighting (IPW), check the weights, build the doubly robust estimator, test it by making one of the two models wrong, or both, and measure the effect of a badly measured confounder. We reuse the objects of applications 7.2 and 7.6.

**Step 1: IPW, ATE (Horvitz-Thompson and normalized version) and ATT.**

```python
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

**Step 2: are the weights reasonable?** Effective sample size and truncation of the weights.

```python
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

**Step 3: the uncertainty by bootstrap, then the balance after weighting.**

```python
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

```python
after_ipw = {c: weighted_smd(covariates[c], T, w_ate) for c in covariates}
print(pd.DataFrame({"SMD before": before, "SMD after IPW": after_ipw}).round(3).to_string())
```
<!--output-->
```text
                   SMD before  SMD after IPW
age                    -0.336         -0.030
engagement              0.915         -0.022
channel = Social        0.306         -0.003
channel = Website      -0.204         -0.001
channel = Shop         -0.118          0.004
```

**Step 4: the doubly robust estimator, put to the test.** We deliberately make one of the two models wrong, or both (an outcome model without covariates, a constant score).

```python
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

```

```python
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

**Step 5: the main estimate by AIPW, with its bootstrap.**

```python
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

**Step 6: summary table, then badly measured confounding.** We hide engagement, or measure it only with noise.

```python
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

```python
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

**Reading the results.** The estimates of the ATE lie between \$14.4 and \$14.9 (truth: 15.5), against \$50.5 for the naive difference. When the outcome model and the score are both wrong, AIPW fails too; and when engagement is measured with a noise of 15 (as much as its own standard deviation), the "doubly robust" estimate is already at \$32.5.

### Application 7.8 — Difference-in-differences on the city panel (section 7.3)

**Goal.** Estimate the effect of a campaign launched in 8 cities out of 20, with the DiD by hand, in logarithms, and by fixed effects regression (clustered standard errors), then diagnose the parallel trends assumption (event study, placebo test) and see it violated.

**Step 1: the data.** The simulator `city_panel` is in `build/sim_ch07.py`; the file is loaded and checked.

```python
import sys
sys.path.insert(0, "build")
from sim_ch07 import city_panel, iv                         # the chapter's simulators (fixed seeds)

p = pd.read_csv("data/ch07-city-panel.csv", parse_dates=["month"])
regen = city_panel()
regen["month"] = pd.to_datetime(regen["month"])
print("the simulator reproduces the file exactly:", p.equals(regen))
p["after"] = (p["t"] >= 18).astype(int)
p["cid"] = pd.factorize(p["city"])[0]                        # numeric city identifier (clustered standard errors)
print(f"{p['city'].nunique()} cities, {p['t'].nunique()} months, {len(p)} rows; {p.groupby('city')['treated_group'].first().sum()} treated cities")
```
<!--output-->
```text
the simulator reproduces the file exactly: True
20 cities, 24 months, 480 rows; 8 treated cities
```

**Step 2: the DiD by hand**, with the before/after means in each group, in levels and then in logarithms, and the diagnostic of the scale.

```python
means = p.groupby(["treated_group", "after"])["orders"].mean().unstack().round(1)
means.index = ["controls (12 cities)", "treated (8 cities)"]
means.columns = ["before", "after"]
print(means)
```
<!--output-->
```text
                      before  after
controls (12 cities)    30.6   36.1
treated (8 cities)      46.9   63.0
```

```python
monthly_mean = p.groupby(["treated_group", "month"])["orders"].mean().unstack(0)
monthly_mean.columns = ["controls", "treated"]
launch = pd.Timestamp("2025-07-01")
```

```python
pre_launch = monthly_mean[monthly_mean.index < launch]
gap = pre_launch["treated"] - pre_launch["controls"]
ratio = pre_launch["treated"] / pre_launch["controls"]
print(f"gap in level between the groups: from {gap.min():.1f} to {gap.max():.1f} orders depending on the month (mean {gap.mean():.1f})")
print(f"treated / controls ratio       : from {ratio.min():.2f} to {ratio.max():.2f} depending on the month (mean {ratio.mean():.2f})")
print(f"relative variability (standard deviation / mean): gap {gap.std() / gap.mean():.0%}, ratio {ratio.std() / ratio.mean():.0%}")
```
<!--output-->
```text
gap in level between the groups: from 5.7 to 24.5 orders depending on the month (mean 16.3)
treated / controls ratio       : from 1.25 to 1.77 depending on the month (mean 1.54)
relative variability (standard deviation / mean): gap 30%, ratio 9%
```

```python
lm = p.assign(log_orders=np.log(p["orders"])).groupby(["treated_group", "after"])["log_orders"].mean().unstack()
did_log = (lm.loc[1, 1] - lm.loc[1, 0]) - (lm.loc[0, 1] - lm.loc[0, 0])
print("means of the logarithm of orders:")
print(lm.round(3).rename(index={0: "controls", 1: "treated"}, columns={0: "before", 1: "after"}))
print(f"\nDiD in logarithms: {did_log:.3f}   that is, a relative effect of {np.exp(did_log) - 1:+.1%}")
print(f"(reminder: DiD in levels = {(means.iloc[1, 1] - means.iloc[1, 0]) - (means.iloc[0, 1] - means.iloc[0, 0]):.1f} orders per month)")
```
<!--output-->
```text
means of the logarithm of orders:
after          before  after
treated_group               
controls        3.369  3.537
treated         3.784  4.089

DiD in logarithms: 0.138   that is, a relative effect of +14.8%
(reminder: DiD in levels = 10.6 orders per month)
```

**Step 3: the fixed effects regression (TWFE)**, in logarithms and as a Poisson model, with standard errors clustered by city.

```python
def twfe(df, start=18, end=None, group_trend=False, poisson=False):
    """DiD by regression with city + month fixed effects; standard errors clustered by city."""
    d = df if end is None else df[df["t"] < end]
    d = d.assign(camp=((d["treated_group"] == 1) & (d["t"] >= start)).astype(int))
    formula = "orders ~ camp + C(city) + C(t)" + (" + treated_group:t" if group_trend else "")
    if poisson:
        m = smf.glm(formula, d, family=sm.families.Poisson()).fit(cov_type="cluster", cov_kwds={"groups": d["cid"]})
    else:
        m = smf.ols(formula.replace("orders", "np.log(orders)"), d).fit(cov_type="cluster", cov_kwds={"groups": d["cid"]})
    return m.params["camp"], m.bse["camp"]

b, se = twfe(p)
print(f"TWFE (log): effect = {b:.3f}  standard error = {se:.3f}  95% CI = [{b - 1.96 * se:.3f}, {b + 1.96 * se:.3f}]   ({np.exp(b) - 1:+.1%})")
b_p, se_p = twfe(p, poisson=True)
print(f"Poisson   : effect = {b_p:.3f}  standard error = {se_p:.3f}  95% CI = [{b_p - 1.96 * se_p:.3f}, {b_p + 1.96 * se_p:.3f}]   ({np.exp(b_p) - 1:+.1%})")
print(f"(reminder of the calculation by hand: {did_log:.3f})")
```
<!--output-->
```text
TWFE (log): effect = 0.138  standard error = 0.032  95% CI = [0.076, 0.200]   (+14.8%)
Poisson   : effect = 0.131  standard error = 0.028  95% CI = [0.076, 0.186]   (+14.0%)
(reminder of the calculation by hand: 0.138)
```

**Step 4: the event study**, with one coefficient per month relative to the launch (reference: the month before).

```python
def event_study(df, ref=-1):
    """Month-by-month coefficient (treated vs controls), relative to the launch month (t = 18); reference: k = -1."""
    d = df.copy()
    d["rel"] = d["t"] - 18
    terms = []
    for k in sorted(d["rel"].unique()):
        if k == ref:
            continue
        name = f"ev_{'m' if k < 0 else 'p'}{abs(k)}"
        d[name] = ((d["treated_group"] == 1) & (d["rel"] == k)).astype(int)
        terms.append((k, name))
    formula = "np.log(orders) ~ " + " + ".join(n for _, n in terms) + " + C(city) + C(t)"
    m = smf.ols(formula, d).fit(cov_type="cluster", cov_kwds={"groups": d["cid"]})
    return pd.DataFrame({"k": [k for k, _ in terms], "coef": [m.params[n] for _, n in terms],
                         "se": [m.bse[n] for _, n in terms]})

es = event_study(p)
before = es[es["k"] < 0]
after = es[es["k"] >= 0]
print(f"before the launch: average coefficient = {before['coef'].mean():+.3f}; largest deviation in absolute value = {before['coef'].abs().max():.3f}")
print(f"number of 'before' months whose 95% CI excludes 0: {int(((before['coef'].abs() - 1.96 * before['se']) > 0).sum())} out of {len(before)}")
print(f"after the launch: average coefficient = {after['coef'].mean():+.3f}   (true effect: 0.150)")
```
<!--output-->
```text
before the launch: average coefficient = +0.054; largest deviation in absolute value = 0.188
number of 'before' months whose 95% CI excludes 0: 0 out of 17
after the launch: average coefficient = +0.189   (true effect: 0.150)
```

**Step 5: when the trends are not parallel.** The large cities grow 1% faster per month, campaign aside. We look at the estimate, the placebo, then the group trend remedy.

```python
q = city_panel(trend_diff=0.01)
q["cid"] = pd.factorize(q["city"])[0]

b_q, se_q = twfe(q)
print(f"Effect estimated by DiD with NON-parallel trends: {b_q:.3f}  (standard error {se_q:.3f})   | true effect: 0.150")
es_q = event_study(q)
before_q = es_q[es_q["k"] < 0]
print(f"'before' months whose 95% CI excludes 0: {int(((before_q['coef'].abs() - 1.96 * before_q['se']) > 0).sum())} out of {len(before_q)}")
```
<!--output-->
```text
Effect estimated by DiD with NON-parallel trends: 0.315  (standard error 0.031)   | true effect: 0.150
'before' months whose 95% CI excludes 0: 2 out of 17
```

```python
for name, df in [("parallel trends", p), ("non-parallel trends", q)]:
    b_pl, se_pl = twfe(df, start=9, end=18)
    print(f"placebo ({name}): 'fictitious' effect = {b_pl:+.3f}  (standard error {se_pl:.3f}, ratio {b_pl / se_pl:+.1f})")
```
<!--output-->
```text
placebo (parallel trends): 'fictitious' effect = -0.062  (standard error 0.038, ratio -1.6)
placebo (non-parallel trends): 'fictitious' effect = +0.097  (standard error 0.042, ratio +2.3)
```

```python
b_t, se_t = twfe(q, group_trend=True)
print(f"with a linear trend specific to the treated group: effect = {b_t:.3f}  (standard error {se_t:.3f})   | true: 0.150")
b_t2, se_t2 = twfe(p, group_trend=True)
print(f"(the same model on the original data, where it was not needed: effect = {b_t2:.3f}, standard error {se_t2:.3f})")
```
<!--output-->
```text
with a linear trend specific to the treated group: effect = 0.185  (standard error 0.063)   | true: 0.150
(the same model on the original data, where it was not needed: effect = 0.181, standard error 0.062)
```

**Reading the results.** The DiD in logarithms is 0.138 (+14.8%; truth: 0.15, or +16.2%). With non-parallel trends, the estimate rises to 0.315, about double the truth, while its standard error stays at 0.031: it is the event study (2 "before" months out of 17 already significant) and the placebo (ratio +2.3) that raise the alarm.

### Application 7.9 — The instrumental variable: Wald, 2SLS, compliers, weak instrument (section 7.4)

**Goal.** Estimate the effect of "following the shop's account" on spend despite an unobserved confounder (passion), with a reminder sent at random as the instrument: first stage, Wald estimator, two-stage least squares, effect for the compliers, weak instrument and violated exclusion.

**Step 1: the data and the naive comparison** (`ch07-iv.csv`, simulator `iv` of `build/sim_ch07.py`).

```python
from statsmodels.sandbox.regression.gmm import IV2SLS

d = pd.read_csv("data/ch07-iv.csv")
print("the simulator reproduces the file exactly:", d.equals(iv()))
print(d.head(5).to_string(index=False))
print(f"\n{len(d)} customers; {d['follows_account'].mean():.1%} follow the account; {d['reminder'].mean():.1%} received the reminder")
print(d.groupby("follows_account")["spend"].agg(["count", "mean"]).round(1).rename(index={0: "does not follow", 1: "follows"}))
```
<!--output-->
```text
the simulator reproduces the file exactly: True
 customer_id  age  reminder  follows_account  spend
           1   39         1                1   5.76
           2   40         0                0 124.21
           3   37         1                1 142.74
           4   35         0                1  69.39
           5   58         1                1  51.32

5000 customers; 62.3% follow the account; 48.8% received the reminder
                 count   mean
follows_account              
does not follow   1886   68.7
follows           3114  109.8
```

```python
ols = smf.ols("spend ~ follows_account + age", d).fit(cov_type="HC1")
b_ols, se_ols = ols.params["follows_account"], ols.bse["follows_account"]
print(f"OLS: effect of following the account = ${b_ols:.1f}  (standard error {se_ols:.1f}, 95% CI: [{b_ols - 1.96 * se_ols:.1f}, {b_ols + 1.96 * se_ols:.1f}])")
```
<!--output-->
```text
OLS: effect of following the account = $41.9  (standard error 1.4, 95% CI: [39.1, 44.7])
```

**Step 2: the instrument, with its independence (balance) and its relevance (first stage, F statistic).**

```python
print("average age with reminder:", round(d.loc[d.reminder == 1, "age"].mean(), 2), "| without reminder:", round(d.loc[d.reminder == 0, "age"].mean(), 2))
print(f"SMD of age: {(d.loc[d.reminder == 1, 'age'].mean() - d.loc[d.reminder == 0, 'age'].mean()) / np.sqrt((d.loc[d.reminder == 1, 'age'].var() + d.loc[d.reminder == 0, 'age'].var()) / 2):+.3f}")
```
<!--output-->
```text
average age with reminder: 36.47 | without reminder: 36.38
SMD of age: +0.008
```

```python
stage1 = smf.ols("follows_account ~ reminder + age", d).fit(cov_type="HC1")
print("share of customers who follow the account, without reminder:", round(d.loc[d.reminder == 0, "follows_account"].mean(), 3),
      "| with reminder:", round(d.loc[d.reminder == 1, "follows_account"].mean(), 3))
print(f"first stage: effect of the reminder on the probability of following = {stage1.params['reminder']:.3f}  (standard error {stage1.bse['reminder']:.3f})")
print(f"F statistic of the instrument: {stage1.tvalues['reminder'] ** 2:.0f}")
```
<!--output-->
```text
share of customers who follow the account, without reminder: 0.441 | with reminder: 0.813
first stage: effect of the reminder on the probability of following = 0.372  (standard error 0.013)
F statistic of the instrument: 874
```

**Step 3: the Wald estimator**, the ratio of two differences in means.

```python
means = d.groupby("reminder")[["follows_account", "spend"]].mean().round(3)
means.index = ["without reminder", "with reminder"]
print(means)
pi_hat = means.loc["with reminder", "follows_account"] - means.loc["without reminder", "follows_account"]
rho_hat = means.loc["with reminder", "spend"] - means.loc["without reminder", "spend"]
print(f"\nfirst stage   pi  = {pi_hat:.3f}")
print(f"reduced form  rho = ${rho_hat:.2f}")
print(f"Wald estimator  rho / pi = ${rho_hat / pi_hat:.1f}")
```
<!--output-->
```text
                  follows_account   spend
without reminder            0.441  90.020
with reminder               0.813  98.825

first stage   pi  = 0.372
reduced form  rho = $8.81
Wald estimator  rho / pi = $23.7
```

**Step 4: two-stage least squares**, written three times (two regressions, matrix formula, IV estimator), then the right standard errors and the check against `statsmodels`.

```python
n = len(d)
y = d["spend"].to_numpy()
X = np.column_stack([np.ones(n), d["follows_account"], d["age"]]).astype(float)       # regressors, including the treatment
Z = np.column_stack([np.ones(n), d["reminder"], d["age"]]).astype(float)               # instruments + exogenous covariates

# Stage 1: treatment explained by the instrument
pi = np.linalg.lstsq(Z, X[:, 1], rcond=None)[0]
T_hat = Z @ pi
X_hat = X.copy()
X_hat[:, 1] = T_hat
# Stage 2: regression of Y on the "predicted" treatment
beta = np.linalg.lstsq(X_hat, y, rcond=None)[0]

# Same result with the matrix formula (X' Pz X)^-1 X' Pz y
PzX = Z @ np.linalg.solve(Z.T @ Z, Z.T @ X)
beta_matrix = np.linalg.solve(PzX.T @ X, PzX.T @ y)
# "Just identified" case (one instrument for one treatment): (Z' X)^-1 Z' y
beta_iv = np.linalg.solve(Z.T @ X, Z.T @ y)
print("2SLS in two regressions    :", beta.round(3))
print("2SLS, matrix formula       :", beta_matrix.round(3))
print("IV estimator (Z'X)^-1 Z'y  :", beta_iv.round(3))
```
<!--output-->
```text
2SLS in two regressions    : [107.609  23.839  -0.773]
2SLS, matrix formula       : [107.609  23.839  -0.773]
IV estimator (Z'X)^-1 Z'y  : [107.609  23.839  -0.773]
```

```python
k = X.shape[1]
sigma2_correct = np.sum((y - X @ beta) ** 2) / (n - k)               # residuals with the REAL treatment
sigma2_naive = np.sum((y - X_hat @ beta) ** 2) / (n - k)             # residuals with the "predicted" treatment (wrong)
var = np.linalg.inv(X_hat.T @ X_hat)
se_correct = np.sqrt(sigma2_correct * var[1, 1])
se_naive = np.sqrt(sigma2_naive * var[1, 1])
print(f"effect of following (2SLS): ${beta[1]:.2f}")
print(f"correct standard error: {se_correct:.2f}   | 'naive' standard error from the second regression: {se_naive:.2f}")

# Check against the statsmodels implementation
res = IV2SLS(y, X, Z).fit()
print(f"statsmodels IV2SLS: coefficient = {res.params[1]:.2f}  standard error = {res.bse[1]:.2f}")
print(f"95% CI: [{beta[1] - 1.96 * se_correct:.1f}, {beta[1] + 1.96 * se_correct:.1f}]")
```
<!--output-->
```text
effect of following (2SLS): $23.84
correct standard error: 3.80   | 'naive' standard error from the second regression: 4.03
statsmodels IV2SLS: coefficient = 23.84  standard error = 3.80
95% CI: [16.4, 31.3]
```

**Step 5: what we really estimate, the effect for the compliers.**

```python
rng = np.random.default_rng(74)
n = 400_000
u = rng.normal(size=n)                                        # passion
z = rng.integers(0, 2, n)                                     # random reminder
v = rng.logistic(size=n)                                      # same individual "noise" in both worlds
d0 = (-0.3 + 0.8 * u + v > 0).astype(int)                     # would they follow WITHOUT a reminder?
d1 = (-0.3 + 2.0 + 0.8 * u + v > 0).astype(int)               # would they follow WITH a reminder?
tau = 25 + 20 * u                                             # individual effect: stronger among the passionate
T = np.where(z == 1, d1, d0)
Y = 80 + tau * T + 30 * u + rng.normal(0, 40, n)

compliers = (d0 == 0) & (d1 == 1)
print(f"always-takers: {(d0 == 1).mean():.1%} | never-takers: {(d1 == 0).mean():.1%} | compliers: {compliers.mean():.1%}")
print(f"average effect over all customers (ATE)     : ${tau.mean():.2f}")
print(f"average effect on the compliers (true LATE) : ${tau[compliers].mean():.2f}")
print(f"Wald estimator                              : ${(Y[z == 1].mean() - Y[z == 0].mean()) / (T[z == 1].mean() - T[z == 0].mean()):.2f}")
print(f"average passion: compliers {u[compliers].mean():+.2f}, always-takers {u[d0 == 1].mean():+.2f}, never-takers {u[d1 == 0].mean():+.2f}")
```
<!--output-->
```text
always-takers: 43.4% | never-takers: 18.1% | compliers: 38.4%
average effect over all customers (ATE)     : $24.99
average effect on the compliers (true LATE) : $21.64
Wald estimator                              : $21.75
average passion: compliers -0.17, always-takers +0.40, never-takers -0.60
```

**Step 6: weak instrument, then violated exclusion.**

```python
dw = iv(strength=0.25)
st1 = smf.ols("follows_account ~ reminder + age", dw).fit(cov_type="HC1")
Xw = np.column_stack([np.ones(len(dw)), dw["follows_account"], dw["age"]]).astype(float)
Zw = np.column_stack([np.ones(len(dw)), dw["reminder"], dw["age"]]).astype(float)
rw = IV2SLS(dw["spend"].to_numpy(), Xw, Zw).fit()
print(f"share of followers without reminder: {dw.loc[dw.reminder == 0, 'follows_account'].mean():.3f}   with reminder: {dw.loc[dw.reminder == 1, 'follows_account'].mean():.3f}")
print(f"F statistic of the instrument: {st1.tvalues['reminder'] ** 2:.1f}")
print(f"IV: effect = ${rw.params[1]:.1f}   standard error = {rw.bse[1]:.1f}   95% CI: [{rw.params[1] - 1.96 * rw.bse[1]:.0f}, {rw.params[1] + 1.96 * rw.bse[1]:.0f}]")
```
<!--output-->
```text
share of followers without reminder: 0.441   with reminder: 0.484
F statistic of the instrument: 9.2
IV: effect = $14.9   standard error = 33.8   95% CI: [-51, 81]
```

```python
def simple_iv_estimate(df):
    """IV (Wald) estimator and its robust standard error, without covariates. Returns (estimate, standard error, F statistic)."""
    zc = df["reminder"].to_numpy(float) - df["reminder"].mean()
    xc = df["follows_account"].to_numpy(float) - df["follows_account"].mean()
    yc = df["spend"].to_numpy(float) - df["spend"].mean()
    b = (zc @ yc) / (zc @ xc)
    e = yc - b * xc
    se = np.sqrt(np.sum(zc ** 2 * e ** 2)) / abs(zc @ xc)
    r = np.corrcoef(zc, xc)[0, 1]
    F = r ** 2 * (len(df) - 2) / (1 - r ** 2)
    return b, se, F

cases = [("strong (strength 2.0, n = 5000)", 5000, 2.0), ("medium (strength 0.25, n = 5000)", 5000, 0.25), ("weak (strength 0.25, n = 1000)", 1000, 0.25)]
results = {}
for name, n_mc, strength in cases:
    est = np.array([simple_iv_estimate(iv(n=n_mc, seed=10_000 + k, strength=strength)) for k in range(500)])
    coverage = np.mean(np.abs(est[:, 0] - 25) <= 1.96 * est[:, 1])
    results[name] = est[:, 0]
    q5, q25, q50, q75, q95 = np.percentile(est[:, 0], [5, 25, 50, 75, 95])
    print(f"{name:32s} median F {np.median(est[:, 2]):6.1f} | median estimate {q50:5.1f}, 5%-95%: [{q5:7.1f}, {q95:6.1f}] | the CI contains 25 in {coverage:.0%} of cases")
```
<!--output-->
```text
strong (strength 2.0, n = 5000)  median F  936.7 | median estimate  25.1, 5%-95%: [   19.3,   31.1] | the CI contains 25 in 97% of cases
medium (strength 0.25, n = 5000) median F   14.7 | median estimate  25.5, 5%-95%: [  -24.7,   67.5] | the CI contains 25 in 98% of cases
weak (strength 0.25, n = 1000)   median F    3.0 | median estimate  30.8, 5%-95%: [ -185.0,  159.1] | the CI contains 25 in 99% of cases
```

```python
dv = iv()
dv["spend"] = dv["spend"] + 15 * dv["reminder"]                  # direct effect of the reminder on spend: violates exclusion
Xv = np.column_stack([np.ones(len(dv)), dv["follows_account"], dv["age"]]).astype(float)
Zv = np.column_stack([np.ones(len(dv)), dv["reminder"], dv["age"]]).astype(float)
rv = IV2SLS(dv["spend"].to_numpy(), Xv, Zv).fit()
print(f"IV with exclusion violated: effect = ${rv.params[1]:.1f}  (standard error {rv.bse[1]:.1f}, 95% CI: [{rv.params[1] - 1.96 * rv.bse[1]:.0f}, {rv.params[1] + 1.96 * rv.bse[1]:.0f}])   | truth: 25")
print(f"theoretical bias: direct effect / first stage = 15 / {pi_hat:.3f} = ${15 / pi_hat:.1f}")
```
<!--output-->
```text
IV with exclusion violated: effect = $64.2  (standard error 3.8, 95% CI: [57, 72])   | truth: 25
theoretical bias: direct effect / first stage = 15 / 0.372 = $40.3
```

**Reading the results.** Ordinary regression gives \$41.9 (biased by passion); Wald and 2SLS give \$23.7 and \$23.8 (truth: \$25) with a standard error of \$3.8 against \$1.4. With a weak instrument (F = 9.2), the interval goes from −\$51 to +\$81; if the reminder contained a discount voucher (violated exclusion), the estimate would rise to \$64.2 for a truth of \$25.

> **Going further.** Vary `strength` in `iv(strength=...)` and plot the width of the interval against the F statistic.

## Exercises

> 🧭 Try **by hand** first, then check with code, and only then read the solution. ⭐ = direct application, ⭐⭐ = requires combining two ideas, ⭐⭐⭐ = proof or critical analysis. The solutions follow all the exercises.

```python
customers = pd.read_csv("data/customers.csv")
panel = pd.read_csv("data/ch07-city-panel.csv")
panel["cid"] = pd.factorize(panel["city"])[0]
print(customers.shape, panel.shape)
```
<!--output-->
```text
(2000, 12) (480, 7)
```

### Exercise 7.1 ⭐ — Potential outcomes (section 7.1.2)

Six customers have the following potential amounts (in dollars): A ($Y(0)=60$, $Y(1)=75$), B (40, 50), C (100, 105), D (80, 100), E (30, 40), F (90, 95). The first three received the offer, the last three did not. (a) Compute the ATE, the ATT and the ATU by hand. (b) What is the naive difference between the observed means? (c) Decompose it into ATT plus selection bias.

### Exercise 7.2 ⭐ — Subgroups (section 7.1.4)

In the `customers.csv` experiment, compute the effect of the offer on repurchase (`repurchase_12m`) **in each acquisition channel**, with a 95% confidence interval. The owner remarks: "the offer works almost five times better on Social than on the website". (a) Test this difference. (b) What should you answer her?

### Exercise 7.3 ⭐ — Simpson (section 7.1.6)

An e-mail campaign was sent to customers in town (1,000 customers, of whom 600 received it) and in the country (1,000 customers, of whom 200 received it). In town, the repurchase rate is 50% among recipients and 40% among the others; in the country, 30% among recipients and 20% among the others. (a) Compute the overall repurchase rate among recipients and among non-recipients. (b) What does the overall difference say? What does the difference by area say? (c) Which one should you believe if the area is a common cause of the decision to send and of repurchase? And if the area were a consequence of the e-mail?

### Exercise 7.4 ⭐⭐ — Choosing the adjustment set (sections 7.1.7 to 7.1.9)

We simulate: a confounder $C$; a treatment $T$ that depends on it; a mediator $M$ affected by $T$; an outcome $Y=5T+3M+4C+\varepsilon$; and a common effect $K=T+Y+\varepsilon'$. (a) What is the **total** effect of $T$ on $Y$? (b) Estimate the effect by regression with four adjustment sets: $\varnothing$, $\{C\}$, $\{C,M\}$, $\{C,K\}$. (c) Which one is correct, and what do the others measure?

### Exercise 7.5 ⭐⭐ — Stratifying on the score (section 7.2.4)

Customers have been sorted into three propensity score strata. Stratum A: 400 customers, probability of the offer 0.2, average spend 130 (with the offer) and 100 (without). Stratum B: 400 customers, probability 0.5, averages 150 and 115. Stratum C: 200 customers, probability 0.8, averages 190 and 150. (a) Compute the naive difference. (b) Compute the ATE by weighting the effects by stratum. (c) Recover it by IPW.

### Exercise 7.6 ⭐⭐ — Overlap (section 7.2.2)

Go back to the observational study of 7.2 (`ch07-observational.csv`). (a) Restrict the analysis to the customers whose propensity score lies between 0.1 and 0.9: how many are left? (b) Re-estimate the ATE by IPW on this sample, and compare it with the estimate on all the customers. (c) What quantity are we now estimating?

### Exercise 7.7 ⭐⭐ — DiD by hand (section 7.3.1)

Average revenue per city (in thousands of dollars): treated cities 120 before, 150 after; control cities 80 before, 92 after. (a) Compute the DiD in levels. (b) Compute it in logarithms and interpret it as a percentage. (c) Which of the two parallel trends assumptions is more plausible if revenue moves in percentage terms?

### Exercise 7.8 ⭐⭐ — Inference with few clusters (section 7.3.3)

In the panel, keep only the 12 control cities, and assign **at random** a "fake campaign" to 4 of them from `t = 18` onward: there is **no effect** to find. Repeat 300 times (seed 81) and count how often the DiD with clustered standard errors looks "significant" at 5%. (a) With the normal threshold $|t|>1.96$. (b) With the Student threshold with 11 degrees of freedom. (c) What do you conclude?

### Exercise 7.9 ⭐⭐ — An instrument by hand (section 7.4.3)

In a study, we observe: with the instrument ($Z=1$), 60% of the customers follow the account and average spend is \$52; without it ($Z=0$), 30% follow it and average spend is \$46. (a) Compute the Wald estimator. (b) What proportion of compliers can we estimate, and under which assumption? (c) If the instrument actually had a direct effect of \$1.5 on spend, how far off would the estimate be?

### Exercise 7.10 ⭐⭐⭐ — A proof (section 7.4.3)

Let $Z$ be binary with probability $q=\mathbb P(Z=1)$. (a) Show that

$$\operatorname{Cov}(Z,Y)=q(1-q)\big(\mathbb E[Y\mid Z=1]-\mathbb E[Y\mid Z=0]\big).$$

(b) Deduce that $\operatorname{Cov}(Z,Y)/\operatorname{Cov}(Z,T)$ is equal to the Wald ratio. (c) Check it numerically on `ch07-iv.csv`.

### Exercise 7.11 ⭐⭐⭐ — Mediation (section 7.1.7)

Go back to the simulation of 7.1.7 (randomized offer; mediator "code used"; motivation, which influences both the use of the code and spend). This time, **suppose that motivation is observed**. (a) Estimate the direct effect of the offer by adjusting for the code **and** motivation. (b) Deduce the indirect effect (through the code), and compare it with the true value $30\times\mathbb P(\text{code}\mid\text{offer})$. (c) Why does adjusting for the mediator work here and not in 7.1.7?

### Exercise 7.12 ⭐⭐⭐ — Critique of a study (section 7.4.7)

A colleague wants to estimate the effect of "visiting the shop" (treatment) on annual spend (outcome). As an instrument, they propose the **distance** between the customer's home and the shop. Discuss each of the three conditions for an instrument, propose a check or an adjustment for each, and say what we would be estimating if the instrument were valid.

## Solutions

### Solution 7.1

(a) Individual effects: A $+15$, B $+10$, C $+5$, D $+20$, E $+10$, F $+5$. ATT $=(15+10+5)/3=10$; ATU $=(20+10+5)/3=11.67$; ATE $=65/6=10.83$.

(b) Observed: treated (the $Y(1)$ of the first three) $75$, $50$ and $105$, mean $76.67$; untreated (the $Y(0)$ of the last three) $80$, $30$ and $90$, mean $66.67$; naive difference $=10$.

(c) $\mathbb E[Y(0)\mid T=1]=(60+40+100)/3=66.67$ and $\mathbb E[Y(0)\mid T=0]=66.67$: the selection bias is **zero** (by chance in this small example), so the naive difference equals the ATT (10). Let us check:

```python
ex1 = pd.DataFrame({"customer": ["A", "B", "C", "D", "E", "F"],
                    "y0": [60, 40, 100, 80, 30, 90], "y1": [75, 50, 105, 100, 40, 95], "offer": [1, 1, 1, 0, 0, 0]})
ex1["effect"] = ex1["y1"] - ex1["y0"]
obs = np.where(ex1.offer == 1, ex1.y1, ex1.y0)
print(f"ATE = {ex1.effect.mean():.2f}  ATT = {ex1.effect[ex1.offer == 1].mean():.2f}  ATU = {ex1.effect[ex1.offer == 0].mean():.2f}")
print(f"naive difference = {obs[ex1.offer == 1].mean() - obs[ex1.offer == 0].mean():.2f}")
print(f"selection bias = {ex1.y0[ex1.offer == 1].mean() - ex1.y0[ex1.offer == 0].mean():.2f}")
```
<!--output-->
```text
ATE = 10.83  ATT = 10.00  ATU = 11.67
naive difference = 10.00
selection bias = 0.00
```

The moral: a selection bias of **zero** is not impossible, but we can never know it without knowing the $Y(0)$ of the treated; the naive difference is therefore reliable only if we have a reason to believe that the selection is ignorable.

### Solution 7.2

(a) In each channel, the difference in proportions and its Wald interval:

```python
rows = []
for channel, g in customers.groupby("acquisition_channel"):
    t, u = g[g.welcome_offer == 1]["repurchase_12m"], g[g.welcome_offer == 0]["repurchase_12m"]
    diff = t.mean() - u.mean()
    se = np.sqrt(t.var() / len(t) + u.var() / len(u))
    rows.append({"channel": channel, "customers": len(g), "effect": diff, "CI95 low": diff - 1.96 * se, "CI95 high": diff + 1.96 * se})
print(pd.DataFrame(rows).round(3).to_string(index=False))

full = smf.logit("repurchase_12m ~ welcome_offer * C(acquisition_channel)", customers).fit(disp=0)
reduced = smf.logit("repurchase_12m ~ welcome_offer + C(acquisition_channel)", customers).fit(disp=0)
lr = 2 * (full.llf - reduced.llf)
print(f"\ntest of the offer x channel interaction (likelihood ratio, 2 df): p = {stats.chi2.sf(lr, 2):.4f}")
```
<!--output-->
```text
channel  customers  effect  CI95 low  CI95 high
   Shop        504   0.116     0.029      0.202
 Social        816   0.196     0.129      0.263
Website        680   0.042    -0.033      0.117

test of the offer x channel interaction (likelihood ratio, 2 df): p = 0.0105
```

The effect is $+19.6$ points on Social against $+4.2$ on the website, with wide intervals; the interaction test (likelihood ratio, chapter 2) gives $p\approx0.01$.

(b) What should you answer? **Caution.** This subgroup analysis is *exploratory*: if the owner had looked at five different breakdowns (channel, city, age, signup year…), the Bonferroni threshold would be $0.05/5=0.01$, which $p=0.0105$ does not pass (Volume I, section 3.5.5). And the experiment was **not sized** to detect differences between subgroups (each channel has only a few hundred customers per arm).

**The truth, revealed**: in the simulator, the effect of the offer is **the same** in the three channels (12.3 to 12.4 points, as you can check with the same integration as in 7.1.4); the observed gap is only a sampling fluctuation, of the kind that happens about one time in a hundred. The right answer: "it is a lead, not a conclusion; we can **confirm** it with a new experiment designed for that".

### Solution 7.3

(a) Recipients: $600\times0.5+200\times0.3=300+60=360$ repurchases out of $800$, or $45\%$. Non-recipients: $400\times0.4+800\times0.2=160+160=320$ repurchases out of $1{,}200$, or $26.7\%$.

(b) Overall, the e-mail is associated with **+18.3 points**; by area, with **+10 points** in each area. The overall gap **overstates** the effect, because the recipients are mostly town dwellers, who buy again more often anyway (here the direction is the opposite of the paradox in 7.1.6, but the mechanism is the same).

(c) If the area is a common cause of the sending and of repurchase, we must **adjust**: the standardized effect is $0.5\times10+0.5\times10=10$ points. If the area were a **consequence** of the e-mail (the e-mail would be pushing customers to move to town!), adjusting for it would be a mistake: the overall difference would become the total effect.

```python
ex3 = pd.DataFrame({"area": ["town", "town", "country", "country"], "mail": [1, 0, 1, 0],
                    "n": [600, 400, 200, 800], "rate": [0.5, 0.4, 0.3, 0.2]})
ex3["repurchases"] = ex3["n"] * ex3["rate"]
overall = ex3.groupby("mail")[["n", "repurchases"]].sum()
print("overall rate:", (overall.repurchases / overall.n).round(3).to_dict())
by_area = ex3.pivot(index="area", columns="mail", values="rate")
weights = ex3.groupby("area")["n"].sum() / ex3["n"].sum()
print("effect by area:", (by_area[1] - by_area[0]).round(2).to_dict(), "| weights:", weights.round(2).to_dict())
print("standardized effect:", round(((by_area[1] - by_area[0]) * weights).sum(), 3))
```
<!--output-->
```text
overall rate: {0: 0.267, 1: 0.45}
effect by area: {'country': 0.1, 'town': 0.1} | weights: {'country': 0.5, 'town': 0.5}
standardized effect: 0.1
```

### Solution 7.4

(a) $T$ acts directly (5) and through $M$ (which is $2T$ on average, and has a weight of 3 in $Y$): total effect $=5+3\times2=11$. (b) and (c):

```python
rng = np.random.default_rng(401)
n = 50_000
conf = rng.normal(size=n)                                      # confounder (named "conf" so as not to hide patsy's C())
T = (conf + rng.normal(size=n) > 0).astype(int)
M = 2 * T + rng.normal(size=n)
Y = 5 * T + 3 * M + 4 * conf + rng.normal(size=n)
K = T + Y + rng.normal(size=n)
df4 = pd.DataFrame({"Y": Y, "T": T, "M": M, "conf": conf, "K": K})
for name, f in [("∅", "Y ~ T"), ("{C}", "Y ~ T + conf"), ("{C, M}", "Y ~ T + conf + M"), ("{C, K}", "Y ~ T + conf + K")]:
    print(f"set {name:7s}: estimated effect of T = {smf.ols(f, df4).fit().params['T']:.2f}")
```
<!--output-->
```text
set ∅      : estimated effect of T = 15.50
set {C}    : estimated effect of T = 11.00
set {C, M} : estimated effect of T = 5.01
set {C, K} : estimated effect of T = 0.08
```

Only $\{C\}$ gives the **total** effect (11). Without adjustment, the **confounding** remains (15.5: $C$ pushes both $T$ and $Y$); with $\{C,M\}$, we remove the path through the mediator and measure the **direct** effect (5), which may be what we want but does not answer the question "what does $T$ do?"; with $\{C,K\}$, we condition on a common effect: the estimate collapses toward 0, **creating a bias**, even though $K$ looks like a "useful" covariate.

### Solution 7.5

(a) Number of treated per stratum: $0.2\times400=80$, $0.5\times400=200$, $0.8\times200=160$ (total 440); of controls: $320$, $200$, $40$ (total 560). Mean of the treated:

$$(80\times130+200\times150+160\times190)/440=160.9;$$

mean of the controls:

$$(320\times100+200\times115+40\times150)/560=108.9;$$

naive difference $=52.0$.

(b) Effects by stratum: $30$, $35$ and $40$; ATE $=(400\times30+400\times35+200\times40)/1000=34.0$.

(c) IPW: weights $1/e$ for the treated, $1/(1-e)$ for the controls. In each stratum, the total weight of the treated is $n$, and so is that of the controls; the pseudo-population therefore has the same composition in both groups. The ATE by IPW coincides with 34.

```python
ex5 = pd.DataFrame({"stratum": ["A", "B", "C"], "n": [400, 400, 200], "e": [0.2, 0.5, 0.8],
                    "m1": [130, 150, 190], "m0": [100, 115, 150]})
ex5["n1"], ex5["n0"] = ex5.n * ex5.e, ex5.n * (1 - ex5.e)
naive = (ex5.n1 * ex5.m1).sum() / ex5.n1.sum() - (ex5.n0 * ex5.m0).sum() / ex5.n0.sum()
ate = ((ex5.m1 - ex5.m0) * ex5.n).sum() / ex5.n.sum()
m1_ipw = (ex5.n1 * ex5.m1 / ex5.e).sum() / (ex5.n1 / ex5.e).sum()
m0_ipw = (ex5.n0 * ex5.m0 / (1 - ex5.e)).sum() / (ex5.n0 / (1 - ex5.e)).sum()
print(f"naive difference = {naive:.1f} | ATE by stratum = {ate:.1f} | ATE by IPW = {m1_ipw - m0_ipw:.1f}")
```
<!--output-->
```text
naive difference = 52.0 | ATE by stratum = 34.0 | ATE by IPW = 34.0
```

### Solution 7.6

(a)-(b) We redo the estimation of the score, then restrict:

```python
obs = pd.read_csv("data/ch07-observational.csv")
truth = pd.read_csv("data/ch07-observational-truth.csv")
d6 = obs.merge(truth, on="customer_id")
d6["ps"] = smf.logit("offer ~ age + C(channel) + engagement", d6).fit(disp=0).predict(d6)
true_ate = (d6.y1 - d6.y0).mean()

def ipw_ate(df):
    w = np.where(df.offer == 1, 1 / df.ps, 1 / (1 - df.ps))
    return (np.average(df.spend[df.offer == 1], weights=w[df.offer == 1])
            - np.average(df.spend[df.offer == 0], weights=w[df.offer == 0]))

restricted = d6[(d6.ps >= 0.1) & (d6.ps <= 0.9)]
true_ate_restricted = (restricted.y1 - restricted.y0).mean()
print(f"customers kept: {len(restricted)} out of {len(d6)} ({len(restricted) / len(d6):.1%})")
print(f"IPW, all customers        : {ipw_ate(d6):.2f}   (true ATE of the population: {true_ate:.2f})")
print(f"IPW, scores in [0.1, 0.9] : {ipw_ate(restricted):.2f}   (true ATE of this subsample: {true_ate_restricted:.2f})")
```
<!--output-->
```text
customers kept: 3778 out of 4000 (94.5%)
IPW, all customers        : 14.36   (true ATE of the population: 15.53)
IPW, scores in [0.1, 0.9] : 14.73   (true ATE of this subsample: 15.59)
```

(c) By restricting, we change the **target population**: we estimate the effect for the customers whose probability of the offer is neither very low nor very high (the "overlap" population), and no longer for everyone. Here, the difference is **tiny**: 94.5% of the customers remain, and the true ATE of the subsample (15.59) is almost that of the population (15.53), because the overlap was already good; the estimate moves from 14.36 to 14.73.

It would be much larger if we had to discard many of the customers: the true ATE of the subsample could then differ noticeably from that of the population, as soon as the effect varies with the score (here, it varies with the channel, and the channel influences the score). In every case, the estimate answers a slightly different question (that of the overlap population), which the report must **state explicitly**.

### Solution 7.7

(a) In levels: $(150-120)-(92-80)=30-12=18$ thousand dollars.

(b) In logarithms:

$$\ln(150/120)-\ln(92/80)=\ln1.25-\ln1.15=0.2231-0.1398=0.0833$$

(the code gives 0.0834, without the intermediate rounding), or a relative effect of about $+8.7\%$ ($e^{0.0833}-1$). The treated cities grew by $25\%$, the controls by $15\%$. Without the campaign, the treated cities would have grown by $15\%$ too, to $138$, which gives an effect of $150-138=12$ thousand, not 18.

(c) If revenue moves in **percentage** terms, parallel trends are plausible **in logarithms**: the effect of 18 thousand in levels overstates the real effect. It assumes that the treated cities, which are bigger, would have grown by $12$ thousand like the small ones, whereas a growth of $15\%$ on 120 is $18$: the "natural" rise of large cities is bigger in levels.

```python
c_b, c_a, t_b, t_a = 80, 92, 120, 150
print(f"DiD in levels: {(t_a - t_b) - (c_a - c_b)} | DiD in logs: {np.log(t_a / t_b) - np.log(c_a / c_b):.4f} (or {np.exp(np.log(t_a / t_b) - np.log(c_a / c_b)) - 1:+.1%})")
print(f"multiplicative counterfactual for the treated cities: {t_b * c_a / c_b:.0f}  -> effect {t_a - t_b * c_a / c_b:.0f}")
```
<!--output-->
```text
DiD in levels: 18 | DiD in logs: 0.0834 (or +8.7%)
multiplicative counterfactual for the treated cities: 138  -> effect 12
```

### Solution 7.8

```python
controls = panel[panel["treated_group"] == 0]
cities = controls["city"].unique()
rng = np.random.default_rng(81)
t_stats = []
for _ in range(300):
    fake = set(rng.choice(cities, 4, replace=False))
    d8 = controls.assign(camp=(controls["city"].isin(fake) & (controls["t"] >= 18)).astype(int))
    m = smf.ols("np.log(orders) ~ camp + C(city) + C(t)", d8).fit(cov_type="cluster", cov_kwds={"groups": d8["cid"]})
    t_stats.append(m.params["camp"] / m.bse["camp"])
t_stats = np.array(t_stats)
print(f"normal threshold 1.96       : {np.mean(np.abs(t_stats) > 1.96):.1%} of 'discoveries'")
print(f"Student threshold (11 df)   : {np.mean(np.abs(t_stats) > stats.t.ppf(0.975, 11)):.1%} of 'discoveries'")
```
<!--output-->
```text
normal threshold 1.96       : 8.0% of 'discoveries'
Student threshold (11 df)   : 4.7% of 'discoveries'
```

(a)-(b) With the normal threshold, the test "discovers" an effect where there is none in about 8% of the simulations instead of the advertised 5%; with the Student threshold with 11 degrees of freedom, the rate falls back to nearly 5% (4.7%).

(c) When the number of clusters (here 12 cities, 4 of them "treated") is small, clustered standard errors are **too optimistic** and the normal threshold is too lenient: we get too many false positives. Remedies: a Student threshold with few degrees of freedom, a cluster bootstrap, or permutation tests (Volume I, section 3.7). The last of these is exactly what we have just done, since the distribution of the "fake" effect is the reference distribution of a permutation test.

### Solution 7.9

(a) $\hat\beta=\dfrac{52-46}{0.60-0.30}=\dfrac{6}{0.3}=20$ dollars.

(b) The share of **compliers** is $\pi=0.60-0.30=30\%$ (under monotonicity): the effect of \$20 is the effect **for these 30%** of customers.

(c) The observed reduced form (6) would contain a direct effect $\gamma_Z=1.5$, which does not go through following the account: only $6-1.5=4.5$ would come from following. The real effect would be $4.5/0.3=15$ dollars, and the estimate of \$20 would be too high by $\gamma_Z/\pi=1.5/0.3=5$ dollars.

```python
pi, rho = 0.60 - 0.30, 52 - 46
print(f"Wald = {rho / pi:.1f} | real effect if the direct effect is 1.5: {(rho - 1.5) / pi:.1f} | bias = {1.5 / pi:.1f}")
```
<!--output-->
```text
Wald = 20.0 | real effect if the direct effect is 1.5: 15.0 | bias = 5.0
```

### Solution 7.10

(a) Since $Z\in\{0,1\}$, we have $\operatorname{Cov}(Z,Y)=\mathbb E[ZY]-\mathbb E[Z]\,\mathbb E[Y]$. Let $\mu_z=\mathbb E[Y\mid Z=z]$. Then $\mathbb E[ZY]=q\,\mu_1$ and $\mathbb E[Y]=q\,\mu_1+(1-q)\,\mu_0$. So

$$\operatorname{Cov}(Z,Y)=q\,\mu_1-q\big(q\mu_1+(1-q)\mu_0\big)=q(1-q)(\mu_1-\mu_0).$$

(b) The same formula holds with $T$ in place of $Y$; in the ratio, the factor $q(1-q)$ **cancels**, and what remains is the Wald ratio:

$$\dfrac{\mathbb E[Y\mid Z=1]-\mathbb E[Y\mid Z=0]}{\mathbb E[T\mid Z=1]-\mathbb E[T\mid Z=0]}.$$

(c) Check:

```python
iv_data = pd.read_csv("data/ch07-iv.csv")
z, tt, yy = iv_data["reminder"].to_numpy(float), iv_data["follows_account"].to_numpy(float), iv_data["spend"].to_numpy()
q = z.mean()
cov_zy, cov_zt = np.cov(z, yy, ddof=0)[0, 1], np.cov(z, tt, ddof=0)[0, 1]
rho = yy[z == 1].mean() - yy[z == 0].mean()
pi = tt[z == 1].mean() - tt[z == 0].mean()
print(f"Cov(Z,Y) = {cov_zy:.4f}  vs  q(1-q) x rho = {q * (1 - q) * rho:.4f}")
print(f"Cov(Z,Y)/Cov(Z,T) = {cov_zy / cov_zt:.4f}  |  Wald ratio rho/pi = {rho / pi:.4f}")
```
<!--output-->
```text
Cov(Z,Y) = 2.2000  vs  q(1-q) x rho = 2.2000
Cov(Z,Y)/Cov(Z,T) = 23.6563  |  Wald ratio rho/pi = 23.6563
```

### Solution 7.11

(a)-(b) We reuse the simulation of 7.1.7 (same seed), but with motivation in the regression:

```python
rng = np.random.default_rng(71)
n = 100_000
motivation = rng.normal(size=n)
offer = rng.integers(0, 2, n)
code_if_offer = rng.random(n) < 1 / (1 + np.exp(-(0.4 + 0.9 * motivation)))
code = offer * code_if_offer
spend = 100 + 8 * offer + 30 * code + 20 * motivation + rng.normal(0, 25, n)
d11 = pd.DataFrame({"spend": spend, "offer": offer, "code": code, "motivation": motivation})

total = smf.ols("spend ~ offer", d11).fit().params["offer"]
direct = smf.ols("spend ~ offer + code + motivation", d11).fit().params["offer"]
print(f"estimated total effect (offer alone)                : {total:.2f}")
print(f"estimated direct effect (offer + code + motivation) : {direct:.2f}   (true: 8)")
print(f"indirect effect = total - direct = {total - direct:.2f}   (true: 30 x {code_if_offer.mean():.2f} = {30 * code_if_offer.mean():.2f})")
```
<!--output-->
```text
estimated total effect (offer alone)                : 25.62
estimated direct effect (offer + code + motivation) : 8.27   (true: 8)
indirect effect = total - direct = 17.35   (true: 30 x 0.58 = 17.47)
```

(c) In 7.1.7, motivation was **hidden**: conditioning on the mediator opened a biased path,

$$\text{offer}\to\text{code}\leftarrow\text{motivation}\to\text{spend}$$

(the code is a common effect of the offer and of motivation). When motivation is **observed and included**, this path is blocked, and the offer coefficient becomes the **direct** effect again. The moral: mediation analysis requires controlling for **all** the confounders between the mediator and the outcome. This is an extra assumption, more demanding than for the total effect (which needs none of this kind in a randomized experiment).

### Solution 7.12

There is no code here: this is a critical analysis.

*Relevance*: distance must really influence visits (plausible: the farther away people live, the less they come); we **check** it with the first stage and its $F$ statistic.

*Independence*: customers **choose** where to live, and this choice depends on income, lifestyle and age: distance is not drawn at random. Well-off town dwellers may live near the center, where the shop is, and spend more for that reason: the instrument is correlated with a confounder. We can reduce the problem by **adjusting** for the observed socio-economic variables and for the city, but never completely.

*Exclusion*: distance must affect spend **only** through visits to the shop; yet it can affect spend in other ways (a customer who lives far away buys more online, or makes bigger purchases per trip). We can look for **plausibility checks** (the effect of distance on online spend should be zero among those who never visit the shop) without being able to prove exclusion.

*What we would estimate if the instrument were valid*: the average effect of visiting the shop for the **compliers**, that is, the customers whose visits **depend** on distance (those who would come if they lived nearby and would not if they lived far away): not for the regulars, nor for those who would never come. For a continuous variable such as distance, the interpretation is a weighted average of such effects, harder to put into words.
