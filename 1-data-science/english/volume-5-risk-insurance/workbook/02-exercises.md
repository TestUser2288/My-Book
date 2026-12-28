# Chapter 2: Actuarial Modeling — exercises and applications

> 🧭 This workbook chapter goes with chapter 2 of the book. The **applications** redo, step by step and with the code, the studies of the book (counting, tail, collective risk model, pricing GLMs, validation, reserving, credibility, health); the **exercises** are first worked by hand, then checked by computation. Data: `auto_policies.csv`, `auto_claims.csv`, the triangles and `health_members.csv`, all **simulated**. The workbook is self-contained: it reloads its data.

## Applications

### Common setup

Run this once: it loads the data, restates the amounts in 2024 dollars and separates **estimation (2022–2023)** from **test (2024)**.

```python
import sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np, pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats
from tools_ch02 import *

pol, clm = load_policies()
clm = clm.merge(pol[["policy_id", "power", "zone", "age_class"]], on="policy_id")
clm["adj"] = clm["amount"] * 1.04 ** (2024 - clm["year"])          # 2024 dollars
tr, te = pol[pol["year"] <= 2023].copy(), pol[pol["year"] == 2024].copy()
print(len(pol), "policy-year rows;", len(clm), "claims; 2024 exposure:", round(te["exposure"].sum()))
```
<!--output-->
```text
100000 policy-year rows; 5722 claims; 2024 exposure: 32081
```

```python hide
def NUM(key, value):
    print("NUM", key, value)
NUM("n_pol", len(pol)); NUM("n_clm", len(clm))
```
<!--output-->
```text
NUM n_pol 100000
NUM n_clm 5722
```

### Application 2.1 — Counting claims: exposure and Poisson (section 2.1.2)

**Goal.** Estimate the annual frequency per year of exposure, measure its uncertainty, and measure the bias of a "per contract" estimate.

**Step 1: the rate and its standard error.** The estimated rate is $\hat\lambda=\sum N_i/\sum e_i$ and its standard error $\sqrt{\hat\lambda/\sum e_i}$.

```python
N, E = pol["n_claims"].sum(), pol["exposure"].sum()
lam = N / E
print(f"rate = {lam:.4f} ± {np.sqrt(lam / E):.4f}  (per contract: {N / len(pol):.4f})")
```
<!--output-->
```text
rate = 0.0661 ± 0.0009  (per contract: 0.0572)
```

**Step 2: by zone.** We compute the rate of each zone, with Garwood's exact 95% confidence interval for a Poisson mean, derived from the $\chi^2$ distribution: from $\chi^2_{0.025}(2n)/2$ to $\chi^2_{0.975}(2n+2)/2$ for $n$ claims, divided by the exposure.

```python
g = pol.groupby("zone").agg(n=("n_claims", "sum"), e=("exposure", "sum"))
low, high = stats.chi2.ppf(0.025, 2 * g["n"]) / 2, stats.chi2.ppf(0.975, 2 * g["n"] + 2) / 2
g["rate %"] = 100 * g["n"] / g["e"]
g["low %"], g["high %"] = 100 * low / g["e"], 100 * high / g["e"]
print(g[["e", "n", "rate %", "low %", "high %"]].round(2))
```
<!--output-->
```text
               e     n  rate %  low %  high %
zone                                         
Zone A  10358.32   559    5.40   4.96    5.86
Zone B  17463.34  1066    6.10   5.74    6.48
Zone C  21637.76  1311    6.06   5.74    6.40
Zone D  17471.88  1168    6.69   6.31    7.08
Zone E  11917.69   953    8.00   7.50    8.52
Zone F   7752.55   665    8.58   7.94    9.26
```

**Reading.** The overall rate is 6.61%, with a standard error of 0.09 points; the "per contract" estimate (5.72%) underestimates it by 13%. The intervals of neighboring zones overlap (B, C and D), but those of the extreme zones are disjoint (zone A goes from 5.0% to 5.9%, zone F from 7.9% to 9.3%): the differences in frequency between zones **exist**, but a zone-by-zone comparison, without a model, lacks precision.

```python hide
NUM("a1_lam", lam); NUM("a1_se", np.sqrt(lam / E)); NUM("a1_per_contract", N / len(pol)); NUM("a1_bias", 1 - (N / len(pol)) / lam)
NUM("a1_zA_low", g.loc["Zone A", "low %"]); NUM("a1_zA_high", g.loc["Zone A", "high %"]); NUM("a1_zF_low", g.loc["Zone F", "low %"]); NUM("a1_zF_high", g.loc["Zone F", "high %"])
```
<!--output-->
```text
NUM a1_lam 0.06607273490349727
NUM a1_se 0.0008734707310926153
NUM a1_per_contract 0.05722
NUM a1_bias 0.13398469000000013
NUM a1_zA_low 4.958474612480889
NUM a1_zA_high 5.863124099797201
NUM a1_zF_low 7.938176732871703
NUM a1_zF_high 9.255294289983702
```

**Going further.** Redo the calculation on 2022 alone, then on 2024 alone: compare the standard error with the difference between the two rates (is it statistically significant?).

### Application 2.2 — Overdispersion and the negative binomial (section 2.1.3)

**Goal.** Show, by simulation and then on the data, that unobserved heterogeneity produces a variance larger than the mean.

**Step 1: Poisson–Gamma by simulation.** We draw $\Theta\sim\mathrm{Gamma}$ with mean 1 and variance $\alpha$, then $N\mid\Theta\sim\mathrm{Poisson}(\mu\Theta)$.

```python
rng = np.random.default_rng(0)
mu, alpha = 0.2, 0.8
theta = rng.gamma(1 / alpha, alpha, 1_000_000)         # shape 1/alpha, scale alpha: mean 1, variance alpha
n_sim = rng.poisson(mu * theta)
print("mean", n_sim.mean().round(4), "; variance", n_sim.var().round(4), "; theory:", mu + alpha * mu ** 2)
```
<!--output-->
```text
mean 0.1997 ; variance 0.2318 ; theory: 0.232
```

**Step 2: the same thing on the data.** We fit a Poisson model, then a negative binomial model with the same variables and the exposure as an offset.

```python
F = "n_claims ~ C(age_class) + power + C(zone) + bonus_malus + C(use) + C(fuel) + vehicle_age"
poi = smf.glm(F, pol, family=sm.families.Poisson(), offset=np.log(pol["exposure"])).fit()
nbm = smf.negativebinomial(F, pol, offset=np.log(pol["exposure"])).fit(disp=0)
print("Pearson dispersion:", round(poi.pearson_chi2 / poi.df_resid, 3))
print("alpha =", round(nbm.params["alpha"], 3), "± ", round(nbm.bse["alpha"], 3))
```
<!--output-->
```text
Pearson dispersion: 1.027
alpha = 0.473 ±  0.09
```

**Reading.** The simulation gives a variance of 0.232 for a theoretical value of 0.232. On the data, the Pearson dispersion is 1.027 and $\hat\alpha=0.47$ (0.09): the overdispersion is discreet (the rate is low) but **significant** (5.3 standard errors from zero). Compare with the programmed truth, 0.4.

