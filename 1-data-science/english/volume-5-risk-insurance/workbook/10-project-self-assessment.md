# Volume project and self-assessment — exercises and applications

> 🧭 This workbook chapter closes Volume V. It contains the **volume project**: build the **tariff of a car insurance product** for the mutual insurer, from the dataset to the report, **validating** each step out of time and writing the **regulatory notes** that would accompany the model; a **variant** applies the same approach to a **credit score**. It asks for no new concept: each step rests on a chapter of the book. Then comes the **self-assessment** (forty questions).

## Volume project

### P.1 The brief

The mutual insurer is preparing its **2025 tariff** for car insurance. The technical department sets six requirements:

1. **A readable tariff**: a premium = a base premium × a few coefficients (age, zone, use...) that the advisers can explain.
2. **A tariff validated out of time**: the model is fitted on 2022–2023 and judged on 2024, never on its own data.
3. **A balanced tariff**: the expected loss ratio (claims over premiums) must be close to the target (72%), so that the premiums as a whole cover claims, expenses and margin.
4. **A robust tariff**: we know the effect of higher inflation or a higher frequency, and the capital needed to absorb a bad year.
5. **A tariff we can justify**: permitted features, no dubious proxy, documentation, an independent validation opinion.
6. **An honest tariff**: we say what the model does not know.

The method follows eight steps, each one supported by a chapter of the book:

| Step | Question | Chapter of the book |
|---|---|---|
| P.2 Audit and split | Are the data sound? How do we validate out of time? | 2.1, 2.2 |
| P.3 Frequency | How many claims per policy-year? | 2.1, 2.4 |
| P.4 Severity | How much does a claim cost? What do we do with the large ones? | 2.1, 6.2 |
| P.5 Pure premium and validation | Does the pure premium rank the policies well? | 2.2 |
| P.6 From model to tariff | Which gross premiums, which coefficients? | 2.2, 2.4 |
| P.7 Robustness and capital | What happens if the year is bad? | 3.1, 3.2, 4.2 |
| P.8 Regulatory notes | Can the model be documented, is it fair, can it be validated? | 3.4, 4.2 |
| P.9 The report | Can we publish this tariff? | all |

> 📦 **The data.** `data/auto_policies.csv` (100,000 policy-year rows, 2022 to 2024) and `data/auto_claims.csv` (one claim per row). They are **simulated**: the truth is programmed (docstring of `build/risk_data5.py`) and we will reveal it at the end of the study. They contain no protected feature (sex, origin...).

### P.2 Step 1: audit the data and split out of time

First we check what we have: volumes per year, exposures, observed frequency, inconsistent values. Then we **split in time**: 2022 and 2023 to fit, 2024 to judge (Volume III, section 1.1).

```python
import numpy as np, pandas as pd, statsmodels.api as sm, statsmodels.formula.api as smf
import warnings; warnings.filterwarnings("ignore")

pol = pd.read_csv("data/auto_policies.csv")
clm = pd.read_csv("data/auto_claims.csv")
audit = pol.groupby("year").agg(rows=("policy_id", "size"), exposure=("exposure", "sum"), claims=("n_claims", "sum"))
audit["frequency"] = (audit["claims"] / audit["exposure"]).round(4)
print(audit.round(0).astype({"rows": int, "exposure": int, "claims": int}).assign(frequency=audit["frequency"]))
print("rows in the claims file == sum of n_claims:", len(clm) == pol["n_claims"].sum())
print("exposures outside (0, 1]:", int(((pol["exposure"] <= 0) | (pol["exposure"] > 1)).sum()))
```
<!--output-->
```text
       rows  exposure  claims  frequency
year                                    
2022  30244     26200    1679     0.0641
2023  32741     28321    1907     0.0673
2024  37015     32081    2136     0.0666
rows in the claims file == sum of n_claims: True
exposures outside (0, 1]: 0
```

> ✅ **Key takeaways.** The frequency is **stable** from one year to the next (around 6.6%): this is what allows us to judge on 2024 a model fitted on 2022–2023. The **severity**, on the other hand, drifts with inflation: we come back to it in P.4.

We also group the continuous features into **classes** (age, vehicle age, bonus-malus). The classes are business choices, which we document; they make the tariff readable and capture the nonlinear effects.

```python
pol["age_class"] = pd.cut(pol["driver_age"], [17, 24, 34, 49, 64, 70, 120], labels=["18-24", "25-34", "35-49", "50-64", "65-70", "71+"]).astype(str)
pol["veh_class"] = pd.cut(pol["vehicle_age"], [-1, 2, 5, 10, 30], labels=["0-2", "3-5", "6-10", "11+"]).astype(str)
pol["bm_class"] = pd.cut(pol["bonus_malus"], [0, 60, 80, 100, 200], labels=["<=60", "61-80", "81-100", ">100"]).astype(str)
clm = clm.merge(pol.drop(columns=["year", "exposure", "n_claims"]), on="policy_id", how="left")
fit_set = pol[pol["year"] <= 2023].copy()
test = pol[pol["year"] == 2024].copy()
print("rows for fitting:", len(fit_set), "| rows for testing:", len(test))
```
<!--output-->
```text
rows for fitting: 62985 | rows for testing: 37015
```

### P.3 Step 2: the frequency

The frequency follows a Poisson distribution whose mean is proportional to the **exposure** (the time during which the policy is at risk): this is the **offset** $\ln(\text{exposure})$ of the GLM (Volume II, section 2.3; book, 2.1). We compare with a baseline, the constant mean frequency.

```python
formula_f = "n_claims ~ C(age_class) + C(zone) + C(bm_class) + power + C(use) + C(fuel) + C(veh_class)"
mod_f = smf.glm(formula_f, data=fit_set, family=sm.families.Poisson(), offset=np.log(fit_set["exposure"])).fit()
print("Pearson dispersion:", round(mod_f.pearson_chi2 / mod_f.df_resid, 3))

def poisson_deviance(y, mu):
    y, mu = np.asarray(y, float), np.asarray(mu, float)
    return 2 * (np.where(y > 0, y * np.log(np.where(y > 0, y / mu, 1.0)), 0) - (y - mu)).sum()

mu_test = mod_f.predict(test, offset=np.log(test["exposure"]))
mu_ref = (fit_set["n_claims"].sum() / fit_set["exposure"].sum()) * test["exposure"]
print("test deviance: model", round(poisson_deviance(test["n_claims"], mu_test)), "| baseline", round(poisson_deviance(test["n_claims"], mu_ref)))
print("claims predicted for 2024:", round(mu_test.sum()), "| observed:", int(test["n_claims"].sum()))
```
<!--output-->
```text
Pearson dispersion: 1.028
test deviance: model 12056 | baseline 12226
claims predicted for 2024: 2109 | observed: 2136
```

A Pearson dispersion close to 1 tells us that a Poisson is enough **at the level of the policy** (the unobserved heterogeneity exists, but its variance is small next to the mean when the annual frequency is 6.6%); it matters more at the level of a **portfolio** (step P.7).

```python
rel_f = np.exp(mod_f.params).round(3)
rel_f = rel_f[rel_f.index != "Intercept"]
print(rel_f.to_string())
```
<!--output-->
```text
C(age_class)[T.25-34]         0.559
C(age_class)[T.35-49]         0.516
C(age_class)[T.50-64]         0.554
C(age_class)[T.65-70]         0.578
C(age_class)[T.71+]           0.692
C(zone)[T.Zone B]             1.057
C(zone)[T.Zone C]             1.122
C(zone)[T.Zone D]             1.229
C(zone)[T.Zone E]             1.501
C(zone)[T.Zone F]             1.543
C(bm_class)[T.81-100]         1.117
C(bm_class)[T.<=60]           0.912
C(bm_class)[T.>100]           1.300
C(use)[T.professional]        1.152
C(fuel)[T.gasoline]           0.968
C(fuel)[T.hybrid_electric]    0.904
C(veh_class)[T.11+]           0.790
C(veh_class)[T.3-5]           0.922
C(veh_class)[T.6-10]          0.863
power                         1.058
```