```python hide
NUM("a2_var", n_sim.var()); NUM("a2_var_th", mu + alpha * mu ** 2)
NUM("a2_phi", poi.pearson_chi2 / poi.df_resid); NUM("a2_alpha", nbm.params["alpha"]); NUM("a2_se", nbm.bse["alpha"]); NUM("a2_t", nbm.params["alpha"] / nbm.bse["alpha"])
```
<!--output-->
```text
NUM a2_var 0.231810887775
NUM a2_var_th 0.232
NUM a2_phi 1.0266522409733527
NUM a2_alpha 0.4734590787243073
NUM a2_se 0.08980255321571061
NUM a2_t 5.272222913161866
```

### Application 2.3 — The tail and the annual claims cost (sections 2.1.5 and 2.1.6)

**Goal.** Fit a generalized Pareto distribution, cap the claims, add a large-claims charge, then simulate the claims cost of a year.

**Step 1: the GPD at \$100,000.** The excesses over the threshold are fitted with `genpareto`, with the location fixed at zero.

```python
u = 100_000
excess = clm.loc[clm["adj"] > u, "adj"] - u
xi, _, scale = stats.genpareto.fit(excess, floc=0)
print(len(excess), "excesses; xi =", round(xi, 3), "; scale =", round(scale))
print("share of the cost beyond the threshold:", round((clm["adj"] - u).clip(lower=0).sum() / clm["adj"].sum(), 3))
```
<!--output-->
```text
91 excesses; xi = 0.664 ; scale = 72867
share of the cost beyond the threshold: 0.337
```

**Step 2: capping and charge.** We cap each claim at \$100,000 and compute the common large-claims charge per year of exposure.

```python
capped = clm["adj"].clip(upper=u)
charge = (clm["adj"] - u).clip(lower=0).sum() / pol["exposure"].sum()
print("capped mean:", round(capped.mean()), "; raw mean:", round(clm["adj"].mean()), "; charge:", round(charge, 1), "$ per year of exposure")
```
<!--output-->
```text
capped mean: 5328 ; raw mean: 8033 ; charge: 178.7 $ per year of exposure
```

**Step 3: the annual claims cost of a 2024 portfolio.** The number of claims is Poisson with mean $\hat\lambda\times$ 2024 exposure; the amounts are resampled from the (restated) history.

```python
rng = np.random.default_rng(1)
lam24 = pol["n_claims"].sum() / pol["exposure"].sum() * te["exposure"].sum()
x = clm["adj"].values
S = np.array([rng.choice(x, n).sum() for n in rng.poisson(lam24, 2000)])
print("in $ million: mean", round(S.mean() / 1e6, 2), "; standard deviation", round(S.std() / 1e6, 2), "; 99.5% quantile", round(np.quantile(S, 0.995) / 1e6, 2))
```
<!--output-->
```text
in $ million: mean 17.0 ; standard deviation 2.41 ; 99.5% quantile 23.9
```

**Reading.** At \$100,000, $\hat\xi=0.66$ on 91 excesses: a value above 0.5 (infinite variance), but a very uncertain one. The share of the cost **beyond** \$100,000 (the excess) represents 34% of the total cost. Capping brings the mean down from \$8,033 to \$5,328 and leaves a charge of \$179 per year of exposure. The simulated annual claims cost has a mean of \$17.0M, a standard deviation of \$2.41M and a 99.5% quantile of \$23.9M.

```python hide
NUM("a3_xi", xi); NUM("a3_k", len(excess)); NUM("a3_share", (clm["adj"] - u).clip(lower=0).sum() / clm["adj"].sum())
NUM("a3_mean", clm["adj"].mean()); NUM("a3_mean_c", capped.mean()); NUM("a3_charge", charge)
NUM("a3_S", S.mean() / 1e6); NUM("a3_Ssd", S.std() / 1e6); NUM("a3_q", np.quantile(S, 0.995) / 1e6)
```
<!--output-->
```text
NUM a3_xi 0.6640936536357235
NUM a3_k 91
NUM a3_share 0.3366851341838718
NUM a3_mean 8032.758127088431
NUM a3_mean_c 5328.247879203075
NUM a3_charge 178.69438865232078
NUM a3_S 17.003848901074402
NUM a3_Ssd 2.4061352499975137
NUM a3_q 23.902538201303997
```

**Going further.** Redo step 3, replacing the resampling with a simulation in which the amounts above \$100,000 are drawn from the fitted GPD: does the 99.5% quantile change? By how much?

### Application 2.4 — A tariff with two GLMs (section 2.2.2)

**Goal.** Estimate a frequency GLM (2022–2023) and a severity GLM for property damage claims, then compute a pure premium for three profiles.

**Step 1: the frequency.**

```python
F = ("n_claims ~ C(age_class, Treatment('40-49')) + power + C(zone, Treatment('Zone C'))"
     " + bonus_malus + C(use) + C(fuel) + vehicle_age")
freq = smf.glm(F, tr, family=sm.families.Poisson(), offset=np.log(tr["exposure"])).fit()
rel = np.exp(freq.params).round(3)
print(rel[["power", "bonus_malus", "C(use)[T.professional]"]])
```
<!--output-->
```text
power                     1.058
bonus_malus               1.006
C(use)[T.professional]    1.153
dtype: float64
```

**Step 2: the severity, by type.** Property damage: Gamma GLM; bodily injury: a single mean after capping at \$100,000; plus the large-claims charge.

```python
st = clm[clm["year"] <= 2023]
sev = smf.glm("adj ~ power + C(zone, Treatment('Zone C'))", st[st["type"] == "property"],
              family=sm.families.Gamma(sm.families.links.Log())).fit(scale="X2")
q = (st["type"] == "bodily").mean(); m_bod = st.loc[st["type"] == "bodily", "adj"].clip(upper=100_000).mean()
charge = (st["adj"] - 100_000).clip(lower=0).sum() / tr["exposure"].sum()
print("bodily injury share", round(q, 3), "; capped mean", round(m_bod), "; charge", round(charge, 1))
```
<!--output-->
```text
bodily injury share 0.101 ; capped mean 29686 ; charge 234.0
```

**Step 3: three profiles.** Pure premium $=\hat\lambda(x)\,[(1-q)\hat\mu_{\text{prop}}(x)+q\,m_{\text{bod}}]+$ charge.

```python
prof = pd.DataFrame({"age_class": ["18-24", "40-49", "70+"], "power": [7, 5, 3], "zone": ["Zone F", "Zone C", "Zone A"],
                     "bonus_malus": [100, 70, 60], "use": ["private"] * 3, "fuel": ["gasoline", "diesel", "hybrid_electric"],
                     "vehicle_age": [3.0, 6.0, 2.0]})
lam_p = freq.predict(prof, offset=np.zeros(3)); sev_p = (1 - q) * sev.predict(prof) + q * m_bod
prof["pure premium"] = (lam_p * sev_p + charge).round(0)
print(prof[["age_class", "zone", "pure premium"]])
```
<!--output-->
```text
  age_class    zone  pure premium
0     18-24  Zone F        1319.0
1     40-49  Zone C         508.0
2       70+  Zone A         460.0
```

**Reading.** The estimated relativities for power (1.058 per level), the bonus-malus (1.006 per point) and professional use (1.153) can be compared with their programmed values (1.041, 1.006 and 1.105). The three profiles are priced at \$1,319, \$508 and \$460: the first costs 2.9 times as much as the third.

```python hide
NUM("a4_power", rel["power"]); NUM("a4_bm", rel["bonus_malus"]); NUM("a4_pro", rel["C(use)[T.professional]"])
NUM("a4_p1", prof.loc[0, "pure premium"]); NUM("a4_p2", prof.loc[1, "pure premium"]); NUM("a4_p3", prof.loc[2, "pure premium"]); NUM("a4_ratio", prof.loc[0, "pure premium"] / prof.loc[2, "pure premium"])
```
<!--output-->
```text
NUM a4_power 1.058
NUM a4_bm 1.006
NUM a4_pro 1.153
NUM a4_p1 1319.0
NUM a4_p2 508.0
NUM a4_p3 460.0
NUM a4_ratio 2.867391304347826
```

### Application 2.5 — Validating out of time and measuring adverse selection (sections 2.2.5 and 2.2.6)

**Goal.** Compute the 2024 pricing Gini of a flat tariff and of the tariff of application 2.4, then simulate a better-segmented competitor.

**Step 1: the 2024 premiums and the observed (capped) costs.**

```python
te["lam"] = freq.predict(te, offset=np.zeros(len(te)))
te["pp"] = te["lam"] * ((1 - q) * sev.predict(te) + q * m_bod) + charge
s24 = clm[clm["year"] == 2024]
c24 = cost_by_policy(te, s24[["policy_id"]].assign(amount=s24["adj"].clip(upper=100_000).values))
e24, y24 = te["exposure"].values, c24["cost"].values
base = st["adj"].clip(upper=100_000).sum() / tr["exposure"].sum() + charge
print("mean premium of the tariff:", round((te["pp"] * e24).sum() / e24.sum()), "; flat tariff:", round(base))
```
<!--output-->
```text
mean premium of the tariff: 591 ; flat tariff: 592
```

**Step 2: the Gini of each tariff, with a noise benchmark.** The flat tariff has no ranking power; a random tariff shows the size of the noise.

```python
tariffs = {"flat": np.full(len(te), base) * e24, "full": te["pp"].values * e24}
gini = {k: lorenz_gini(v, y24, e24)[2] for k, v in tariffs.items()}
rng = np.random.default_rng(0)
noise = np.std([lorenz_gini(rng.random(len(y24)) * e24, y24, e24)[2] for _ in range(50)])
print({k: round(v, 3) for k, v in gini.items()}, "; noise of a random tariff:", round(noise, 3))
```
<!--output-->
```text
{'flat': 0.018, 'full': 0.178} ; noise of a random tariff: 0.037
```

**Step 3: adverse selection.** A competitor applies the full tariff; we apply a flat tariff. Our policyholders stay if they pay less with us; the large-claims charge is set at its planned level.

```python
stay = tariffs["flat"] <= tariffs["full"]
lr0 = (y24.sum() + charge * e24.sum()) / tariffs["flat"].sum()
lr1 = (y24[stay].sum() + charge * e24[stay].sum()) / tariffs["flat"][stay].sum()
print("share kept", round(stay.mean(), 3), "; loss ratio:", round(lr0, 3), "->", round(lr1, 3))
```
<!--output-->
```text
share kept 0.375 ; loss ratio: 0.975 -> 1.145
```

**Reading.** The Gini is 0.02 for the flat tariff (the noise of a random tariff is 0.037) and 0.18 for the full tariff. After adverse selection, the mutual insurer keeps only 38% of its exposure and its loss ratio goes from 97% to 114%.

```python hide
NUM("a5_gf", gini["flat"]); NUM("a5_gc", gini["full"]); NUM("a5_noise", noise); NUM("a5_share", stay.mean()); NUM("a5_lr0", lr0); NUM("a5_lr1", lr1)
```
<!--output-->
```text
NUM a5_gf 0.017581220173307432
NUM a5_gc 0.17813707647548493
NUM a5_noise 0.037121490720255584
NUM a5_share 0.37536133999729837
NUM a5_lr0 0.9749476030867252
NUM a5_lr1 1.144957260941647
```

**Going further.** Replace the rule "a policyholder leaves if the competitor is cheaper" with a probability of leaving that grows with the price gap (for example, a logistic function with slope 10 on the relative gap): is adverse selection as strong?

### Application 2.6 — Chain ladder, from hand to code (section 2.3)

**Goal.** Redo the book's chain ladder on the liability triangle, estimate a tail and compare with the actual payments.

```python
tri = pd.read_csv("data/triangle_liability.csv"); tru = pd.read_csv("data/triangle_liability_truth.csv")
Cum = cumulative_triangle(tri).values
V = tru.pivot(index="accident_year", columns="delay", values="cumulative_payment").values
f = chain_ladder_factors(Cum)
paid = latest_cumulative(Cum)
print("factors:", f.round(3))
```
<!--output-->
```text
factors: [2.52  1.612 1.304 1.206 1.129 1.087 1.043 1.038 1.017]
```

```python
tail, rate = tail_factor(f, start=4)
res = {}
for name, ft in (("no tail", 1.0), ("extrapolated tail", tail)):
    _, ult = project(Cum, f, ft); res[name] = (ult - paid).sum() / 1e6
res["actual"] = (V[:, -1] - paid).sum() / 1e6
print(round(tail, 4), {k: round(float(v), 1) for k, v in res.items()})
```
<!--output-->
```text
1.0293 {'no tail': 230.2, 'extrapolated tail': 249.3, 'actual': 242.1}
```

**Reading.** The factors go from 2.52 to 1.017. The extrapolated tail factor is 1.029 (the $f_j-1$ are multiplied by 0.61 at each delay). The reserves are \$230.2M without a tail and \$249.3M with the extrapolated tail, for \$242.1M actually paid later.

```python hide
NUM("a6_f0", f[0]); NUM("a6_f8", f[8]); NUM("a6_tail", tail); NUM("a6_rate", rate)
NUM("a6_without", res["no tail"]); NUM("a6_with", res["extrapolated tail"]); NUM("a6_actual", res["actual"])
```
<!--output-->
```text
NUM a6_f0 2.520108043217287
NUM a6_f8 1.0166311300639659
NUM a6_tail 1.0293124542492975
NUM a6_rate 0.6102370810826699
NUM a6_without 230.15917292553132
NUM a6_with 249.3248037683095
NUM a6_actual 242.12
```

**Going further.** Start again with `tail_factor(f, start=6)`: by how much does the reserve move? What do you conclude about the choice of the tail?

### Application 2.7 — Deviance and credibility (section 2.4)

**Goal.** Test the contribution of a variable with the likelihood ratio, then estimate a Bühlmann–Straub credibility on pricing cells.

**Step 1: the test of the zone.**