**Reading.** The coefficients are **multipliers** of the frequency of the reference level (18 to 24 years old, zone A, bonus-malus from 61 to 80, private use, diesel, new vehicle). A driver aged 35 to 49 has a frequency of about half (0.52) that of a young driver; zone F weighs 1.54 against 1 for zone A; professional use adds 15%. The programmed truth (docstring of `build/risk_data5.py`) gave a ratio of 1.73 between young drivers and adults (that is, 0.58 in this direction) and of 1.65 between zones F and A: the model recovers the order of magnitude, with the estimation error we expect on 63,000 rows.

### P.4 Step 3: the severity and the large claims

A claim costs a few thousand dollars on average, but some bodily injury claims cost several hundred thousand: the mean is **pulled up by the tail**. So we split the cost in two: a part **capped** at \$100,000, which we model, and the part **above it**, which we pool through a single **large-claims coefficient** (book, 2.1 and 6.2). Let us first look at how the tail behaves from one year to the next.

```python
CAP = 100_000
clm["capped_cost"] = clm["amount"].clip(upper=CAP)
clm["excess_cost"] = clm["amount"] - clm["capped_cost"]
expo_year = pol.groupby("year")["exposure"].sum()
by_year = clm.groupby("year").agg(claims=("amount", "size"), large=("amount", lambda m: int((m > CAP).sum())), excess=("excess_cost", "sum"))
by_year["excess_per_policy_year"] = (by_year["excess"] / expo_year).round(1)
print(by_year[["claims", "large", "excess_per_policy_year"]])
```
<!--output-->
```text
      claims  large  excess_per_policy_year
year                                       
2022    1679     28                   187.4
2023    1907     29                   240.4
2024    2136     28                    84.8
```

The **number** of large claims is stable, but their **cost per policy-year** varies by a factor of almost three: the tail is volatile, and that is what makes the severity hard to estimate.

We also bring the amounts to a **common price level**: costs increase over time, so a 2022 claim is "cheaper" than a 2024 claim. Can we estimate this **trend** on the fitting years? Let us try, without touching 2024.

```python
clm_fit = clm[clm["year"] <= 2023]
trend = smf.glm("capped_cost ~ year", data=clm_fit, family=sm.families.Gamma(sm.families.links.Log())).fit()
ci = np.exp(trend.conf_int().loc["year"])
print("estimated trend:", round(float(np.exp(trend.params["year"])) - 1, 3), "| 95% interval: [", round(ci[0] - 1, 3), ",", round(ci[1] - 1, 3), "]")
infl = 1.04      # assumption used: external index of claim costs (the programmed truth is also 0.04)
clm["cost_2024"] = clm["capped_cost"] * infl ** (2024 - clm["year"])
clm["excess_2024"] = clm["excess_cost"] * infl ** (2024 - clm["year"])
clm_fit = clm[clm["year"] <= 2023]
```
<!--output-->
```text
estimated trend: -0.092 | 95% interval: [ -0.239 , 0.085 ]
```

Two years of noisy claims are not enough to measure a trend: the **interval is wide** and contains absurd values. So we use an **external index** (a written assumption, to be documented in the file), as an actuary would.

It remains to choose the **complexity of the severity model**. We compare three candidates by their Gamma deviance, fitting on 2022 and judging on 2023 (the 2024 test stays untouched).

```python
def gamma_deviance(y, mu):
    y, mu = np.asarray(y, float), np.asarray(mu, float)
    return 2 * (-np.log(y / mu) + (y - mu) / mu).sum()

candidates = {"constant": "cost_2024 ~ 1", "zone + power": "cost_2024 ~ C(zone) + power",
              "full": "cost_2024 ~ C(age_class) + C(zone) + power + C(use) + C(veh_class)"}
c22, c23 = clm[clm["year"] == 2022], clm[clm["year"] == 2023]
devs = {}
for name, f in candidates.items():
    m = smf.glm(f, data=c22, family=sm.families.Gamma(sm.families.links.Log())).fit()
    devs[name] = round(gamma_deviance(c23["cost_2024"], m.predict(c23)))
print(devs)
# parsimony rule: we only add complexity if the deviance falls by at least 1%
choice = next(name for name in candidates if devs[name] <= 1.01 * min(devs.values()))
mod_s = smf.glm(candidates[choice], data=clm_fit, family=sm.families.Gamma(sm.families.links.Log())).fit()
print("severity model chosen:", choice, "| mean capped severity (2024 prices):", round(mod_s.predict(clm_fit).mean()))
```
<!--output-->
```text
{'constant': 2837, 'zone + power': 2834, 'full': 2815}
severity model chosen: constant | mean capped severity (2024 prices): 5538
```

The three deviances differ by less than 1%: no added complexity **stands out from the noise**. The parsimony rule keeps the **constant**: the severity is **pooled**, and the segmentation of the tariff rests on the frequency.

> ⚠️ **Pitfall.** With a few thousand claims, a rich severity model **does not always beat a constant mean**: the estimated coefficients are noise, and we pay for that noise out of time. In practice, many tariffs pool the severity and segment mostly the **frequency**, which is far easier to estimate.

### P.5 Step 4: the pure premium and its out-of-time validation

The **pure premium** of a policy is the expected value of its annual claims cost: predicted frequency × predicted capped severity × (1 + large-claims coefficient). The coefficient is the ratio of the excess to the capped cost over the fitting years, at 2024 prices. We first validate the **capped** part, which carries most of the signal, then we look at the large claims separately.

```python
large_coef = clm_fit["excess_2024"].sum() / clm_fit["cost_2024"].sum()
sev_test = mod_s.predict(test.assign(cost_2024=1.0))
test["capped_premium"] = mu_test.values * sev_test.values
test["pure_premium"] = test["capped_premium"] * (1 + large_coef)
clm24 = clm[clm["year"] == 2024]
test["capped_actual"] = test["policy_id"].map(clm24.groupby("policy_id")["capped_cost"].sum()).fillna(0.0)
test["actual_cost"] = test["policy_id"].map(clm24.groupby("policy_id")["amount"].sum()).fillna(0.0)
print("large-claims coefficient:", round(large_coef, 3))
print("capped cost per policy-year: predicted", round(test["capped_premium"].sum() / test["exposure"].sum(), 1), "| actual", round(test["capped_actual"].sum() / test["exposure"].sum(), 1))
print("total cost per policy-year: predicted", round(test["pure_premium"].sum() / test["exposure"].sum(), 1), "| actual", round(test["actual_cost"].sum() / test["exposure"].sum(), 1))
```
<!--output-->
```text
large-claims coefficient: 0.624
capped cost per policy-year: predicted 364.1 | actual 342.7
total cost per policy-year: predicted 591.3 | actual 427.5
```

**Reading.** On the capped part, the prediction is close to reality: \$364 predicted against \$343 per policy-year, a gap of 6%. The **total** cost is much further off (\$591 predicted against \$428) for a single reason: in 2024, the large claims cost \$85 per policy-year, whereas the two previous years had cost \$187 and \$240. This is not a model error, it is the **volatility of the tail**: a single validation year does not allow us to judge the large-claims coefficient.