```python
F0 = "n_claims ~ C(age_class, Treatment('40-49')) + power + bonus_malus + C(use) + C(fuel) + vehicle_age"
m0 = smf.glm(F0, tr, family=sm.families.Poisson(), offset=np.log(tr["exposure"])).fit()
dd = m0.deviance - freq.deviance
print("drop in deviance:", round(dd, 1), "for 5 parameters; p =", stats.chi2.sf(dd, 5))
```
<!--output-->
```text
drop in deviance: 80.0 for 5 parameters; p = 8.567383518416896e-16
```

**Step 2: credibility on 108 cells** (zone × power × use), estimated on 2022–2023 and judged on 2024.

```python
pol["cell"] = pol["zone"] + "|" + pol["power"].astype(str) + "|" + pol["use"]
g = pol[pol["year"] <= 2023].groupby(["cell", "year"]).agg(n=("n_claims", "sum"), e=("exposure", "sum")).reset_index()
fr = g.pivot(index="cell", columns="year", values="n") / g.pivot(index="cell", columns="year", values="e")
w = g.pivot(index="cell", columns="year", values="e").fillna(0)
cs = buhlmann_straub(fr.values, w.values)
print({k: round(cs[k], 4) for k in ("mu", "s2", "a", "k")}, "; median Z", round(np.median(cs["Z"]), 3))
```
<!--output-->
```text
{'mu': 0.0658, 's2': 0.074, 'a': 0.0001, 'k': 502.6088} ; median Z 0.325
```

**Step 3: the judgment on 2024.**

```python
t24 = pol[pol["year"] == 2024].groupby("cell").agg(n=("n_claims", "sum"), e=("exposure", "sum"))
d = pd.DataFrame({"raw": cs["xi"], "credibility": cs["Z"] * cs["xi"] + (1 - cs["Z"]) * cs["mu"], "mean": cs["mu"]}, index=fr.index).join(t24, how="inner")
print({k: round(poisson_deviance(d["n"], (d[k] * d["e"]).clip(lower=1e-6)), 1) for k in ("raw", "credibility", "mean")})
```
<!--output-->
```text
{'raw': 276.9, 'credibility': 140.7, 'mean': 195.0}
```

**Reading.** Adding the zone lowers the deviance by 80.0 for 5 parameters: the test keeps it without hesitation ($p\approx8.6\times10^{-16}$). The credibility point is 503 years of exposure; on 2024, the deviance of the cells is 276.9 for the raw experience, 195.0 for the mean and 140.7 for credibility: credibility is the best of the three.

```python hide
NUM("a7_dd", dd); NUM("a7_p", stats.chi2.sf(dd, 5)); NUM("a7_k", cs["k"])
dv = {k: poisson_deviance(d["n"], (d[k] * d["e"]).clip(lower=1e-6)) for k in ("raw", "credibility", "mean")}
NUM("a7_raw", dv["raw"]); NUM("a7_mean", dv["mean"]); NUM("a7_cred", dv["credibility"])
```
<!--output-->
```text
NUM a7_dd 79.95701887501127
NUM a7_p 8.567383518416896e-16
NUM a7_k 502.60879497229814
NUM a7_raw 276.89357715334336
NUM a7_mean 195.04650798216386
NUM a7_cred 140.67664848729157
```

### Application 2.8 — Bornhuetter–Ferguson, Mack and bootstrap (section 2.5)

**Goal.** Apply BF and Cape Cod, compute Mack's error and run the bootstrap on the liability triangle.

**Step 1: BF and Cape Cod.**

```python
premium = tri.groupby("accident_year")["earned_premium"].first().values
last = [int(np.max(np.where(~np.isnan(Cum[i]))[0])) for i in range(Cum.shape[0])]
pct = np.array([1 / (np.prod(f[d:]) * tail) for d in last])                 # expected share already paid
rho_cc = paid.sum() / (premium * pct).sum()                                 # Cape Cod: prior learned from the data
bf = bornhuetter_ferguson(Cum, f, premium, 0.80, tail); cc = bornhuetter_ferguson(Cum, f, premium, rho_cc, tail)
print("Cape Cod prior:", round(rho_cc, 3), "; BF / CC reserves ($ million):", round((bf - paid).sum() / 1e6, 1), round((cc - paid).sum() / 1e6, 1))
```
<!--output-->
```text
Cape Cod prior: 0.919 ; BF / CC reserves ($ million): 207.4 238.3
```

**Step 2: Mack's error.**

```python
mk, se, sig2 = mack(Cum)
print("in $ million: CL reserve", round(mk["reserve"].sum() / 1e6, 1), "; Mack's standard error", round(se / 1e6, 2))
```
<!--output-->
```text
in $ million: CL reserve 230.2 ; Mack's standard error 5.36
```

**Step 3: the ODP bootstrap (500 simulations).**

```python
inc = cumulative_triangle(tri, "incremental_payment").values
sims, central, phi = odp_bootstrap(inc, n_boot=500, seed=1)
print("central:", round(central / 1e6, 1), "; standard deviation:", round(sims.std() / 1e6, 2), "; 99.5% quantile:", round(np.quantile(sims, 0.995) / 1e6, 1))
```
<!--output-->
```text
central: 230.2 ; standard deviation: 5.68 ; 99.5% quantile: 246.3
```

**Reading.** The Cape Cod prior is 92% (the mean programmed ratio is about 92%); BF with 80% gives \$207.4M, Cape Cod \$238.3M, for an actual reserve of \$242.1M. Mack's error is \$5.4M; the bootstrap gives \$5.7M and a central reserve of \$230.2M, **identical** to that of the chain ladder (\$230.2M).

```python hide
NUM("a8_rho", rho_cc); NUM("a8_true", V[:, -1].sum() / premium.sum()); NUM("a8_bf", (bf - paid).sum() / 1e6); NUM("a8_cc", (cc - paid).sum() / 1e6)
NUM("a8_se", se / 1e6); NUM("a8_sd", sims.std() / 1e6); NUM("a8_central", central / 1e6); NUM("a8_cl", mk["reserve"].sum() / 1e6)
```
<!--output-->
```text
NUM a8_rho 0.9189057932786739
NUM a8_true 0.9242518447847489
NUM a8_bf 207.4370502094817
NUM a8_cc 238.26888397266484
NUM a8_se 5.359439991549322
NUM a8_sd 5.683750539879596
NUM a8_central 230.1591729255373
NUM a8_cl 230.15917292553132
```

### Application 2.9 — A health portfolio (section 2.6)

**Goal.** Measure the concentration of the cost, identify its main factors, and separate adverse selection from moral hazard.

**Step 1: concentration and factors.**

```python
health = pd.read_csv("data/health_members.csv")
health["cpe"] = health["total_cost"] / health["exposure"]
cs = np.sort(health["total_cost"].values)[::-1]
print("costliest 5%:", round(cs[: int(0.05 * len(cs))].sum() / cs.sum(), 3), "of the cost")
print(health.groupby("chronic").apply(lambda g: g["total_cost"].sum() / g["exposure"].sum()).round(0).to_dict())
```
<!--output-->
```text
costliest 5%: 0.456 of the cost
{0: 982.0, 1: 3464.0}
```

**Step 2: adjusting the effect of the level.**

```python
fo = "cpe ~ age + I(age ** 2) + chronic + C(level, Treatment('basic')) + C(sex)"
mg = smf.glm(fo, health, family=sm.families.Gamma(sm.families.links.Log()), freq_weights=health["exposure"]).fit()
raw = health.groupby("level").apply(lambda g: g["total_cost"].sum() / g["exposure"].sum())
print("raw premium/basic:", round(raw["premium"] / raw["basic"], 2), "; adjusted:",
      round(float(np.exp(mg.params["C(level, Treatment('basic'))[T.premium]"])), 2))
```
<!--output-->
```text
raw premium/basic: 2.14 ; adjusted: 1.48
```

**Reading.** The costliest 5% carry 46% of the cost; a chronic condition multiplies the cost by 3.5. The raw ratio between "premium" and "basic" is 2.14, the adjusted ratio 1.48: only part of the raw difference comes from behavior; the rest is **selection**.

```python hide
NUM("a9_top5", cs[: int(0.05 * len(cs))].sum() / cs.sum())
chr_ = health.groupby("chronic").apply(lambda g: g["total_cost"].sum() / g["exposure"].sum())
NUM("a9_chronic", chr_[1] / chr_[0]); NUM("a9_raw", raw["premium"] / raw["basic"]); NUM("a9_adj", np.exp(mg.params["C(level, Treatment('basic'))[T.premium]"]))
```
<!--output-->
```text
NUM a9_top5 0.4557562718380033
NUM a9_chronic 3.528101060137636
NUM a9_raw 2.1359131690982736
NUM a9_adj 1.481760099796721
```

## Exercises

### Exercise 2.1 ⭐ — Mean and variance of the claims cost (section 2.1.6)

The annual number of claims of a portfolio follows a Poisson distribution with mean 0.5 per contract, and a claim costs \$1,000 with probability 0.7 or \$3,000 with probability 0.3. Compute $E[S]$, $\mathrm{Var}(S)$ and the standard deviation of the claims cost of a contract, then check by simulation.

### Exercise 2.2 ⭐⭐ — Estimating a frequency with exposure (section 2.1.2)

Four contracts have exposures $(1,\,0.5,\,0.25,\,1)$ and numbers of claims $(0,\,1,\,0,\,1)$. Compute the estimator $\hat\lambda$ of the annual rate and its approximate standard error, and compare it with the "per contract" estimate. What is the exact 95% confidence interval (Garwood) for the mean number of claims, then for the annual rate?

### Exercise 2.3 ⭐⭐ — Poisson versus negative binomial (section 2.1.3)

For a contract with mean $\mu=0.1$ and an overdispersion $\alpha=0.5$, compute, under a Poisson distribution and then under a negative binomial with the same mean, $P(N=0)$ and $P(N=2)$, and the variance-to-mean ratio. What do you conclude about predicting contracts with several claims?

### Exercise 2.4 ⭐ — From the pure premium to the price (sections 2.2.1 and 2.2.4)

A segment has a frequency of 8% and a mean severity of \$2,500. Fixed expenses are \$40 per contract, proportional expenses (commissions, taxes) 14% of the price, and the margin 5%. Compute the pure premium, the commercial price and the expected loss ratio. By how much must the price increase if the severity increases by 4%?

### Exercise 2.5 ⭐⭐ — Reading relativities (section 2.2.2)

A frequency GLM has the following coefficients (reference: zone C, age 40-49): intercept $-3.00$; zone F $+0.30$; age 18-24 $+0.60$; professional use $+0.10$. Compute the frequency of a 20-year-old driver, in zone F, with professional use, then the same with an exposure of 0.5 year. What is the relativity of zone F with respect to zone C? What does it become if zone F is taken as the reference?

### Exercise 2.6 ⭐⭐⭐ — A Gini by hand (section 2.2.5)

Six contracts with exposure 1 have predicted premiums $(100,\,200,\,150,\,300,\,250,\,120)$ and observed costs $(0,\,500,\,0,\,400,\,100,\,0)$. Rank them, draw the ordered Lorenz curve, and compute the Gini with the trapezoidal rule. Compare with the diagonal and comment.

### Exercise 2.7 ⭐ — Chain ladder on a small triangle (section 2.3.3)

Take the cumulative triangle (in thousands of dollars): year 1: 120, 180, 198; year 2: 130, 195; year 3: 140. Compute the factors $\hat f_0$, $\hat f_1$, then the ultimates and the total reserve. Redo the calculation with the **simple average** of the individual ratios instead of the weighted average. Do the results differ?

### Exercise 2.8 ⭐⭐ — The tail factor (section 2.3.4)

The last factors of a triangle are $\hat f_5=1.120$, $\hat f_6=1.060$, $\hat f_7=1.030$. Assuming that $\hat f_j-1$ decreases geometrically with a ratio $r$ estimated on these three values, compute $r$, then the tail factor (infinite product). What does it become if $r$ goes from 0.5 to 0.6? Comment on the sensitivity.

### Exercise 2.9 ⭐⭐ — Likelihood ratio test (section 2.4.1)

Two nested models have deviances of 1,250.0 (8 parameters) and 1,238.5 (11 parameters) on the same data. Compute the drop in deviance and the p-value of the test, and say whether the three extra parameters are justified. Compare with the AIC criterion (which adds $2\times$ the number of parameters to the deviance, up to a constant).

### Exercise 2.10 ⭐⭐⭐ — Bühlmann–Straub credibility (section 2.4.4)

The process variance is $s^2=0.07$ (for a frequency per year of exposure) and the between-group variance $a=0.00014$. Compute $k$. Three groups have exposures of 100, 600 and 4,000 years, and observed frequencies of 9%, 5% and 6.4%, the overall mean being 6.6%. Compute the credibility factors and the estimates. Then check numerically that credibility is exact in the Poisson–Gamma model ($\alpha=0.4$, $\lambda=0.066$).

### Exercise 2.11 ⭐ — Bornhuetter–Ferguson and chain ladder (section 2.5.2)

An accident year has already paid \$20M, the expected share paid is 40%, the earned premium is \$100M and the prior ratio is 80%. Compute the ultimate by chain ladder, the ultimate by BF, and check the weighted-average relation between the two.

### Exercise 2.12 ⭐⭐ — Mack's development variance (section 2.5.3)

Three years have cumulative payments $(100,\,120,\,110)$ at delay 0 and $(160,\,170,\,180)$ at delay 1. Compute $\hat f_0$, the individual ratios, then $\hat\sigma_0^2=\frac{1}{n-1}\sum_iC_{i,0}(r_i-\hat f_0)^2$. How does this parameter enter the error of a reserve?

### Exercise 2.13 ⭐⭐⭐ — Diagnosing a calendar shock (section 2.5.5)

Redo the diagnosis of the Pearson residuals by calendar year **on the triangle `triangle_property.csv`** (which has no shock), then on `triangle_shock.csv`. Compare the largest diagonal means. Can the diagnosis be used on a short triangle with six delays?

### Exercise 2.14 ⭐⭐ — Selection and behavior in health insurance (section 2.6.3)