Next we judge the **ranking** of the capped part: we sort the policies by **annual** pure premium (the premium divided by the exposure: otherwise we would mostly be ranking contract durations), we group them into deciles of exposure and compare the actual cost with the predicted cost (lift curve), then we summarize with a **Gini coefficient** of the ordered Lorenz curve (book, 2.2).

```python
def decile_table(df, score, actual, k=10):
    d = df.assign(rate=df[score] / df["exposure"]).sort_values("rate")      # we sort by annual premium
    d["decile"] = np.minimum((d["exposure"].cumsum() / d["exposure"].sum() * k).astype(int), k - 1) + 1
    t = d.groupby("decile").agg(expo=("exposure", "sum"), predicted=(score, "sum"), actual=(actual, "sum"))
    return t.assign(ratio=t["actual"] / t["predicted"])

def lorenz_gini(df, score, actual):
    d = df.assign(rate=df[score] / df["exposure"]).sort_values("rate")
    x = np.r_[0, (d["exposure"].cumsum() / d["exposure"].sum()).values]
    y = np.r_[0, (d[actual].cumsum() / d[actual].sum()).values]
    return 1 - 2 * np.trapezoid(y, x)

dec = decile_table(test, "capped_premium", "capped_actual")
print(dec["ratio"].round(2).to_dict())
print("Gini of the capped premium (2024):", round(lorenz_gini(test, "capped_premium", "capped_actual"), 3))
```
<!--output-->
```text
{1: 0.84, 2: 0.98, 3: 0.94, 4: 1.05, 5: 0.91, 6: 1.0, 7: 0.95, 8: 0.86, 9: 0.96, 10: 0.93}
Gini of the capped premium (2024): 0.173
```

**Reading.** The Gini of 0.17 is modest, and that is normal: a claims cost is dominated by **chance** (94.5% of the policies have no claim during the year), so the signal to be ranked is weak next to the noise. The actual/predicted ratios by decile differ from 1 by at most 16%; these gaps do not exceed the noise simulated below.

A decile is a small sample (roughly 140 to 350 claims): its actual/predicted ratio fluctuates by **plus or minus 20%** around 1 by pure chance. To know whether a gap is noise, we **simulate** it: we replay the cost of each decile 300 times with the observed costs and the predicted frequency (book, 2.2).

```python
rng0 = np.random.default_rng(7)
capped_costs = clm_fit["cost_2024"].values
sim = []
for k in range(1, 11):
    lam_k = dec.loc[k, "predicted"] / capped_costs.mean()          # mean number of claims in the decile
    cost_k = np.array([rng0.choice(capped_costs, rng0.poisson(lam_k)).sum() for _ in range(300)])
    sim.append(cost_k.std() / cost_k.mean())
print("typical relative gap due to chance, by decile:", np.round(sim, 2))
```
<!--output-->
```text
typical relative gap due to chance, by decile: [0.25 0.23 0.22 0.22 0.22 0.2  0.2  0.18 0.16 0.15]
```

The typical noise of a decile goes from **15 to 25%**: the gaps in the previous table are therefore **compatible with chance**. A tariff is not judged decile by decile on one year; we look at the overall ranking (Gini), the overall calibration and the trend over several years.

Finally, we compare with a **more flexible alternative**, a gradient boosting model with a Poisson loss on the frequency alone (Volume III, section 2.4), to check that the GLM leaves no signal on the table.

```python
import lightgbm as lgb
num_vars = ["driver_age", "vehicle_age", "power", "bonus_malus", "license_years"]
Xa = pd.concat([fit_set[num_vars], pd.get_dummies(fit_set[["zone", "use", "fuel"]], dtype=float)], axis=1)
Xt = pd.concat([test[num_vars], pd.get_dummies(test[["zone", "use", "fuel"]], dtype=float)], axis=1)
gbm = lgb.LGBMRegressor(objective="poisson", n_estimators=150, learning_rate=0.03, num_leaves=6, min_child_samples=300,
                        subsample=0.8, subsample_freq=1, random_state=0, verbose=-1)
gbm.fit(Xa, fit_set["n_claims"] / fit_set["exposure"], sample_weight=fit_set["exposure"])
mu_gbm = gbm.predict(Xt) * test["exposure"].values
print("Poisson test deviance: GLM", round(poisson_deviance(test["n_claims"], mu_test)), "| boosting", round(poisson_deviance(test["n_claims"], mu_gbm)))
test = test.assign(freq_glm=mu_test.values, freq_gbm=mu_gbm)
print("Gini of the frequency (2024): GLM", round(lorenz_gini(test, "freq_glm", "n_claims"), 3), "| boosting", round(lorenz_gini(test, "freq_gbm", "n_claims"), 3))
```
<!--output-->
```text
Poisson test deviance: GLM 12056 | boosting 12073
Gini of the frequency (2024): GLM 0.152 | boosting 0.143
```

**Reading.** Boosting does no better than the GLM (deviance 12,073 against 12,056, Gini 0.143 against 0.152): the tariff has **not missed any signal**, and the GLM keeps the advantage of being **readable**. This is the result we expect here: the programmed truth is log-linear.

### P.6 Step 5: from the model to the tariff

The gross premium adds **expenses** (acquisition, administration) and a **margin** to the pure premium. With 25% expenses and a 3% margin, both computed on the gross premium: $\text{premium} = \dfrac{\text{pure premium}}{1-0.25-0.03}$, that is, a target loss ratio of 72% (book, 2.2). We check this ratio on 2024, **without** the large claims and then **with** them, and we look at the **spread** of the premiums (premiums that are too uneven drive away the good risks).

```python
EXPENSES, MARGIN = 0.25, 0.03
test["premium"] = test["pure_premium"] / (1 - EXPENSES - MARGIN)
lr_capped = test["capped_actual"].sum() / (test["capped_premium"].sum() / (1 - EXPENSES - MARGIN))
lr_total = test["actual_cost"].sum() / test["premium"].sum()
print("target loss ratio: 0.72 | achieved in 2024 without large claims:", round(lr_capped, 3), "| with large claims:", round(lr_total, 3))
ap = test["premium"] / test["exposure"]
print("annualized premium: min", round(ap.min()), "| median", round(ap.median()), "| max", round(ap.max()), "| max/min ratio", round(ap.max() / ap.min(), 1))
```
<!--output-->
```text
target loss ratio: 0.72 | achieved in 2024 without large claims: 0.678 | with large claims: 0.521
annualized premium: min 351 | median 747 | max 3289 | max/min ratio 9.4
```

**Reading.** Without the large claims, the ratio achieved (0.68) is close to the target of 0.72 (the gap reflects the 6% of the capped part). With the large claims, it falls to 0.52, for the reason we have already seen: 2024 was a good year for the tail. The annualized premiums go from \$351 to \$3,289 (median \$747): a ratio of 9.4 between the most and the least expensive, a spread that the sales department will have to find acceptable.

A tariff is published as **rounded coefficients**: each level receives a multiplier relative to the reference level, rounded to two decimals, and then we rebalance the base premium so that the **total of the premiums stays the same**.

```python
rel = np.exp(mod_f.params).drop("Intercept")
rel_rounded = rel.round(2)
print("coefficients (extracts):", rel_rounded.loc[[i for i in rel_rounded.index if "Zone F" in i or "professional" in i]].to_dict())
print("largest gap due to rounding:", round((rel_rounded / rel - 1).abs().max(), 3))
```
<!--output-->
```text
coefficients (extracts): {'C(zone)[T.Zone F]': 1.54, 'C(use)[T.professional]': 1.15}
largest gap due to rounding: 0.009
```