In the "basic" level, 10% of the members have a chronic condition (mean annual cost \$3,000) and 90% do not (\$900). In the "premium" level, 36% have a chronic condition and 64% do not, and the premium coverage increases everyone's consumption by 40%. Compute the mean cost of each level and the raw ratio, then decompose it into a **selection** effect (composition) and a **behavior** effect (+40%).

## Solutions

### Solution 2.1

$E[X]=0.7\times1{,}000+0.3\times3{,}000=1{,}600$ dollars and $E[X^2]=0.7\times10^6+0.3\times9\times10^6=3.4\times10^6$. For a Poisson with mean $\lambda=0.5$, $E[S]=\lambda E[X]=800$ dollars and $\mathrm{Var}(S)=\lambda E[X^2]=1.7\times10^6$, that is a standard deviation of \$1,304. The simulation of 1,000,000 contracts confirms it.

```python
rng = np.random.default_rng(0)
n = rng.poisson(0.5, 1_000_000)
tot = np.zeros(len(n)); k = n.max()
for j in range(1, k + 1):
    tot += np.where(n >= j, rng.choice([1000, 3000], len(n), p=[0.7, 0.3]), 0)
print(tot.mean().round(1), tot.std().round(1))
```
<!--output-->
```text
799.9 1302.7
```

```python hide
NUM("c1_sd", np.sqrt(0.5 * 3.4e6)); NUM("c1_mean_sim", tot.mean()); NUM("c1_sd_sim", tot.std())
```
<!--output-->
```text
NUM c1_sd 1303.8404810405298
NUM c1_mean_sim 799.901
NUM c1_sd_sim 1302.6524441304366
```

The simulated mean is \$799.9 and the standard deviation \$1,302.7, in agreement with the theory.

### Solution 2.2

$\hat\lambda=\sum N_i/\sum e_i=2/2.75=0.727$ per year. The standard error is $\sqrt{\hat\lambda/\sum e_i}=\sqrt{0.727/2.75}=0.514$: the uncertainty is enormous with only two claims. The "per contract" estimate gives $2/4=0.5$: it underestimates by 31%, because two of the contracts are not full years. Garwood's exact 95% interval for 2 observed claims goes from 0.24 to 7.22 claims, that is, per year of exposure, from 0.09 to 2.63: a factor of nearly 30 between the two bounds.

```python
N, E = 2, 2.75
low, high = stats.chi2.ppf(0.025, 2 * N) / 2, stats.chi2.ppf(0.975, 2 * N + 2) / 2
print(round(N / E, 3), round(np.sqrt(N / E / E), 3), round(low, 2), round(high, 2))
```
<!--output-->
```text
0.727 0.514 0.24 7.22
```

```python hide
low2, high2 = stats.chi2.ppf(0.025, 4) / 2, stats.chi2.ppf(0.975, 6) / 2
NUM("c2_lam", 2 / 2.75); NUM("c2_se", np.sqrt(2 / 2.75 / 2.75)); NUM("c2_bias", 1 - 0.5 / (2 / 2.75))
NUM("c2_ci_low", low2); NUM("c2_ci_high", high2); NUM("c2_ci_low_t", low2 / 2.75); NUM("c2_ci_high_t", high2 / 2.75)
```
<!--output-->
```text
NUM c2_lam 0.7272727272727273
NUM c2_se 0.51425947722658
NUM c2_bias 0.3125
NUM c2_ci_low 0.24220927854396496
NUM c2_ci_high 7.22468766772396
NUM c2_ci_low_t 0.08807610128871453
NUM c2_ci_high_t 2.627159151899622
```

### Solution 2.3

With $r=1/\alpha=2$ and $p=r/(r+\mu)=2/2.1$, the negative binomial gives $P(N=0)=p^r=(2/2.1)^2=0.9070$; the Poisson distribution gives $e^{-0.1}=0.9048$: the zeros are almost identical. For $N=2$, the negative binomial gives $\frac{\Gamma(4)}{2!\,\Gamma(2)}p^2(1-p)^2=0.00617$; the Poisson gives $\frac{0.1^2}{2}e^{-0.1}=0.00452$, or 1.4 times less. The variance-to-mean ratio is $1+\alpha\mu=1.05$. **Poisson clearly underestimates the contracts with several claims**, even though the zeros are almost identical: the difference is in the tail.

```python
mu, alpha = 0.1, 0.5; r = 1 / alpha
print(stats.nbinom.pmf([0, 2], r, r / (r + mu)).round(5), stats.poisson.pmf([0, 2], mu).round(5))
```
<!--output-->
```text
[0.90703 0.00617] [0.90484 0.00452]
```

```python hide
nb = stats.nbinom.pmf([0, 2], r, r / (r + mu)); po = stats.poisson.pmf([0, 2], mu)
NUM("c3_nb0", nb[0]); NUM("c3_p0", po[0]); NUM("c3_nb2", nb[1]); NUM("c3_p2", po[1]); NUM("c3_ratio", nb[1] / po[1])
```
<!--output-->
```text
NUM c3_nb0 0.9070294784580494
NUM c3_p0 0.9048374180359595
NUM c3_nb2 0.006170268560939126
NUM c3_p2 0.004524187090179801
NUM c3_ratio 1.363840274053279
```

### Solution 2.4

Pure premium: $\pi=0.08\times2{,}500=200$ dollars. Price: $P=(\pi+F)/(1-\tau-m)=(200+40)/(1-0.14-0.05)=240/0.81=296.3$ dollars. Expected loss ratio: $200/296.3=67.5$%. If the severity increases by 4%, $\pi'=208$ and $P'=248/0.81=306.2$ dollars, an increase of 3.3%: **less than 4%**, because the fixed expenses (\$40) do not increase with the severity.

```python hide
pi_ = 0.08 * 2500; P = (pi_ + 40) / 0.81; P2 = (pi_ * 1.04 + 40) / 0.81
NUM("c4_price", P); NUM("c4_lr", pi_ / P); NUM("c4_price2", P2); NUM("c4_rise", P2 / P - 1)
```
<!--output-->
```text
NUM c4_price 296.2962962962963
NUM c4_lr 0.6749999999999999
NUM c4_price2 306.1728395061728
NUM c4_rise 0.033333333333333215
```

### Solution 2.5

For the 20-year-old driver, zone F, professional use, $\ln\lambda=-3.00+0.30+0.60+0.10=-2.00$, that is $\lambda=e^{-2}=0.1353$ claims per year; with an exposure of 0.5 year, $\mu=0.5\lambda=0.0677$ (we add $\ln 0.5$ to the predictor). The relativity of zone F with respect to C is $e^{0.30}=1.350$. With F as the reference, the relativity of C becomes $e^{-0.30}=0.741$ ($=1/1.350$): **changing the reference inverts the relativity** but does not change any premium. The value of the intercept changes too: the exponential of the intercept is the frequency of the reference levels.

```python hide
NUM("c5_lam", np.exp(-2.0)); NUM("c5_mu", 0.5 * np.exp(-2.0)); NUM("c5_rel", np.exp(0.3)); NUM("c5_inv", np.exp(-0.3))
```
<!--output-->
```text
NUM c5_lam 0.1353352832366127
NUM c5_mu 0.06766764161830635
NUM c5_rel 1.3498588075760032
NUM c5_inv 0.7408182206817179
```

### Solution 2.6

We rank by increasing premium: 100 (cost 0), 120 (0), 150 (0), 200 (500), 250 (100), 300 (400). The total cost is 1,000; the cumulative shares of the cost after each contract are 0, 0, 0, 0.5, 0.6, 1.0 for cumulative shares of exposure of 1/6, 2/6, …, 1. The area under the curve by trapezoids is
$$\tfrac16\bigl[\tfrac{0+0}{2}+\tfrac{0+0}{2}+\tfrac{0+0}{2}+\tfrac{0+0.5}{2}+\tfrac{0.5+0.6}{2}+\tfrac{0.6+1}{2}\bigr]=\tfrac16(0.25+0.55+0.8)=0.2667.$$
The Gini is $1-2\times0.2667=0.467$: the curve is well below the diagonal (area 0.5 for a blind tariff), because the three cheapest contracts cost nothing. With six contracts, the figure is very noisy.

```python
prem = np.array([100, 200, 150, 300, 250, 120.]); cost = np.array([0, 500, 0, 400, 100, 0.])
print(round(lorenz_gini(prem, cost, np.ones(6))[2], 3))
```
<!--output-->
```text
0.467
```

```python hide
NUM("c6_area", (0.25 + 0.55 + 0.8) / 6); NUM("c6_gini", 1 - 2 * (0.25 + 0.55 + 0.8) / 6); NUM("c6_check", lorenz_gini(prem, cost, np.ones(6))[2])
```
<!--output-->
```text
NUM c6_area 0.26666666666666666
NUM c6_gini 0.4666666666666667
NUM c6_check 0.4666666666666667
```

The code gives 0.467 again.

### Solution 2.7

Weighted average: $\hat f_0=(180+195)/(120+130)=1.5$ and $\hat f_1=198/180=1.1$. Ultimates: year 1 = 198; year 2 = $195\times1.1=214.5$; year 3 = $140\times1.5\times1.1=231$. Reserve: $0+19.5+91=110.5$ thousand dollars. With the **simple average**, the individual ratios at delay 0 are $180/120=1.5$ and $195/130=1.5$, whose mean is also 1.5; at delay 1, there is a single ratio, $1.1$. The results are **identical** because the two individual ratios at delay 0 are equal (the two averages differ only if the ratios differ). On the book's triangle, where they do differ, the weighted average gives more weight to the large years.

```python
Ct = np.array([[120, 180, 198], [130, 195, np.nan], [140, np.nan, np.nan]])
f = chain_ladder_factors(Ct); _, u = project(Ct, f); print(f.round(3), (u - latest_cumulative(Ct)).sum())
```
<!--output-->
```text
[1.5 1.1] 110.50000000000006
```

```python hide
NUM("c7_res", (u - latest_cumulative(Ct)).sum())
```
<!--output-->
```text
NUM c7_res 110.50000000000006
```

### Solution 2.8

The gaps to 1 are $0.120$, $0.060$, $0.030$: the successive ratios are $0.5$ and $0.5$, so $r=0.5$. The tail factor is
$$\prod_{k\ge1}\bigl(1+0.030\,r^{k}\bigr)\approx\exp\Bigl(\sum_k0.030\,r^k\Bigr)=\exp\Bigl(0.030\,\frac{r}{1-r}\Bigr).$$
For $r=0.5$, $\exp(0.030)=1.0305$ (exact value of the product: 1.0303). For $r=0.6$, $\exp(0.030\times1.5)=1.0460$ (exact: 1.0458). **Going from 0.5 to 0.6 moves the tail factor by 1.5 points, or about \$10M on total ultimates of \$650M**: the tail is both small and decisive.

```python hide
def q_(r, e0=0.03, n=200): return float(np.prod(1 + e0 * r ** np.arange(1, n)))
NUM("c8_t5", np.exp(0.03 * 0.5 / 0.5)); NUM("c8_t6", np.exp(0.03 * 0.6 / 0.4)); NUM("c8_t5e", q_(0.5)); NUM("c8_t6e", q_(0.6))
NUM("c8_diff", q_(0.6) - q_(0.5)); NUM("c8_res", (q_(0.6) - q_(0.5)) * 650)
```
<!--output-->
```text
NUM c8_t5 1.030454533953517
NUM c8_t6 1.046027859908717
NUM c8_t5e 1.0303012882882039
NUM c8_t6e 1.0457656795742818
NUM c8_diff 0.015464391286077905
NUM c8_res 10.051854335950638
```

### Solution 2.9

Drop in deviance: $1{,}250.0-1{,}238.5=11.5$ for 3 parameters. $P(\chi^2_3>11.5)=9.3\times10^{-3}$: **we reject** the simple model at the 1% level, the three parameters are justified. For the AIC, the penalty adds $2\times3=6$ and the deviance removes 11.5: the net gain is $11.5-6=5.5$ in favor of the large model. The two criteria reach the same conclusion; if the drop had been 5, for example, the AIC would have preferred the small model (net gain $-1$) and the test, with $p\approx0.17$, would not have rejected it either: the two criteria almost always agree, but not by construction.

```python hide
NUM("c9_p", stats.chi2.sf(11.5, 3))
```
<!--output-->
```text
NUM c9_p 0.009307797106096364
```

### Solution 2.10

$k=s^2/a=0.07/0.00014=500$ years. Factors: $Z_1=100/600=0.167$, $Z_2=600/1{,}100=0.545$, $Z_3=4{,}000/4{,}500=0.889$. Estimates: $0.167\times9+0.833\times6.6=7.00$%, $0.545\times5+0.455\times6.6=5.73$%, $0.889\times6.4+0.111\times6.6=6.42$%. The small group is pulled back almost to the level of the mean (from 9% to 7.0%), the large one is almost fully believed.

For the Poisson–Gamma exactness, $k=1/(\alpha\lambda)=37.9$; let us check that $Z\,(N/e)+(1-Z)\lambda=\lambda(r+N)/(r+\lambda e)$ for $e=100$ and $N=9$ ($r=1/\alpha=2.5$): both sides equal 0.0834 (a gap below $10^{-15}$).

```python
r, lam, e, N = 2.5, 0.066, 100, 9
k = r / lam; Z = e / (e + k)
print(round(Z * N / e + (1 - Z) * lam, 5), round(lam * (r + N) / (r + lam * e), 5))
```
<!--output-->
```text
0.08341 0.08341
```