> ⚠️ **Pitfall.** Rounding is an act of **pricing**: a gap of 0.5 points on a coefficient moves the premium of thousands of customers. We measure it (less than 1% here) and we rebalance; we do not ignore it.

### P.7 Step 6: robustness and capital

A premium that is sufficient **on average** does not tell us what happens in **a bad year**. We simulate the annual claims cost of the 2025 portfolio (with the same exposure as in 2024). The number of claims is **negative binomial**, and its variance adds up three sources: the Poisson randomness, the unobserved heterogeneity between policies (variance 0.4, programmed truth) and a **common shock** of 5% that hits all the policies at once (an assumption). The cost of each claim is drawn from the observed costs, restated at the **2025 price level** (book, 2.1; collective risk model). We compare two situations: **without reinsurance**, and with an **excess of loss treaty** that pays, for each claim, the part above \$250,000 in exchange for a premium equal to 135% of the expected ceded cost (an example loading; book, 6.2 and 6.3).

```python
rng = np.random.default_rng(2025)
lam = test["freq_glm"].sum()                                  # mean number of claims in 2025 (same exposure)
theta, COMMON_SHOCK, RETENTION, REINS_LOADING = 0.4, 0.05, 250_000, 1.35
var_n = lam + theta * (test["freq_glm"] ** 2).sum() + (COMMON_SHOCK * lam) ** 2
print("number of claims in 2025: mean", round(lam), "| standard deviation", round(var_n ** 0.5), "| of which Poisson alone", round(lam ** 0.5))
total_premium = test["premium"].sum() * infl                  # 2025 premium = indexed 2024 tariff: a simple assumption

def simulate(freq_mult=1.0, extra_infl=0.0, n_sim=3000, seed=11):
    r = np.random.default_rng(seed)
    m_, v_ = lam * freq_mult, lam * freq_mult + theta * (test["freq_glm"] ** 2).sum() * freq_mult ** 2 + (COMMON_SHOCK * lam * freq_mult) ** 2
    nb = r.negative_binomial(m_ ** 2 / (v_ - m_), m_ / v_, n_sim)
    cs = clm["amount"].values * (infl + extra_infl) ** (2025 - clm["year"].values)
    gross = np.empty(n_sim); net = np.empty(n_sim)
    for i, k in enumerate(nb):
        c = r.choice(cs, k)
        gross[i], net[i] = c.sum(), np.minimum(c, RETENTION).sum()
    mean_ceded = lam * freq_mult * np.maximum(cs - RETENTION, 0).mean()
    return gross, net + REINS_LOADING * mean_ceded            # net cost = retained + reinsurance premium

gross, net = simulate()
for name, x in [("without reinsurance", gross), ("with excess of loss", net)]:
    print(f"{name:20s} mean ${x.mean()/1e6:5.2f}M | 99.5% quantile ${np.quantile(x, 0.995)/1e6:5.2f}M | capital (99.5% - mean) ${(np.quantile(x, 0.995) - x.mean())/1e6:5.2f}M")
```
<!--output-->
```text
number of claims in 2025: mean 2109 | standard deviation 115 | of which Poisson alone 46
without reinsurance  mean $17.57M | 99.5% quantile $25.60M | capital (99.5% - mean) $ 8.03M
with excess of loss  mean $18.79M | 99.5% quantile $22.29M | capital (99.5% - mean) $ 3.50M
```

**Reading.** At the 99.5% quantile, the annual claims cost is about \$25.6M for a mean of \$17.6M: the **risk capital** (the difference) is \$8.0M without reinsurance and \$3.5M with the excess of loss treaty, which costs about \$1.2M more on average (the reinsurance premium, loaded at 135%). The treaty **stabilizes**: it cuts the capital by more than half for an average extra cost of about 7%.

Then we **worsen** the assumptions: severity inflation 6 points higher, frequency 15% higher. We compare the resulting loss ratios (cost net of reinsurance), on average and at the 99.5% quantile.

```python
for name, fm, ei in [("central", 1.0, 0.0), ("inflation +6 pts", 1.0, 0.06), ("frequency +15%", 1.15, 0.0), ("both", 1.15, 0.06)]:
    g_, n_ = simulate(fm, ei)
    print(f"{name:18s} mean net loss ratio {n_.mean()/total_premium:.3f} | net, at the 99.5% quantile {np.quantile(n_, 0.995)/total_premium:.3f} | without reinsurance: {np.quantile(g_, 0.995)/total_premium:.3f}")
```
<!--output-->
```text
central            mean net loss ratio 0.686 | net, at the 99.5% quantile 0.813 | without reinsurance: 0.934
inflation +6 pts   mean net loss ratio 0.775 | net, at the 99.5% quantile 0.910 | without reinsurance: 1.050
frequency +15%     mean net loss ratio 0.788 | net, at the 99.5% quantile 0.936 | without reinsurance: 1.063
both               mean net loss ratio 0.891 | net, at the 99.5% quantile 1.049 | without reinsurance: 1.194
```

**Reading.** In the central scenario, the mean net cost represents 69% of the premiums, and 81% at the 99.5% quantile. If inflation is 6 points higher **and** the frequency 15% higher, the mean ratio rises to 89% and exceeds 100% at the 99.5% quantile (105% with the treaty, 119% without): the mutual insurer loses money in bad years. These scenarios are **not forecasts**: they show which assumptions weigh the most, here the frequency (+15%) a little more than inflation (+6 points).

> ⚠️ **Pitfall.** The tail capital depends **entirely** on how the tail is fitted. With about thirty large claims a year and a distribution with infinite variance, the simulated bad year reflects only the large claims we observed; another sample would give another quantile. This is what reinsurance buys: **stability**, and the possibility of **putting a bound** on what we do not know how to measure.

### P.8 Step 7: the regulatory notes

The model is not finished when the fitting is done: we have to be able to **defend** it. This step produces three documents. The first two are **checked by calculation**.

**Permitted features and proxies.** No protected feature is in the model, but a permitted feature can be a **substitute** for one (a proxy). We measure the dependence of each rating feature on age, which many texts regulate, to find out what the tariff passes on indirectly (Volume III, section 5.4).

```python
cor_age = pol[["driver_age", "vehicle_age", "power", "bonus_malus", "license_years"]].corr()["driver_age"].drop("driver_age").round(2)
print(cor_age.to_string())
```
<!--output-->
```text
vehicle_age      0.00
power            0.00
bonus_malus     -0.26
license_years    0.99
```

**Reading.** The **number of years since the license** has a correlation of 0.99 with age: it is an **almost perfect substitute**. It is left out of the tariff we chose (which already contains age); adding it to a model that did not have age would amount to letting age in **through the back door**. The correlation of the bonus-malus with age (−0.26) is moderate: this feature is **behavioral** (it summarizes past claims), but it also passes on age, in part.

**Stability of the portfolio.** We compare the distribution of the 2024 age classes with that of the fitting set using the **PSI** (Volume IV, section 4.7): a portfolio that changes shape invalidates the coefficients.

```python
def psi(expected, current, eps=1e-4):
    p = np.clip(expected / expected.sum(), eps, None); q = np.clip(current / current.sum(), eps, None)
    return float(((q - p) * np.log(q / p)).sum())

for col in ["age_class", "zone", "bm_class"]:
    a = fit_set.groupby(col)["exposure"].sum(); t = test.groupby(col)["exposure"].sum().reindex(a.index)
    print(f"PSI {col:11s}", round(psi(a.values, t.values), 4))
```
<!--output-->
```text
PSI age_class   0.0004
PSI zone        0.0001
PSI bm_class    0.0
```

**Reading.** The PSIs are almost zero (≪ 0.10): the 2024 portfolio has the same shape as the fitting one. This is too good to be true in real life: here the simulation draws every year from the same population. A PSI close to 0.25 would be the signal to redo the study (Volume IV, section 4.7).

**The validation sheet.** A second look, independent of the team that built the model, answers a grid of questions. Here is ours, to be filled in with the figures of the previous steps (book, 3.4 and 4.2).

| Question | Answer drawn from the project |
|---|---|
| Are the data complete and consistent? | P.2: consistent files, valid exposures |
| Was the model judged out of time? | P.3 and P.5: fitted on 2022–2023, judged on 2024 |
| Does it beat a simple baseline? | P.3: test deviance lower than the constant frequency |
| Does a more flexible model do better? | P.5: comparison with boosting |
| Is the tariff balanced? | P.6: target and achieved loss ratios |
| What happens under stress? | P.7: four scenarios |
| Are the features defensible? | P.8: no protected feature; correlations with age |
| Who is responsible, and when do we validate again? | to be decided: model owner, yearly review, drift thresholds |

> ⚠️ **Reminder.** These notes illustrate an **approach**; they are not a legal, accounting or actuarial opinion. The exact requirements depend on the country and on the text in force: have them checked by the competent functions.

### P.9 Step 8: the report

We gather the criteria in a **decision table**, each criterion being set **before** we look at the results.

```python
criteria = {
    "test deviance below the constant baseline": poisson_deviance(test["n_claims"], mu_test) < poisson_deviance(test["n_claims"], mu_ref),
    "claims predicted for 2024 within ±3% of those observed": abs(mu_test.sum() / test["n_claims"].sum() - 1) < 0.03,
    "Gini of the capped premium > 0.10": lorenz_gini(test, "capped_premium", "capped_actual") > 0.10,
    "2024 loss ratio without large claims in [0.65, 0.80]": 0.65 <= lr_capped <= 0.80,
    "2024 loss ratio with large claims below 0.90": lr_total < 0.90,
    "net loss ratio at the 99.5% quantile (central scenario) < 1.30": np.quantile(net, 0.995) / total_premium < 1.30,
    "PSI of each feature < 0.10": all(psi(fit_set.groupby(c)["exposure"].sum().values, test.groupby(c)["exposure"].sum().reindex(fit_set.groupby(c)["exposure"].sum().index).values) < 0.10 for c in ["age_class", "zone", "bm_class"]),
}
for k, v in criteria.items():
    print("OK  " if v else "FAIL", k)
print("\nDecision:", "GO for the 2025 tariff" if all(criteria.values()) else "NO-GO: rework the tariff")
```
<!--output-->
```text
OK   test deviance below the constant baseline
OK   claims predicted for 2024 within ±3% of those observed
OK   Gini of the capped premium > 0.10
OK   2024 loss ratio without large claims in [0.65, 0.80]
OK   2024 loss ratio with large claims below 0.90
OK   net loss ratio at the 99.5% quantile (central scenario) < 1.30
OK   PSI of each feature < 0.10

Decision: GO for the 2025 tariff
```

**Reading.** All seven criteria are met: the decision is **GO**. Notice what the decision does not say: it does not say that the tariff is "right", it says that it meets criteria set **in advance**. Notice too that the 2024 ratio "with large claims" (0.52) is low **by luck** (the tail was mild), and that the tail criterion is met even without a treaty (0.93), but with more than twice as much capital (\$8.0M against \$3.5M).

**What the programmed truth says.** Frequency: the model recovered the effects of age, zone, use and bonus-malus (up to estimation error); severity: the true effects (power, zone) concern only the property damage claims and are lost in the noise of the bodily injury claims, which here justifies pooling the severity; inflation: 4% a year, which two years of data could not estimate; tail: the large-claims coefficient is volatile because the simulated Pareto tail has infinite variance. In a real study, we do not have this truth: only the out-of-time checks and the scenarios protect us.

> ✅ **Key takeaways.** A tariff is not a prediction: it is a **decision** (a price) taken under uncertainty and defended by a file. The quality of a pricing model is judged on three levels at once: **ranking** the risks, **balancing** the total, **withstanding** the bad scenario.

### P.10 The limits of the study

- **Simulated data.** Frequency, severity and inflation follow simple laws; reality brings breaks (mass claims, changes in behavior, fraud) that this dataset does not contain.
- **A single line of business.** There is no link with the mutual insurer's other products, with reinsurance (chapter 6) or with full solvency (4.2): the "risk capital" of P.7 is an indicator, not an SCR.
- **An imprecise severity.** A few thousand claims, few large ones: capping at \$100,000 is a choice that should be validated again every year.
- **Inflation assumed constant.** The indexation of P.7 is an assumption, not a forecast.
- **Fairness not studied in detail.** We checked that no protected feature is used and measured correlations; a complete fairness audit requires data on the groups concerned (Volume III, section 5.4).

### P.11 Variant: a credit score

The same approach applies to a credit **score** (chapter 1). With `data/consumer_loans.csv` (loans at origination, 12-month default), here is a short version: split, fit a logistic regression, judge by the **Gini** and the **KS**, then check the **calibration**.

```python
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, roc_curve

cr = pd.read_csv("data/consumer_loans.csv")
cr["income_missing"] = cr["annual_income"].isna().astype(int)
cr["job_missing"] = cr["job_tenure"].isna().astype(int)
cr["age_u"] = (cr["age"] - 47) ** 2 / 100
cr["dti_kink"] = np.maximum(0, cr["debt_ratio"] - 0.5)
X = pd.concat([cr.drop(columns=["loan_id", "default_12m", "housing", "purpose"]), pd.get_dummies(cr[["housing", "purpose"]], drop_first=True, dtype=float)], axis=1)
Xa, Xt, ya, yt = train_test_split(X, cr["default_12m"], test_size=0.3, random_state=0, stratify=cr["default_12m"])
med = Xa[["annual_income", "job_tenure"]].median()          # medians learned on the training set only
Xa, Xt = Xa.fillna(med), Xt.fillna(med)
mu_, sd_ = Xa.mean(), Xa.std()
lr = LogisticRegression(max_iter=2000).fit((Xa - mu_) / sd_, ya)
p = lr.predict_proba((Xt - mu_) / sd_)[:, 1]
fpr, tpr, _ = roc_curve(yt, p)
print("AUC:", round(roc_auc_score(yt, p), 3), "| Gini:", round(2 * roc_auc_score(yt, p) - 1, 3), "| KS:", round((tpr - fpr).max(), 3))
print("observed default rate:", round(yt.mean(), 4), "| mean predicted default rate:", round(p.mean(), 4))
```
<!--output-->
```text
AUC: 0.782 | Gini: 0.563 | KS: 0.421
observed default rate: 0.0597 | mean predicted default rate: 0.0596
```

The **Gini** (0.56) and the **KS** (0.42) measure the ranking; the match between the predicted default rate (5.96%) and the observed one (5.97%) measures the overall calibration. Adding to the logistic regression the two transformations (`age_u`, `dti_kink`) that the programmed truth contained is an act of **business knowledge**: without them, the linear logistic regression misses the U-shaped age effect and the kink in the debt ratio (chapter 1, 1.1 and 1.2).

## Self-assessment

**How to use it.** Answer out loud or in writing **before** reading the solution, in one or two sentences. The sections to reread are given in the solutions. Thirty-five correct answers out of forty are the sign of a volume well learned; the questions on the optional parts (➕ sections 1.4 to 1.6, 2.4 to 2.6, 3.3, 3.4, 4.4 to 4.6, chapters 5 to 7) count if you have read them. The parameters in the examples are **illustrative**.