```python hide
k10 = 0.07 / 0.00014; zs = [100 / (100 + k10), 600 / (600 + k10), 4000 / (4000 + k10)]
NUM("c10_k", k10); NUM("c10_z1", zs[0]); NUM("c10_z2", zs[1]); NUM("c10_z3", zs[2])
for i, (obs, key) in enumerate(((9, "c10_e1"), (5, "c10_e2"), (6.4, "c10_e3"))): NUM(key, zs[i] * obs + (1 - zs[i]) * 6.6)
NUM("c10_kpg", 1 / (0.4 * 0.066))
a_ = Z * N / e + (1 - Z) * lam; b_ = lam * (r + N) / (r + lam * e)
NUM("c10_pg", a_); NUM("c10_gap", abs(a_ - b_) + 1e-15)
```
<!--output-->
```text
NUM c10_k 500.0000000000001
NUM c10_z1 0.16666666666666663
NUM c10_z2 0.5454545454545454
NUM c10_z3 0.8888888888888888
NUM c10_e1 7.0
NUM c10_e2 5.727272727272727
NUM c10_e3 6.4222222222222225
NUM c10_kpg 37.878787878787875
NUM c10_pg 0.08340659340659341
NUM c10_gap 1.0138777878078145e-15
```

### Solution 2.11

Chain ladder: ultimate $=20/0.4=50.0$ million dollars. BF: $20+100\times0.8\times(1-0.4)=68.0$ million dollars. Relation: $\hat p\,\hat U^{\text{CL}}+(1-\hat p)P\rho=0.4\times50+0.6\times80=68.0$ million dollars, identical to BF. BF is **closer to the prior** (80) than to the extrapolation (50) because the year is only 40% paid: we trust the prior information for the remaining 60%.

```python hide
NUM("c11_cl", 20 / 0.4); NUM("c11_bf", 20 + 100 * 0.8 * 0.6); NUM("c11_mix", 0.4 * 50 + 0.6 * 80)
```
<!--output-->
```text
NUM c11_cl 50.0
NUM c11_bf 68.0
NUM c11_mix 68.0
```

### Solution 2.12

$\hat f_0=(160+170+180)/(100+120+110)=510/330=1.5455$. Individual ratios: $1.6$, $1.4167$ and $1.6364$. Gaps to $\hat f_0$: 0.0545, −0.1288, 0.0909. Hence $\hat\sigma_0^2=\frac12\bigl[100\,e_1^2+120\,e_2^2+110\,e_3^2\bigr]=1.598$. This parameter measures the **residual variability** of the development ratios around $\hat f_0$: it enters the process variance ($\hat\sigma_0^2/(\hat f_0^2\hat C_{i,0})$) and the estimation variance ($\hat\sigma_0^2/(\hat f_0^2\sum_jC_{j,0})$) of Mack's formula, for all the years that still have to go through this delay.

```python hide
c0 = np.array([100, 120, 110.]); c1 = np.array([160, 170, 180.])
f0 = c1.sum() / c0.sum(); r_ = c1 / c0; es = r_ - f0
s2 = np.sum(c0 * es ** 2) / 2
NUM("c12_f", f0); NUM("c12_e1", es[0]); NUM("c12_e2", es[1]); NUM("c12_e3", es[2]); NUM("c12_s2", s2)
```
<!--output-->
```text
NUM c12_f 1.5454545454545454
NUM c12_e1 0.054545454545454675
NUM c12_e2 -0.12878787878787867
NUM c12_e3 0.09090909090909105
NUM c12_s2 1.5984848484848488
```

### Solution 2.13

The diagnosis takes a few lines of code: we fit the Poisson GLM with row and column effects, compute the standardized Pearson residuals, and average them by calendar year $i+j$.

```python
def diag_residuals(I):
    n, m = I.shape; ii, jj = np.indices((n, m)); obs = ~np.isnan(I)
    X = np.zeros((obs.sum(), n + m - 1)); X[np.arange(obs.sum()), ii[obs]] = 1
    mc = jj[obs] > 0; X[np.arange(obs.sum())[mc], n + jj[obs][mc] - 1] = 1
    y = I[obs]; mod = sm.GLM(y, X, family=sm.families.Poisson()).fit(); mu = mod.fittedvalues
    phi = np.sum((y - mu) ** 2 / mu) / (len(y) - len(mod.params))
    r = (y - mu) / np.sqrt(phi * mu); d = (ii + jj)[obs]
    return pd.Series(r).groupby(d).mean()
for name in ("property", "shock"):
    t_ = pd.read_csv(f"data/triangle_{name}.csv")
    rd = diag_residuals(cumulative_triangle(t_, "incremental_payment").values)
    print(name, rd.round(2).to_dict())
```
<!--output-->
```text
property {0: 0.33, 1: -0.46, 2: 0.5, 3: -0.33, 4: 0.52, 5: -0.62, 6: -0.08, 7: 0.04, 8: -0.03, 9: 0.34}
shock {0: 0.22, 1: 0.19, 2: -0.35, 3: 0.02, 4: -0.07, 5: -0.17, 6: -0.38, 7: 1.41, 8: -0.6, 9: -0.13}
```

```python hide
rd_p = diag_residuals(cumulative_triangle(pd.read_csv("data/triangle_property.csv"), "incremental_payment").values)
rd_s = diag_residuals(cumulative_triangle(pd.read_csv("data/triangle_shock.csv"), "incremental_payment").values)
NUM("c13_p_max", rd_p.iloc[1:].abs().max()); NUM("c13_s_max", rd_s.iloc[1:].abs().max()); NUM("c13_s_arg", int(rd_s.iloc[1:].abs().idxmax()))
NUM("c13_s_7", rd_s.loc[7])
```
<!--output-->
```text
NUM c13_p_max 0.6180366495531432
NUM c13_s_max 1.4095507590710437
NUM c13_s_arg 7
NUM c13_s_7 1.4095507590710437
```

On the property triangle, the largest diagonal mean in absolute value is 0.62; on the "shock" triangle, it reaches 1.41 (diagonal 7, that of the shock). The diagnosis **works**, but on a triangle with six delays the shortest diagonals contain only a few cells and their means are noisy: we look only at the diagonals that have enough cells, and we also rely on residual plots (book, section 2.5.5).

### Solution 2.14

Mean cost in basic: $0.10\times3{,}000+0.90\times900=1{,}110$ dollars. In premium, the consumption costs are increased by 40%: $1.4\times(0.36\times3{,}000+0.64\times900)=1.4\times1{,}656=2{,}318.4$ dollars. Raw ratio: $2{,}318.4/1{,}110=2.09$. **Selection**: the cost of the premium members if they had the basic behavior, compared with the cost of the basic members: $1{,}656/1{,}110=1.492$. **Behavior**: $1.4$. And $1.492\times1.4=2.09$, the multiplicative decomposition of the book. About 54% of the log of the raw ratio comes from selection and 46% from behavior: **pricing on the raw ratio would amount to charging everyone for a behavior that is, in part, a difference in health.**

```python hide
bas = 0.10 * 3000 + 0.90 * 900; prem = 0.36 * 3000 + 0.64 * 900
NUM("c14_prem", 1.4 * prem); NUM("c14_raw", 1.4 * prem / bas); NUM("c14_sel", prem / bas)
NUM("c14_share_sel", np.log(prem / bas) / np.log(1.4 * prem / bas)); NUM("c14_share_beh", np.log(1.4) / np.log(1.4 * prem / bas))
```
<!--output-->
```text
NUM c14_prem 2318.3999999999996
NUM c14_raw 2.088648648648648
NUM c14_sel 1.491891891891892
NUM c14_share_sel 0.5431577140010303
NUM c14_share_beh 0.45684228599897
```