### Credit risk (chapter 1)

1. What Gini coefficient corresponds to an AUC of 0.78? What does it measure, and what does it not measure?
2. In a dataset of 9,400 good payers and 600 bad payers, one class contains 300 goods and 50 bads. What is its weight of evidence (WOE), and what does its sign tell us?
3. A scorecard is set at 600 points for odds of 50 to 1, with 20 points to double the odds. How many points for odds of 100 to 1? Of 200 to 1?
4. Why does a binned scorecard sometimes beat a "raw" logistic regression on the same features?
5. An expected loss is PD × LGD × EAD. Compute it for a twelve-month PD of 2%, an LGD of 45% and an exposure of \$10,000, then (without discounting) for a lifetime PD of 5%. Which IFRS 9 stage does each figure correspond to?
6. A model predicts 1% defaults for 1,000 loans; we observe 18. Is the model well calibrated? Compute the standardized gap.
7. Take the annual transition matrix (3 states: good, medium, default) whose rows are (0.90, 0.08, 0.02), (0.10, 0.80, 0.10) and (0, 0, 1). What is the two-year probability of default of a "good" borrower?
8. Why does a transition matrix estimated over ten years not describe what will happen during a recession?

### Actuarial modeling (chapter 2)

9. A mutual insurer observes 120 claims over 2,000 years of exposure. What is the frequency? How many claims do we expect for a policy exposed for six months?
10. The mean frequency of a policy is 0.07 a year and the unobserved heterogeneity has a variance of 0.4. What are the variance of the number of claims and the ratio of variance to mean? What does this ratio say about the choice between Poisson and negative binomial at the level of the policy?
11. A frequency of 0.066 and a mean severity of \$5,500: what is the pure premium? What gross premium for a target loss ratio of 72%?
12. In the cumulative triangle (year 1: 100, 150, 165; year 2: 110, 168; year 3: 120), what are the chain ladder development factors and the total reserve?
13. Why do we validate a tariff on a period that comes **after** the fitting period rather than on a sample drawn at random?
14. A group with 500 years of exposure has a frequency of 5%; the overall mean is 6.6% and the credibility constant is $k=1{,}000$ years. What is the credibility-weighted frequency?
15. Why do we cap claims before modeling their severity, and what do we do with the part above the cap?
16. In health insurance, what are adverse selection and moral hazard? Give one symptom of each in the data.

### Risk measures and stress tests (chapter 3)

17. The daily losses of a portfolio follow a normal distribution with mean zero and a standard deviation of 2%. Compute the 99% VaR and the 99% expected shortfall.
18. What is the ten-day VaR by the square-root rule? When does the rule become wrong?
19. Why do we say that VaR is not a "coherent" risk measure while expected shortfall is?
20. A 99% VaR model has 5 exceptions in 250 days. Which traffic light zone is it in? Does the Kupiec test reject the model? And with 10 exceptions?
21. What is a reverse stress test, and how does it differ from an ordinary stress test?
22. Why is the 99.9% VaR of an operational loss, estimated on ten years of data, not very reliable?

### Regulatory frameworks (chapter 4)

23. With the IRB formula for "other retail exposures" (correlation given by the formula in the text), compute the capital requirement K and the risk weight for a PD of 2% and an LGD of 45% (99.9% quantile).
24. What is a capital ratio, and what risk is the IRB formula meant to cover?
25. Three risk modules have charges of 100, 60 and 40; their correlations are 0.25 between the first and each of the others and 0.5 between the last two. What is the aggregate charge? What assumptions does this formula hide?
26. Eligible own funds are worth \$330M and the solvency capital requirement is \$254M. What is the solvency ratio? What would happen below 100%?
27. In Takaful, what are the two funds, and who bears a deficit of the participants' fund?
28. In the wakala model, the year's contributions are \$10M, the management fee is 20% and the claims are \$6M: what is the underwriting surplus, and who does it belong to?
29. A money laundering detection rule raises 54 alerts, 38 of which are false. What is its precision? Why does a time window improve the rule?

### Life insurance (chapter 5)

30. With an interest rate of 3% and a life annuity-due of $\ddot a_x=18$, what is the value $A_x$ of the death benefit?
31. A portfolio has 38 deaths against 50 expected: what is the actual-to-expected ratio, and can we conclude that the insured live longer than the population?
32. Which identification constraints do we impose on the Lee–Carter model, and why?
33. Is a fall in mortality good news for an insurer that sells annuities? For an insurer that sells death benefits?

### Reinsurance (chapter 6)

34. A layer of \$200,000 in excess of \$100,000 applies to three claims of \$50,000, \$150,000 and \$400,000. How much is ceded?
35. A quota share cession of 30% applies to \$10M of premiums and \$7M of claims: what are the retained premiums and claims?
36. Why can the burning cost of a high layer be very far from the true cost, even with fifteen years of history?

### Asset-liability management and portfolios (chapter 7)

37. A zero-coupon bond with a maturity of 5 years, at a rate of 5%: what are its duration and its modified duration? How much does its price change if rates rise by one point?
38. A portfolio is made up of 60% of an asset with a volatility of 10% and 40% of an asset with a volatility of 20%; their correlation is 0.3. What is the volatility of the portfolio? Compare it with the weighted average of the volatilities.
39. Why is making the durations of assets and liabilities equal not enough to immunize the surplus when the assets are not worth the same as the liabilities?
40. Why will the diversification of an equity portfolio disappoint in a crisis?

## Solutions to the questions

For the numerical questions, let us **compute** rather than trust our memory.

```python
import numpy as np
from scipy.stats import norm, binom, chi2

print("Q1  Gini =", round(2 * 0.78 - 1, 2))
print("Q2  WOE =", round(np.log((300 / 9400) / (50 / 600)), 3))
f = 20 / np.log(2); off = 600 - f * np.log(50)
print("Q3  points for 100:", round(off + f * np.log(100), 1), "| for 200:", round(off + f * np.log(200), 1))
print(f"Q5  12-month ECL: ${0.02 * 0.45 * 10000:.0f} | lifetime: ${0.05 * 0.45 * 10000:.0f}")
mu6, sd6 = 1000 * 0.01, np.sqrt(1000 * 0.01 * 0.99)
print("Q6  standardized gap:", round((18 - mu6) / sd6, 2), "| one-sided p:", round(binom.sf(17, 1000, 0.01), 4))
P = np.array([[0.90, 0.08, 0.02], [0.10, 0.80, 0.10], [0, 0, 1.0]])
print("Q7  2-year PD:", round((P @ P)[0, 2], 3))
print("Q9  frequency:", 120 / 2000, "| six months:", 0.5 * 120 / 2000)
print("Q10 variance:", round(0.07 + 0.4 * 0.07 ** 2, 5), "| ratio:", round((0.07 + 0.4 * 0.07 ** 2) / 0.07, 3))
print("Q11 pure premium:", 0.066 * 5500, "| gross:", round(0.066 * 5500 / 0.72, 1))
f1, f2 = (150 + 168) / (100 + 110), 165 / 150
u = [165, 168 * f2, 120 * f1 * f2]
print("Q12 factors:", round(f1, 4), f2, "| reserve:", round(u[1] - 168 + u[2] - 120, 1))
Z = 500 / (500 + 1000)
print("Q14 Z =", round(Z, 3), "| credibility-weighted frequency:", round(Z * 0.05 + (1 - Z) * 0.066, 4))
z99 = norm.ppf(0.99)
print(f"Q17 VaR: {z99 * 2:.2f}% | ES: {2 * norm.pdf(z99) / 0.01:.2f}%")
print(f"Q18 ten-day VaR: {z99 * 2 * np.sqrt(10):.1f}%")
def kupiec(x, n=250, p=0.01):
    ph = x / n
    lr = -2 * ((n - x) * np.log(1 - p) + x * np.log(p) - (n - x) * np.log(1 - ph) - x * np.log(ph))
    return round(float(lr), 2), round(float(chi2.sf(lr, 1)), 4)
print("Q20 Kupiec (LR, p): 5 exceptions", kupiec(5), "| 10 exceptions", kupiec(10))
pd_, lgd = 0.02, 0.45
w = (1 - np.exp(-35 * pd_)) / (1 - np.exp(-35)); rho = 0.03 * w + 0.16 * (1 - w)
K = lgd * (norm.cdf((norm.ppf(pd_) + np.sqrt(rho) * norm.ppf(0.999)) / np.sqrt(1 - rho)) - pd_)
print("Q23 correlation:", round(rho, 4), "| K:", round(K, 4), "| risk weight:", round(K * 12.5, 3))
c = np.array([100, 60, 40.]); R = np.array([[1, .25, .25], [.25, 1, .5], [.25, .5, 1]])
print("Q25 aggregate charge:", round(float(np.sqrt(c @ R @ c)), 1), "| sum:", c.sum())
print(f"Q26 ratio: {330 / 254:.0%}")
print(f"Q28 surplus: ${10 - 0.2 * 10 - 6:.1f}M")
print("Q29 precision:", round((54 - 38) / 54, 3))
d = 0.03 / 1.03
print("Q30 A_x =", round(1 - d * 18, 4))
print("Q31 A/E =", round(38 / 50, 2), "| 95% Poisson interval:", round(chi2.ppf(0.025, 76) / 2 / 50, 2), "-", round(chi2.ppf(0.975, 78) / 2 / 50, 2))
cl = np.array([50e3, 150e3, 400e3])
print("Q34 ceded:", np.clip(cl - 100e3, 0, 200e3).tolist(), "= total", np.clip(cl - 100e3, 0, 200e3).sum())
print(f"Q35 retained premiums: ${10 * 0.7:.1f}M | retained claims: ${7 * 0.7:.1f}M")
print(f"Q37 modified duration: {5 / 1.05:.2f} | price change: {-5 / 1.05:.2f}%")
wp, sg = np.array([.6, .4]), np.array([.10, .20])
var = (wp ** 2 * sg ** 2).sum() + 2 * wp[0] * wp[1] * 0.3 * sg[0] * sg[1]
print(f"Q38 volatility: {np.sqrt(var) * 100:.2f}% | weighted average: {wp @ sg * 100:.1f}%")
```
<!--output-->
```text
Q1  Gini = 0.56
Q2  WOE = -0.96
Q3  points for 100: 620.0 | for 200: 640.0
Q5  12-month ECL: $90 | lifetime: $225
Q6  standardized gap: 2.54 | one-sided p: 0.0138
Q7  2-year PD: 0.046
Q9  frequency: 0.06 | six months: 0.03
Q10 variance: 0.07196 | ratio: 1.028
Q11 pure premium: 363.0 | gross: 504.2
Q12 factors: 1.5143 1.1 | reserve: 96.7
Q14 Z = 0.333 | credibility-weighted frequency: 0.0607
Q17 VaR: 4.65% | ES: 5.33%
Q18 ten-day VaR: 14.7%
Q20 Kupiec (LR, p): 5 exceptions (1.96, 0.1619) | 10 exceptions (12.96, 0.0003)
Q23 correlation: 0.0946 | K: 0.0464 | risk weight: 0.58
Q25 aggregate charge: 150.3 | sum: 200.0
Q26 ratio: 130%
Q28 surplus: $2.0M
Q29 precision: 0.296
Q30 A_x = 0.4757
Q31 A/E = 0.76 | 95% Poisson interval: 0.54 - 1.04
Q34 ceded: [0.0, 50000.0, 200000.0] = total 250000.0
Q35 retained premiums: $7.0M | retained claims: $4.9M
Q37 modified duration: 4.76 | price change: -4.76%
Q38 volatility: 11.35% | weighted average: 14.0%
```

**1.** $\text{Gini}=2\times0.78-1=0.56$. It measures the **ranking power**: the probability that a bad payer receives a riskier score than a good one, rescaled between 0 and 1. It says nothing about the **calibration** (are the predicted probabilities the right ones?) or about the economic value of a cutoff. (1.3.2)

**2.** $\text{WOE}=\ln\dfrac{300/9{,}400}{50/600}\approx-0.96$ (code above). A **negative** WOE means that the class weighs less among the goods (3.2%) than among the bads (8.3%): it is **riskier** than the whole. (1.1.4)

**3.** 620 points for 100 to 1 and 640 for 200 to 1: each doubling of the odds is worth one PDO of 20 points. (1.1.5)

**4.** Because the real effects are **nonlinear** (U-shaped age, kinked debt ratio): binning captures them, whereas a linear logistic regression on the raw feature imposes a single slope. (1.2.3)

**5.** \$90 over twelve months (**stage 1**), \$225 over the lifetime (**stage 2**, after a significant increase in risk since origination). In stage 3 (defaulted loan), the PD is 100%. (1.5.1, 1.5.4)

**6.** We expect 10 defaults, with a standard deviation of 3.15; 18 defaults give a standardized gap of 2.54 (a one-sided probability of about 1.4%): the model **underestimates** the risk. One qualification: the binomial test assumes that defaults are independent; a common factor (the economy) increases the variance and makes the gap less surprising. (1.3.7)

**7.** $0.90\times0.02+0.08\times0.10+0.02\times1=0.046$, that is, 4.6%: default is an **absorbing** state, which can also be reached by way of "medium". (1.6.4)

**8.** A matrix estimated over ten years is an **average** over calm and troubled years. The economy distorts the matrix (downgrades are more frequent in a recession): the assumption of **homogeneity** over time is false, and we have to condition on the state of the economy. (1.6.3, 1.6.5)

**9.** $120/2{,}000=6\%$; $0.5\times0.06=0.03$ claims for six months: the **exposure** multiplies the frequency. (2.1.2)

**10.** Variance $=0.07+0.4\times0.07^2=0.07196$; ratio $1.028$. At the level of a policy, overdispersion is **slight**: a Poisson is almost enough, and the negative binomial brings a correction of only a few percent. (2.1.3)

**11.** Pure premium $=0.066\times5{,}500=363$ dollars; gross premium $=363/0.72\approx504$ dollars. (2.2.1, 2.2.4)

**12.** $f_1=(150+168)/(100+110)\approx1.514$, $f_2=165/150=1.1$; ultimate amounts 165, 184.8 and 199.9, hence a reserve of $0+16.8+79.9\approx96.7$. (2.3.3)

**13.** Because a tariff is meant to **predict the future**. A sample drawn at random mixes past and future, and ignores what changes over time (inflation, the make-up of the portfolio): it makes the model look better than it will be. (2.2.5)

**14.** $Z=500/(500+1{,}000)=1/3$; credibility-weighted frequency $=\tfrac13\times5\%+\tfrac23\times6.6\%\approx6.07\%$: a group of modest size is pulled back toward the mean. (2.4.4)

**15.** A few very large claims dominate the mean and make the severity **unstable**. We model the **capped** part (stable) and we **pool the excess** through a coefficient, or transfer it to a reinsurance treaty. (2.1.5, 6.2)

**16.** **Adverse selection**: the members who expect to use a lot of care choose the rich levels of cover (in the data, the share of members with a chronic condition grows with the level). **Moral hazard**: at equal health, better cover leads people to use more care (the mean cost grows with the level, even without a chronic condition). (2.6.3)

**17.** $\text{VaR}_{99\%}=2.326\times2\%\approx4.65\%$; $\text{ES}_{99\%}=\sigma\,\varphi(z)/(1-\alpha)\approx5.33\%$. (3.1.3, 3.1.7)

**18.** $4.65\%\times\sqrt{10}\approx14.7\%$. The rule assumes losses that are **independent and identically distributed** from one day to the next; it fails when they are autocorrelated or when the volatility changes. (3.1.6)

**19.** VaR is not **subadditive**: we can build two positions for which the VaR of the sum exceeds the sum of the VaRs (the counterexample with two loans in 3.1.8). Expected shortfall always is, which guarantees that merging two portfolios does not **create** risk.

**20.** 5 exceptions: **yellow** zone (green goes up to 4); Kupiec: $LR=1.96$, $p\approx0.16$: we **do not reject**. With 10: **red** zone, $LR\approx12.96$, $p<0.001$: we reject. A test on 250 days has low **power**. (3.4.2, 3.4.5, 3.4.6)

**21.** We start from an **unacceptable event** (capital below the minimum, for example) and look for the scenarios that lead to it, instead of taking a scenario and measuring its loss. (3.2.7)

**22.** The 99.9% quantile of an aggregate loss depends on the **tail**, fitted on a few dozen large losses: the tail index has a very wide interval, and the VaR varies by more than 50% depending on the Monte Carlo seed. (3.3.3)

**23.** $\rho\approx9.5\%$, $K\approx4.6\%$, that is, a risk weight of about **58%** ($K\times12.5$). The formula covers the **unexpected loss** at the one-year 99.9% quantile; the expected loss is covered by provisions. (4.1.4, 4.1.5)

**24.** The **capital ratio** is the ratio of capital to risk-weighted assets; it must stay above minimums set by the framework (4.1.2). The IRB formula is used to calculate the **capital** that absorbs unexpected credit losses in extreme cases (4.1.4).

**25.** $\sqrt{c^\top R\,c}\approx150.3$, against 200 for the sum: the **diversification benefit** is worth nearly 25%. The formula assumes **linear and constant** dependence and is exact only for normal losses; with a tail dependence, the charge can be higher. (4.2.4, 4.2.5)

**26.** $330/254\approx130\%$. Below 100%, own funds no longer cover the capital requirement: the framework provides for **intervention measures** by the supervisor (a recovery plan, for example) (4.2.6); the exact thresholds are a matter for the applicable text.

**27.** The **participants' fund** (contributions, claims) and the **operator's fund** (fees, capital). A deficit of the participants' fund is covered by an **interest-free loan** (*qard hasan*) from the operator, repaid out of future surpluses. (4.3.2, 4.5.4)

**28.** Underwriting surplus $=10-0.2\times10-6=2$ million dollars: the \$2M fee goes to the operator, and the surplus belongs to the **participants' fund** (distributed or put in reserve according to the rules of the contract). (4.5.1, 4.5.2)

**29.** Precision $=(54-38)/54\approx0.30$. Structuring is a **behavior concentrated in time**: without a window, the rule adds up the deposits of the whole year and goes off for legitimate businesses; limited to 14 days, it targets the scheme. (4.6.3)

**30.** $A_x=1-d\,\ddot a_x=1-0.0291\times18\approx0.476$, that is, a present value of \$0.476 per dollar of sum insured. (5.2.2)

**31.** $38/50=0.76$, but the 95% Poisson interval (from 0.54 to 1.04) **contains 1**: with so few deaths, we cannot conclude that mortality is higher or lower than expected. (5.1.5)

**32.** $\sum_x b_x=1$ and $\sum_t k_t=0$: without these constraints, we can multiply $b_x$ by a constant and divide $k_t$ by it, or shift $k_t$ and correct $a_x$ (**non-identifiability**). (5.3.1)

**33.** Bad news for an insurer that sells **annuities** (it pays for longer), good news for an insurer that sells **death benefits** (it pays later and less often). (5.2.5)

**34.** The three claims cede 0, \$50,000 and \$200,000: **\$250,000** in total (the third one exhausts the layer: 400,000 − 100,000 > 200,000). (6.1.3)

**35.** We retain 70%: **\$7M** of premiums and **\$4.9M** of claims (proportional reinsurance does not change the loss ratio, leaving commissions aside). (6.1.2)

**36.** For two reasons. A **bias**: without an adjustment for exposure, a growing portfolio makes us underestimate the cost (by 26 to 45% depending on the layer in the chapter); we correct it. A **noise**: a high layer is hit only by **rare** claims; the corrected estimate is not biased, but its typical error is around 30% on the highest layer. We then also rely on a tail distribution and on exposure rating. (6.2.1 to 6.2.4)

**37.** A 5-year zero-coupon bond has a duration of **5 years** and a modified duration of $5/1.05\approx4.76$; if rates rise by one point, the price falls by about **4.76%** (first-order approximation). (7.1.2)

**38.** The variance is
$$\sigma_p^2=0.6^2\times0.1^2+0.4^2\times0.2^2+2\times0.6\times0.4\times0.3\times0.1\times0.2=0.01288,$$
hence $\sigma_p\approx11.35\%$, against 14% for the weighted average: this is **diversification**. (7.2.1)

**39.** For a rate shock $\Delta y$, the change in the surplus is about $-(A\,D_A-L\,D_L)\,\Delta y$: it vanishes if $D_A\,A=D_L\,L$, that is, if the **dollar sensitivities** are equal, not the durations. (7.1.4)

**40.** In a crisis, **correlations rise**: equities fall together, and the diversification promised by correlations estimated in calm times disappears. (7.2.7, 3.2.8)

## Your self-assessment grid

For each line: **I can explain it** / **I can do it** / **to review**.

| Skill | Where to work on it again |
|---|---|
| Build a scorecard and read it | 1.1 |
| Compare default models and explain a refusal | 1.2 |
| Measure a score: Gini, KS, calibration, stability | 1.3 |
| Compute a WOE and an IV, merge bins monotonically | 1.4 |
| Put a figure on an expected loss (PD, LGD, EAD, IFRS 9 stages) | 1.5 |
| Estimate and use a transition matrix | 1.6 |
| Model frequency and severity, handle the tail | 2.1 |
| Build and validate a tariff | 2.2, 2.4 |
| Reserve with chain ladder and judge the uncertainty | 2.3, 2.5 |
| Reason about health insurance | 2.6 |
| Compute and compare VaR and ES | 3.1 |
| Design a stress test | 3.2 |
| Put figures on operational, market and liquidity risk | 3.3 |
| Backtest and validate a model | 3.4 |
| Apply the logic of Basel (IRB) | 4.1 |
| Apply the logic of Solvency (SCR, solvency ratio) | 4.2 |
| Explain Takaful and share out a surplus | 4.3, 4.5 |
| Place IFRS 17 and the Basel reforms | 4.4 |
| Detect money laundering and fraud | 4.6 |
| Build a life table, compute life premiums and reserves | 5.1, 5.2 |
| Model mortality with Lee–Carter | 5.3 |
| Price and choose a reinsurance treaty | 6 |
| Manage assets and liabilities, optimize a portfolio | 7 |
| Carry out a validated pricing project from start to finish | Volume project |
