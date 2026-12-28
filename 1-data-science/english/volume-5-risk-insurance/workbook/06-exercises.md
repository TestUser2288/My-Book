# Chapter 6: ➕ Reinsurance — exercises and applications

> 🧭 **How it works.** This workbook chapter goes with chapter 6 of the book (reinsurance and its pricing). The **applications** go back, in small commented steps, over the book's studies on the data `large_claims.csv` and `annual_cat.csv` (simulated: we know the truth). The **exercises** (⭐ direct, ⭐⭐ needs some reasoning, ⭐⭐⭐ a small study) are solved at the end, with the calculation by hand whenever it is feasible. A single cell loads the libraries and the data; every block after it builds on it.

```python
import sys
import numpy as np, pandas as pd
from scipy import stats, integrate, optimize
sys.path.insert(0, "build")
import tools_ch06 as T           # layer(), burning_cost(), gpd_price(), simulate()…
claims, cat = T.load()
x = claims["amount"].values      # 2,898 claims, 2010-2024
c = cat["cat_loss"].values       # 40 years of catastrophe losses
```

```python hide
def NUM(key, value):
    print(f"NUM {key} {value}")
```

## Applications

### Application 6.1 — Sharing eight claims between three treaties (sections 6.1.2 and 6.1.3)

**Goal.** Reproduce the book's table, then find which retained line cedes as much as the excess of loss.

**Step 1 — The three ways of sharing.** We take again eight claims (in thousands of dollars) and their sums insured.

```python
X = np.array([30, 45, 80, 120, 250, 600, 900, 2000.])        # claims
V = np.array([200, 300, 500, 800, 1000, 2500, 3000, 5000.])  # sums insured
t = pd.DataFrame({"claim": X, "sum_insured": V})
t["quota_share_30"] = 0.3 * X                                 # 30% of each claim
t["surplus_1000"] = np.maximum(0, 1 - 1000 / V) * X           # cession in proportion to the excess over 1,000
t["xl_500_xs_500"] = T.layer(X, 500, 500)                     # per risk layer
print(t.sum().round(1).to_string())
```
<!--output-->
```text
claim              4025.0
sum_insured       13300.0
quota_share_30     1207.5
surplus_1000       2560.0
xl_500_xs_500      1000.0
```

**Step 2 — A retained line that cedes as much as the excess of loss.** We look for $R$ such that the surplus share cedes 1,000.

```python
ceded = lambda R: (np.maximum(0, 1 - R / V) * X).sum()
R_eq = optimize.brentq(lambda R: ceded(R) - 1000, 1000, 5000)
print(f"equivalent retained line: {R_eq:,.0f}  (cedes {ceded(R_eq):.0f})")
```
<!--output-->
```text
equivalent retained line: 2,714  (cedes 1000)
```

**What we see.** The retained line that cedes as much as the layer "500 xs 500" is 2,714 thousand dollars. In other words, the cedent would have to **keep** nearly \$2.7 million per risk in order to cede only 1,000: the layer, which comes into play only above 500 on each claim, is a **much more precise** way of cutting the tail. For the same amount ceded, the two treaties do not protect against the same years: the surplus share also cedes parts of small claims on large risks.

```python hide
Rr = optimize.brentq(lambda R: (np.maximum(0, 1 - R / V) * X).sum() - 1000, 1000, 5000)
NUM("R_eq", Rr)
assert t["quota_share_30"].sum() == 1207.5 and abs(t["surplus_1000"].sum() - 2560) < 1e-9 and t["xl_500_xs_500"].sum() == 1000
```
<!--output-->
```text
NUM R_eq 2714.2857142857147
```

### Application 6.2 — The coefficient of variation and the retention (section 6.1.1)

**Goal.** Measure what the cedent gains by capping each claim.

**Step 1 — CV of a capped claim.** We cap each claim at a retention $r$ and calculate the CV of the net claim, then that of the annual loss, $\sqrt{(1+\mathrm{CV}^2)/\lambda}$.

```python
lam = T.LAMBDA_2025
rows = []
for r in [1e5, 2.5e5, 5e5, 1e6, 2e6, np.inf]:
    xn = np.minimum(x, r)
    cv = xn.std() / xn.mean()
    rows.append({"retention": r, "cv_claim": cv, "cv_annual": np.sqrt((1 + cv ** 2) / lam)})
print(pd.DataFrame(rows).round(3).to_string(index=False))
```
<!--output-->
```text
 retention  cv_claim  cv_annual
  100000.0     0.851      0.083
  250000.0     1.202      0.099
  500000.0     1.547      0.117
 1000000.0     1.902      0.136
 2000000.0     2.258      0.156
       inf     2.508      0.171
```

**Step 2 — Equivalent portfolio size.** What portfolio (number of claims) would give, without reinsurance, the annual CV obtained with a retention of \$500,000?

```python
cv0 = x.std() / x.mean(); cv5 = np.minimum(x, 5e5).std() / np.minimum(x, 5e5).mean()
lam_equiv = lam * (1 + cv0 ** 2) / (1 + cv5 ** 2)
print(f"{lam_equiv:,.0f} claims a year, that is, {lam_equiv / lam:.1f} times the portfolio")
```
<!--output-->
```text
535 claims a year, that is, 2.1 times the portfolio
```

**What we see.** Capping at \$500,000 brings the CV of a claim from 2.51 down to 1.55 and that of the annual loss to 11.7%; getting the same regularity without reinsurance would take a portfolio **2.1 times larger**. Going lower (\$100,000) reduces the CV further, but at the price of a much higher ceded premium: this is the same trade-off as in section 6.3.

```python hide
xn5 = np.minimum(x, 5e5); xn1 = np.minimum(x, 1e5)
NUM("cv0", cv0); NUM("cv5", cv5); NUM("cva5", np.sqrt((1 + cv5 ** 2) / lam)); NUM("k_ratio", (1 + cv0 ** 2) / (1 + cv5 ** 2))
assert xn1.std() / xn1.mean() < cv5 < cv0
```
<!--output-->
```text
NUM cv0 2.507895989003917
NUM cv5 1.5472716674533313
NUM cva5 0.11668631277113
NUM k_ratio 2.1477418196681266
```

### Application 6.3 — The burning cost of a layer (section 6.2.1)

**Goal.** Calculate step by step (with pandas) the burning cost of the layer "\$1M xs \$1M", then measure the effect of each correction.

**Step 1 — Annual loss of the layer.** We apply the layer to each claim, then add up by year.

```python
a, L = 1e6, 1e6
per_year = claims.assign(loss=T.layer(claims["amount"], a, L)).groupby("accident_year")["loss"].sum()
t = pd.DataFrame({"raw": per_year, "factor": T.factor_2025(per_year.index.values)})
t["adjusted"] = t["raw"] * t["factor"]
print(t.assign(raw=t["raw"] / 1e6, adjusted=t["adjusted"] / 1e6).round(2).head(6).to_string())   # amounts in $ million
```
<!--output-->
```text
                raw  factor  adjusted
accident_year                        
2010           1.56    1.56      2.43
2011           3.18    1.51      4.81
2012           2.25    1.47      3.31
2013           2.10    1.43      2.99
2014           3.00    1.38      4.15
2015           0.84    1.34      1.13
```

**Step 2 — Averages and comparison with the truth.**

```python
truth = T.true_price(a, L)
for name in ["raw", "adjusted"]:
    print(f"{name:9s} ${t[name].mean()/1e6:.2f}M  ({t[name].mean()/truth - 1:+.0%} compared with the truth, ${truth/1e6:.2f}M)")
```
<!--output-->
```text
raw       $1.95M  (-26% compared with the truth, $2.63M)
adjusted  $2.50M  (-5% compared with the truth, $2.63M)
```

**Step 3 — Indexing at 4% out of habit.** We start again, inflating each claim by $1.04^{2025-t}$ before the layer.

```python
infl = np.array([T.layer(claims.loc[claims["accident_year"] == y, "amount"].values * 1.04 ** (2025 - y), a, L).sum() for y in t.index])
print(f"with 4% inflation: ${(infl * t['factor']).mean()/1e6:.2f}M")
```
<!--output-->
```text
with 4% inflation: $4.55M
```

**What we see.** The raw figure is \$1.95 million, the adjusted one \$2.50 million, the truth \$2.63 million: the exposure adjustment closes most of a 26% gap. The needless indexation at 4% gives \$4.55 million, **73% too much**: the layer amplifies inflation assumptions.

```python hide
NUM("bc_r", t["raw"].mean()); NUM("bc_a", t["adjusted"].mean()); NUM("bc_t", truth); NUM("bc_i", (infl * t["factor"]).mean())
NUM("r_err", 1 - t["raw"].mean() / truth); NUM("i_err", (infl * t["factor"]).mean() / truth - 1)
assert t["raw"].mean() < t["adjusted"].mean() < (infl * t["factor"]).mean()
```
<!--output-->
```text
NUM bc_r 1951204.4666666666
NUM bc_a 2498983.149580004
NUM bc_t 2628092.0358020714
NUM bc_i 4552745.988571543
NUM r_err 0.25755854814606005
NUM i_err 0.7323388703859011
```

### Application 6.4 — The exposure curve (section 6.2.2)

**Goal.** Estimate $G(d)=E[\min(X,d)]/E[X]$ and deduce the price of layers from it.

**Step 1 — The curve.**

```python
G = lambda d: T.empirical_lev(x, d) / x.mean()
for d in [1e5, 2.5e5, 5e5, 1e6, 2e6, 3e6]:
    print(f"G(${d/1e6:g}M) = {G(d):.3f}")
```
<!--output-->
```text
G($0.1M) = 0.378
G($0.25M) = 0.569
G($0.5M) = 0.735
G($1M) = 0.877
G($2M) = 0.964
G($3M) = 0.993
```

**Step 2 — Price by frequency × severity.** The expected loss of "$L$ xs $a$" is $\lambda\,E[X]\,(G(a+L)-G(a))$.

```python
for a, L in T.LAYERS:
    price = T.LAMBDA_2025 * x.mean() * (G(a + L) - G(a))
    print(f"{L/1e6:g} xs {a/1e6:g}: ${price/1e6:.2f}M  (truth ${T.true_price(a, L)/1e6:.2f}M)")
```
<!--output-->
```text
0.5 xs 0.5: $4.11M  (truth $4.47M)
1 xs 1: $2.52M  (truth $2.63M)
2 xs 2: $1.00M  (truth $1.42M)
```

**What we see.** The curve approach gives \$4.11, \$2.52 and \$1.00 million for the three layers, against true values of \$4.47, \$2.63 and \$1.42 million: the gaps are of the same order as those of the adjusted burning cost, because both use the same claims. 3.6% of the expected loss lies above \$2 million per claim, but these claims are only **15 out of 2,898**: the precision of $G$ at large values is low.

```python hide
ps = [T.LAMBDA_2025 * x.mean() * (G(a + L) - G(a)) for a, L in T.LAYERS]
for i in range(3):
    NUM(f"p{i+1}", ps[i]); NUM(f"v{i+1}", T.true_price(*T.LAYERS[i]))
NUM("above2", 1 - G(2e6)); NUM("n2", (x > 2e6).sum()); NUM("ntot", len(x))
```
<!--output-->
```text
NUM p1 4113631.361949321
NUM v1 4465085.120343618
NUM p2 2517526.2792484807
NUM v2 2628092.0358020714
NUM p3 1003665.2750282789
NUM v3 1422932.271331718
NUM above2 0.03563794688089872
NUM n2 15
NUM ntot 2898
```

### Application 6.5 — Fitting a GPD: stability across thresholds (section 6.2.3)

**Goal.** See how the tail index and the price of a layer vary with the threshold.

**Step 1 — The fits.**

```python
rows = []
for u in [2e5, 3e5, 5e5, 7.5e5, 1e6]:
    xi, beta, n = T.fit_gpd(claims, u)
    lam_u = T.exceedance_rate(claims, u)
    rows.append({"threshold": u, "n": n, "xi": xi, "beta": beta, "price_1xs1": T.gpd_price(1e6, 1e6, u, xi, beta, lam_u)})
print(pd.DataFrame(rows).round(3).to_string(index=False))
```
<!--output-->
```text
 threshold   n     xi       beta  price_1xs1
  200000.0 366  0.318 306656.347 2329996.465
  300000.0 259  0.217 397435.465 2403833.599
  500000.0 177  0.416 312974.734 2208253.719
  750000.0  87  0.205 539176.465 2440414.159
 1000000.0  49 -0.153 973149.529 2529452.430
```

**Step 2 — Confidence interval for $\xi$.** The approximate standard error of the estimator is $(1+\xi)/\sqrt n$.

```python
for r in rows:
    se = (1 + r["xi"]) / np.sqrt(r["n"])
    print(f"u = {r['threshold']:>9,.0f}  xi = {r['xi']:+.2f}  [{r['xi'] - 1.96*se:+.2f}, {r['xi'] + 1.96*se:+.2f}]")
```
<!--output-->
```text
u =   200,000  xi = +0.32  [+0.18, +0.45]
u =   300,000  xi = +0.22  [+0.07, +0.37]
u =   500,000  xi = +0.42  [+0.21, +0.62]
u =   750,000  xi = +0.20  [-0.05, +0.46]
u = 1,000,000  xi = -0.15  [-0.39, +0.08]
```

**What we see.** $\hat\xi$ goes from -0.15 to 0.42 depending on the threshold, and the price of "\$1M xs \$1M" from \$2.21 to \$2.53 million (truth \$2.63 million). The interval for $\hat\xi$ at the \$1 million threshold (49 excesses) contains **zero**: we do not even know whether the tail is heavy or light. No threshold gives a "stable" result; the report has to say so.

```python hide
xis = [r["xi"] for r in rows]; prs = [r["price_1xs1"] for r in rows]
NUM("xi_min", min(xis)); NUM("xi_max", max(xis)); NUM("pr_min", min(prs)); NUM("pr_max", max(prs)); NUM("pr_t", T.true_price(1e6, 1e6))
NUM("n_hi", rows[-1]["n"])
se_hi = (1 + rows[-1]["xi"]) / np.sqrt(rows[-1]["n"])
assert rows[-1]["xi"] - 1.96 * se_hi < 0 < rows[-1]["xi"] + 1.96 * se_hi
```
<!--output-->
```text
NUM xi_min -0.15275742739559262
NUM xi_max 0.4157030990878338
NUM pr_min 2208253.7187681845
NUM pr_max 2529452.429735458
NUM pr_t 2628092.0358020714
NUM n_hi 49
```

### Application 6.6 — Bootstrap: by years or by claims? (section 6.2.4)

**Goal.** Compare two ways of resampling and understand which one underestimates the uncertainty.

**Step 1 — By years (the book's method).**

```python
a, L = 2e6, 2e6
b_years = T.year_bootstrap(claims, a, L, B=1000)
print(f"by years: [{np.percentile(b_years, 2.5)/1e6:.2f}, {np.percentile(b_years, 97.5)/1e6:.2f}] $ million")
```
<!--output-->
```text
by years: [0.54, 1.53] $ million
```

**Step 2 — By claims.** We draw 2,898 claims with replacement, whatever their year, and calculate the adjusted average loss of the layer, each claim keeping its own year.

```python
rng = np.random.default_rng(3)
yr = claims["accident_year"].values; w = T.factor_2025(yr)
b_claims = []
for _ in range(1000):
    i = rng.integers(0, len(x), len(x))
    b_claims.append((T.layer(x[i], a, L) * w[i]).sum() / 15)
print(f"by claims: [{np.percentile(b_claims, 2.5)/1e6:.2f}, {np.percentile(b_claims, 97.5)/1e6:.2f}] $ million")
```
<!--output-->
```text
by claims: [0.45, 1.66] $ million
```

**What we see.** The two intervals are \$0.99 and \$1.21 million wide. The bootstrap by claims fixes the total number of claims and **ignores how much the number of claims varies from one year to the next**; it treats claims from different years as interchangeable. Its assumptions differ from those of the bootstrap by years, and so does its result: an interval 123% as wide as the one by years. Neither is "the right one": we choose the one whose assumptions match the way the data are produced (here, years with different exposures). In both cases, the truth (\$1.42 million) falls inside the interval.

```python hide
w_y = np.percentile(b_years, 97.5) - np.percentile(b_years, 2.5); w_c = np.percentile(b_claims, 97.5) - np.percentile(b_claims, 2.5)
NUM("w_years", w_y); NUM("w_claims", w_c); NUM("ratio_w", w_c / w_y); NUM("true3", T.true_price(a, L))
assert np.percentile(b_claims, 2.5) < T.true_price(a, L) < np.percentile(b_claims, 97.5) and np.percentile(b_years, 2.5) < T.true_price(a, L) < np.percentile(b_years, 97.5)
```
<!--output-->
```text
NUM w_years 988569.8428153803
NUM w_claims 1211341.1533306157
NUM ratio_w 1.2253470628648733
NUM true3 1422932.271331718
```

### Application 6.7 — A catastrophe layer (section 6.2.5)

**Goal.** Estimate a catastrophe layer with 40 years of data, and measure what we do not know.

**Step 1 — Fitted Pareto distribution.**

```python
alpha, p = T.pareto_cat(cat)
print(f"alpha = {alpha:.2f}  frequency of years with an event = {p:.1%}  ({(c > 0).sum()} years)")
```
<!--output-->
```text
alpha = 1.33  frequency of years with an event = 42.5%  (17 years)
```

**Step 2 — The layer "\$10M xs \$10M".**

```python
a, L = 1e7, 1e7
emp = T.layer(c, a, L).mean()
par = T.pareto_price(a, L, p, alpha)
print(f"empirical ${emp/1e6:.2f}M | Pareto ${par/1e6:.2f}M | truth ${T.true_cat_price(a, L)/1e6:.2f}M")
print(f"years hit in the history: {(c > a).sum()} out of {len(c)}")
```
<!--output-->
```text
empirical $0.26M | Pareto $0.31M | truth $0.50M
years hit in the history: 2 out of 40
```

**What we see.** In the history, the layer is hit in only 2 years out of 40; the empirical expected loss is \$0.26 million and rests on those years alone. The true price of \$0.50 million corresponds to a ROL of 5.0% and a payback period of 20 years: **40 years of history are not enough to check it**.

```python hide
NUM("hit", (c > 1e7).sum()); NUM("emp", emp); NUM("v10", T.true_cat_price(a, L)); NUM("rol", T.true_cat_price(a, L) / L); NUM("pb", L / T.true_cat_price(a, L))
```
<!--output-->
```text
NUM hit 2
NUM emp 261668.25
NUM v10 502097.5209808956
NUM rol 0.05020975209808956
NUM pb 19.916449657954978
```

### Application 6.8 — The risk loading (section 6.2.6)

**Goal.** Calculate the technical premium of a layer under two principles, and measure how sensitive it is to their parameters.

**Step 1 — The distribution of the annual loss of the layer "\$1M xs \$1M".**

```python
ch = T.true_annual_loss(1e6, 1e6, N=20000, seed=5)
E, sd, var995 = ch.mean(), ch.std(), np.percentile(ch, 99.5)
K = var995 - E
print(f"E = {E/1e6:.2f}  standard deviation = {sd/1e6:.2f}  99.5% VaR = {var995/1e6:.2f}  K = {K/1e6:.2f} ($ million)")
```
<!--output-->
```text
E = 2.61  standard deviation = 1.43  99.5% VaR = 7.04  K = 4.43 ($ million)
```

**Step 2 — Grids of parameters.**

```python
print("Standard deviation principle: relative loading for each k")
print({k: f"{k*sd/E:.0%}" for k in [0.05, 0.10, 0.15, 0.20, 0.30]})
print("Cost of capital: relative loading for each i")
print({i: f"{i*K/E:.0%}" for i in [0.04, 0.06, 0.08, 0.10, 0.12]})
```
<!--output-->
```text
Standard deviation principle: relative loading for each k
{0.05: '3%', 0.1: '5%', 0.15: '8%', 0.2: '11%', 0.3: '16%'}
Cost of capital: relative loading for each i
{0.04: '7%', 0.06: '10%', 0.08: '14%', 0.1: '17%', 0.12: '20%'}
```

**What we see.** The expected loss is \$2.61 million, the standard deviation \$1.43 million, the unexpected loss $K$ \$4.43 million. The relative loading goes from 3% to 16% with the standard deviation principle ($k$ from 0.05 to 0.30), from 7% to 20% with the cost of capital (from 4% to 12%): **the parameters matter as much as the principle**.

```python hide
NUM("e", E); NUM("sd", sd); NUM("k", K); NUM("c_lo", 0.05 * sd / E); NUM("c_hi", 0.30 * sd / E); NUM("i_lo", 0.04 * K / E); NUM("i_hi", 0.12 * K / E)
```
<!--output-->
```text
NUM e 2607840.6791623537
NUM sd 1434151.3677700786
NUM k 4430343.652755003
NUM c_lo 0.027496913044372257
NUM c_hi 0.16498147826623352
NUM i_lo 0.06795420729732682
NUM i_hi 0.20386262189198046
```

### Application 6.9 — Comparing programs (section 6.3.2)

**Goal.** Redo the book's comparison with your own parameters.

**Step 1 — The gross result.**

```python
simu = T.simulate(N=10000, seed=11)
gross = simu["gross"]
premium = gross.mean() / 0.70
result = 0.75 * premium - gross
q = lambda r: np.percentile(r, 0.5)
K0 = result.mean() - q(result)
print(f"K without reinsurance: ${K0/1e6:.2f}M  ruin at $8M: {(result < -8e6).mean():.2%}")
```
<!--output-->
```text
K without reinsurance: $13.94M  ruin at $8M: 3.03%
```

**Step 2 — A function that evaluates a program.**

```python
def assess(recoveries, ceded_premium):
    r = result + recoveries - ceded_premium
    K = r.mean() - q(r)
    return {"cost": ceded_premium - recoveries.mean(), "K": K, "saving": K0 - K, "ruin": (r < -8e6).mean()}
```

**Step 3 — Quota share: what share to cede?** With a 25% commission, we vary $\alpha$.

```python
for alpha in [0.1, 0.2, 0.3, 0.4]:
    b = assess(alpha * gross + 0.25 * alpha * premium, alpha * premium)
    print(f"alpha {alpha:.0%}: cost ${b['cost']/1e6:.2f}M  K ${b['K']/1e6:.1f}M  cost per $ saved {b['cost']/b['saving']:.3f}")
```
<!--output-->
```text
alpha 10%: cost $0.21M  K $12.5M  cost per $ saved 0.148
alpha 20%: cost $0.41M  K $11.2M  cost per $ saved 0.148
alpha 30%: cost $0.62M  K $9.8M  cost per $ saved 0.148
alpha 40%: cost $0.82M  K $8.4M  cost per $ saved 0.148
```

**Step 4 — Excess of loss: what retention?** The same 35% loading for a layer with a limit of \$1 million.

```python
for a in [2.5e5, 5e5, 1e6, 2e6]:
    rec = T.aggregate(simu, T.layer(simu["claims"], a, 1e6))
    b = assess(rec, 1.35 * rec.mean())
    print(f"retention ${a/1e6:g}M: cost {b['cost']/1e6:.2f}  capital saved {b['saving']/1e6:.2f}  per $ {b['cost']/b['saving']:.2f}")
```
<!--output-->
```text
retention $0.25M: cost 3.43  capital saved 5.49  per $ 0.63
retention $0.5M: cost 1.99  capital saved 4.53  per $ 0.44
retention $1M: cost 0.88  capital saved 2.96  per $ 0.30
retention $2M: cost 0.29  capital saved 1.38  per $ 0.21
```

**What we see.** The quota share costs \$0.41 million for 20% and \$0.82 million for 40%: its cost and its effect on $K$ are **proportional** to $\alpha$, so the cost per dollar stays constant (0.148). For the excess of loss, the retention changes everything: with a retention of \$250,000 the cedent pays a premium of \$13.24 million to recover 34% of its average claims; with a retention of \$2 million it pays \$1.10 million for a protection that is hit far less often (about 1.3 expected claims a year above \$2 million, against 26 above \$250,000).

```python hide
b20 = assess(0.2 * gross + 0.25 * 0.2 * premium, 0.2 * premium); b40 = assess(0.4 * gross + 0.25 * 0.4 * premium, 0.4 * premium)
NUM("qs_cost", b20["cost"]); NUM("qs_cost4", b40["cost"]); NUM("qs_ratio", b20["cost"] / b20["saving"])
assert abs(b20["cost"] / b20["saving"] - b40["cost"] / b40["saving"]) < 0.02
r_low = T.aggregate(simu, T.layer(simu["claims"], 2.5e5, 1e6)); r_high = T.aggregate(simu, T.layer(simu["claims"], 2e6, 1e6))
NUM("xl_share_low", r_low.mean() / gross.mean()); NUM("xl_prem_low", 1.35 * r_low.mean()); NUM("xl_prem_high", 1.35 * r_high.mean())
```
<!--output-->
```text
NUM qs_cost 412259.6244171439
NUM qs_cost4 824519.2488342877
NUM qs_ratio 0.1478540526394266
NUM xl_share_low 0.33983809022791656
NUM xl_prem_low 13239593.96508
NUM xl_prem_high 1099912.9279500002
```

### Application 6.10 — Counterparty and exhaustion (section 6.3.4)

**Goal.** Vary the reinsurer's probability of default, then the number of reinstatements.

**Step 1 — Reinsurer's default on a stop-loss.**

```python
rec = T.layer(gross, 38e6, 10e6); cost_sl = 1.4 * rec.mean()
rng = np.random.default_rng(5)
ruins = {}
for pd_def in [0.0, 0.005, 0.02, 0.05]:
    d = rng.random(len(gross)) < pd_def
    r = result + np.where(d, 0.5 * rec, rec) - cost_sl
    ruins[pd_def] = (r < -8e6).mean()
    print(f"default {pd_def:.1%} (independent): ruin {ruins[pd_def]:.3%}")
```
<!--output-->
```text
default 0.0% (independent): ruin 0.020%
default 0.5% (independent): ruin 0.020%
default 2.0% (independent): ruin 0.040%
default 5.0% (independent): ruin 0.140%
```

**Step 2 — Annual limit of a layer "\$2M xs \$2M".** The annual loss `ch2` is that of the truth; we vary the number of reinstatements $k$ (annual limit of $(1+k)\times2$ million dollars).

```python
ch2 = T.true_annual_loss(2e6, 2e6)
for k in [0, 1, 2, 3]:
    cap = (1 + k) * 2e6
    print(f"{k} reinstatement(s): cap reached in {(ch2 >= cap).mean():.1%} of years; covers {np.minimum(ch2, cap).mean() / ch2.mean():.1%} of the expected loss")
```
<!--output-->
```text
0 reinstatement(s): cap reached in 36.6% of years; covers 73.7% of the expected loss
1 reinstatement(s): cap reached in 7.7% of years; covers 95.3% of the expected loss
2 reinstatement(s): cap reached in 1.1% of years; covers 99.4% of the expected loss
3 reinstatement(s): cap reached in 0.1% of years; covers 99.9% of the expected loss
```

**What we see.** An **independent** default at 5% a year takes the probability of ruin from 0.02% to 0.14%: little in percentage points, but much more in proportion (these probabilities rest on only a few simulated years: read them as orders of magnitude). The annual limit matters more: with no reinstatement, the cover **honors only 74% of the expected loss**, with one reinstatement 95%, with three 100%.

```python hide
NUM("ru0", ruins[0.0]); NUM("ru5", ruins[0.05])
for k in [0, 1, 3]:
    NUM(f"cov{k}", np.minimum(ch2, (1 + k) * 2e6).mean() / ch2.mean())
assert ruins[0.0] <= ruins[0.05]
```
<!--output-->
```text
NUM ru0 0.0002
NUM ru5 0.0014
NUM cov0 0.7370814539100338
NUM cov1 0.9531587245707825
NUM cov3 0.9991250438543366
```

## Exercises

### Exercise 6.1 ⭐ — Quota share with commission (section 6.1.2)

A cedent collects \$10 million of premiums, has \$3 million of expenses (30%) and suffers \$7 million of claims. It cedes **40%** under a quota share with a ceding commission of **30%** of the ceded premium. Calculate the ceded premium, the ceded claims, the commission, then the result of the cedent and of the reinsurer before and after. What happens if the claims amount to \$8 million?

### Exercise 6.2 ⭐ — Surplus share (section 6.1.2)

A retained line of \$500,000 is set. A risk with a sum insured of \$2 million suffers a claim of \$1.2 million; its premium is \$20,000. A second risk of \$400,000 suffers a claim of \$300,000. Calculate the ceded shares of claim and premium.

### Exercise 6.3 ⭐ — A per risk layer (section 6.1.3)

The layer "300 xs 200" (in thousands of dollars) applies to the claims 150, 250, 400 and 700. Calculate the recoveries and the net amount. Same question with an annual limit of 400.

### Exercise 6.4 ⭐⭐ — Reinstatements (section 6.1.3)

A layer "1,000 xs 1,000" (in thousands of dollars) costs 400 a year. It has **two** reinstatements: the first at 100% pro rata as to amount, the second at 50%. The year's claims hit the layer for 600, 1,000, 1,000 then 500. Calculate the reinsurer's payments (annual limit $3\times1{,}000$), the reinstatement premiums and the net cost.

### Exercise 6.5 ⭐⭐ — Capping beats growing (section 6.1.1)

A portfolio has $\lambda=100$ claims a year, with coefficient of variation $\mathrm{CV}(X)=3$. Calculate the CV of the annual loss. What would it be with a portfolio four times larger? With a cap that brings the CV of a claim down to 1? What do you conclude?

### Exercise 6.6 ⭐ — Burning cost by hand (section 6.2.1)

The annual losses (in millions of dollars) of a layer over five years are 0.8, 0, 2.4, 0.5 and 1.2, for exposures of 100, 110, 120, 130 and 140 respectively. What is the pure premium for an exposure of 150? How far is it from the raw average?

### Exercise 6.7 ⭐⭐ — The leverage of inflation (section 6.2.1)

Four claims of \$0.9, \$1.2, \$1.5 and \$2.5 million go through the layer "\$1M xs \$1M". With 5% inflation a year for three years, by how much does the cost of the layer increase? Compare with the increase in the claims.

### Exercise 6.8 ⭐⭐ — Pareto and layer prices (section 6.2.2)

There are 10 claims a year above \$1 million, and they follow a Pareto distribution with parameter $\alpha$: $P(X>x\mid X>10^6)=(10^6/x)^{\alpha}$, with $x$ in dollars. Calculate the expected annual loss of "\$2M xs \$1M" for $\alpha=2.5$, then $\alpha=1.5$. Comment.

### Exercise 6.9 ⭐⭐ — The GPD formula (section 6.2.3)

With $u=500{,}000$, $\xi=0.3$, $\beta=400{,}000$ and $\lambda_u=12$ a year, calculate the expected annual loss of "\$1M xs \$1M" with the closed formula, then by numerical integration of the survival function. What does the price become if $\xi$ goes to 0.5?

### Exercise 6.10 ⭐⭐⭐ — Do bootstrap intervals cover the truth? (section 6.2.4)

Replay "fifteen years of observation" 200 times under the truth, calculate the bootstrap interval by years for the layer "\$2M xs \$2M", and measure the **share of the intervals that contain the truth**. Is it 95%?

### Exercise 6.11 ⭐⭐⭐ — Quota share or excess of loss? (section 6.3.2)

In the study of application 6.9 (25% commission), what quota share $\alpha$ saves as much capital as the excess of loss "\$1M xs \$1M" with a 35% loading? What does it cost? At what commission would the quota share cost as much as the excess of loss?

### Exercise 6.12 ⭐⭐⭐ — Sizing a stop-loss (section 6.3.2)

With the book's limit of \$10 million and loading of 40%, what is the **highest retention** (and so the cheapest) that keeps the probability of ruin at \$8 million below 1%? Give the corresponding cost.

## Solutions

### Solution 6.1

All amounts are in millions of dollars. Ceded premium $0.4\times10=4$; ceded claims $0.4\times7=2.8$; commission $0.3\times4=1.2$. **Before**: $10-3-7=0$. **After**, the cedent keeps a premium of 6, claims of $4.2$ and expenses of $3-1.2=1.8$: $6-4.2-1.8=0$. The reinsurer: $4-2.8-1.2=0$. The commission covers the expenses exactly: with a loss ratio of 70%, everyone breaks even. With \$8 million of claims: before, $10-3-8=-1$; after, the cedent has $6-4.8-1.8=-0.6$ and the reinsurer $4-3.2-1.2=-0.4$: the loss is **shared 60/40**, like the premium.

```python hide
assert abs((10 - 3 - 7)) < 1e-9 and abs((6 - 4.2 - 1.8)) < 1e-9 and abs(4 - 2.8 - 1.2) < 1e-9
assert abs((6 - 4.8 - 1.8) + 0.6) < 1e-9 and abs((4 - 3.2 - 1.2) + 0.4) < 1e-9
```

### Solution 6.2

First risk: cession rate $\tau=1-500{,}000/2{,}000{,}000=75\%$; ceded claim $0.75\times1.2=0.9$ million dollars, kept $0.3$ million; ceded premium $0.75\times20{,}000=15{,}000$ dollars. Second risk: the sum insured (400,000) is below the retained line: $\tau=0$; nothing is ceded, and the claim of \$300,000 stays with the cedent.

### Solution 6.3

Payments: $150\to0$; $250\to50$; $400\to200$ (the claim exceeds 200 by 200, limit 300); $700\to300$ (exceeds by 500, capped at 300). Total **550**, net $1{,}500-550=950$. With an annual limit of 400, the reinsurer pays $\min(550,\,400)=400$ and the net amount is $1{,}100$.

```python hide
pay = T.layer([150, 250, 400, 700], 200, 300)
assert list(pay) == [0, 50, 200, 300] and pay.sum() == 550 and min(pay.sum(), 400) == 400
```

### Solution 6.4

Annual limit $3{,}000$. First claim on the layer: 600 paid; 600 restored at 100%: premium $400\times600/1000=240$ (400 of capacity left at 100%). Second: 1,000 paid (total 1,600); 400 restored at 100% ($400\times400/1000=160$), then 600 at 50% ($0.5\times400\times600/1000=120$). Third: 1,000 paid (total 2,600); the remaining capacity of the second reinstatement is 400 at 50%: $0.5\times400\times400/1000=80$. Fourth: 500 claimed, but only $3{,}000-2{,}600=400$ of the annual limit is left: 400 paid, nothing restored.

**Payments: $600+1{,}000+1{,}000+400=3{,}000$; reinstatement premiums: $240+160+120+80=600$**; net cost $400+600-3{,}000=-2{,}000$, that is, a gain of 2,000.

```python
def reinstatements(losses, L, premium, reinst_rates, cap):
    """reinst_rates: list of rates (one per reinstatement); each one has a capacity of L"""
    left = [L] * len(reinst_rates); paid = reinst_premium = 0.0
    for p in losses:
        p = min(p, L, cap - paid)
        paid += p; to_restore = p
        for j, t in enumerate(reinst_rates):
            r = min(to_restore, left[j]); reinst_premium += t * premium * r / L; left[j] -= r; to_restore -= r
    return paid, reinst_premium
print(reinstatements([600, 1000, 1000, 500], 1000, 400, [1.0, 0.5], 3000))
```
<!--output-->
```text
(3000.0, 600.0)
```

```python hide
assert reinstatements([600, 1000, 1000, 500], 1000, 400, [1.0, 0.5], 3000) == (3000.0, 600.0)
```

### Solution 6.5

$\mathrm{CV}(S)=\sqrt{(1+9)/100}=0.316$. With four times more claims: $\sqrt{10/400}=0.158$, half as much. With a cap that brings the CV of a claim down to 1: $\sqrt{(1+1)/100}=0.141$, **better** than the quadrupled portfolio. The ratio of equivalent sizes is $(1+9)/(1+1)=5$: capping is equivalent to multiplying the portfolio by 5. Conclusion: non-proportional reinsurance brings a regularity that pooling alone cannot give.

```python hide
assert abs(np.sqrt(10 / 100) - 0.3162) < 1e-3 and abs(np.sqrt(10 / 400) - 0.1581) < 1e-3 and abs(np.sqrt(2 / 100) - 0.1414) < 1e-3
```

### Solution 6.6

Factors $150/E_t$: 1.5, 1.364, 1.25, 1.154 and 1.071. Adjusted losses: $0.8\times1.5=1.2$; $0$; $2.4\times1.25=3.0$; $0.5\times1.154=0.577$; $1.2\times1.071=1.286$. Their sum is 6.063, and the **average is \$1.213 million**. The raw average is $4.9/5=0.98$ million dollars: the gap (+24%) comes from the growing exposure.

```python hide
E_t = np.array([100, 110, 120, 130, 140.]); ch_ = np.array([0.8, 0, 2.4, 0.5, 1.2])
assert abs((ch_ * 150 / E_t).mean() - 1.2125) < 5e-4 and abs(ch_.mean() - 0.98) < 1e-9
```

### Solution 6.7

Inflation coefficient: $1.05^3=1.1576$. Claims, in millions of dollars: $0.9\to1.042$; $1.2\to1.389$; $1.5\to1.736$; $2.5\to2.894$. Losses of the layer (limit of 1): before, $0+0.2+0.5+1=1.7$; after, $0.042+0.389+0.736+1=2.167$. The cost of the layer rises by **27.5%**, while the claims rise by 15.8%: this is the leverage effect (the last claim was already capped, and the first one enters the layer).

```python hide
cl = np.array([0.9, 1.2, 1.5, 2.5]) * 1e6
before, after = T.layer(cl, 1e6, 1e6).sum(), T.layer(cl * 1.05 ** 3, 1e6, 1e6).sum()
assert abs(before - 1.7e6) < 1 and abs(after - 2.16745e6) < 10
NUM("lev", after / before - 1)
```
<!--output-->
```text
NUM lev 0.2749705882352944
```

### Solution 6.8

With $\lambda_u=10$ and $u=10^6$, the expected loss is
$$10\int_{10^6}^{3\times10^6}\Bigl(\frac{10^6}{x}\Bigr)^\alpha dx=10\cdot\frac{10^{6\alpha}}{\alpha-1}\bigl[(10^6)^{1-\alpha}-(3\cdot10^6)^{1-\alpha}\bigr].$$
For $\alpha=2.5$: \$5.38 million. For $\alpha=1.5$: \$8.45 million, **1.6 times more**: with a somewhat heavier tail, the price of the same layer goes up by more than half, hence the importance of $\alpha$.

```python hide
pareto = lambda lam_u, u, al, a, L: lam_u * u ** al / (al - 1) * (a ** (1 - al) - (a + L) ** (1 - al))
p25, p15 = pareto(10, 1e6, 2.5, 1e6, 2e6), pareto(10, 1e6, 1.5, 1e6, 2e6)
assert abs(integrate.quad(lambda t: 10 * (1e6 / t) ** 2.5, 1e6, 3e6)[0] - p25) < 1
NUM("pa25", p25); NUM("pa15", p15); NUM("ratio_pa", p15 / p25)
```
<!--output-->
```text
NUM pa25 5383666.068467499
NUM pa15 8452994.616207484
NUM ratio_pa 1.5701186716830846
```

### Solution 6.9

The formula is
$$\lambda_u\frac{\beta}{1-\xi}\Bigl[\Bigl(1+\xi\,\frac{a-u}{\beta}\Bigr)^{1-1/\xi}-\Bigl(1+\xi\,\frac{a+L-u}{\beta}\Bigr)^{1-1/\xi}\Bigr],$$
with $a=10^6$ and $L=10^6$.

```python
u, beta, lam_u = 5e5, 4e5, 12
for xi in [0.3, 0.5]:
    formula = T.gpd_price(1e6, 1e6, u, xi, beta, lam_u)
    numerical = integrate.quad(lambda t: lam_u * (1 + xi * (t - u) / beta) ** (-1 / xi), 1e6, 2e6)[0]
    print(f"xi = {xi}: formula ${formula/1e6:.4f}M  integration ${numerical/1e6:.4f}M")
```
<!--output-->
```text
xi = 0.3: formula $2.0805M  integration $2.0805M
xi = 0.5: formula $2.5686M  integration $2.5686M
```

The two calculations agree (\$2.080 million for $\xi=0.3$); when we go to $\xi=0.5$, the price becomes \$2.569 million, **23% more** for a change of 0.2 in the tail index.

```python hide
f03, f05 = T.gpd_price(1e6, 1e6, 5e5, 0.3, 4e5, 12), T.gpd_price(1e6, 1e6, 5e5, 0.5, 4e5, 12)
assert abs(integrate.quad(lambda t: 12 * (1 + 0.3 * (t - 5e5) / 4e5) ** (-1 / 0.3), 1e6, 2e6)[0] - f03) < 1
NUM("g03", f03); NUM("g05", f05); NUM("g_ratio", f05 / f03 - 1)
```
<!--output-->
```text
NUM g03 2080494.874967318
NUM g05 2568561.8729096996
NUM g_ratio 0.23459178093387445
```

### Solution 6.10

```python
rng = np.random.default_rng(2026)
a, L, B_out, truth = 2e6, 2e6, 200, T.true_price(2e6, 2e6)
inside = 0
for _ in range(B_out):
    per_year = np.array([T.layer(T.draw_true_claims(rng, rng.poisson(160 * 1.03 ** i)), a, L).sum() * 1.03 ** (14 - i) * 1.03 for i in range(15)])
    boot = per_year[rng.integers(0, 15, (300, 15))].mean(axis=1)
    inside += np.percentile(boot, 2.5) <= truth <= np.percentile(boot, 97.5)
print(f"empirical coverage: {inside / B_out:.1%}")
```
<!--output-->
```text
empirical coverage: 91.0%
```

The coverage is 91%, **below the 95% announced**: with fifteen observations of a heavy-tailed variable, the bootstrap by years underestimates the uncertainty (a resample cannot invent a year worse than those observed). A bootstrap interval is a **minimum** of uncertainty.

```python hide
NUM("cover", inside / B_out)
assert 0.6 < inside / B_out < 0.97
```
<!--output-->
```text
NUM cover 0.91
```

### Solution 6.11

Under a quota share, $K$ is proportional to the share kept: a quota share $\alpha$ saves $\alpha K_0$. The excess of loss "\$1M xs \$1M" saves \$2.96 million, hence $\alpha^\star=21.2\%$. The cost of the quota share is $\alpha(0.75\,P-E[S])$ with $P=E[S]/0.7$, that is, \$0.44 million, against \$0.88 million for the excess of loss. The commission that would make the quota share cost as much as the excess of loss is 20.0% (instead of 25%): **the quota share is cheaper only because the commission pays back the expenses**.

```python hide
xl1m = T.aggregate(simu, T.layer(simu["claims"], 1e6, 1e6))
bx = assess(xl1m, 1.35 * xl1m.mean())
a_star = bx["saving"] / K0
cost_qs = lambda comm: a_star * premium * (1 - comm) - a_star * gross.mean()
comm_eq = optimize.brentq(lambda cm: cost_qs(cm) - bx["cost"], 0, 0.9)
NUM("x_dk", bx["saving"]); NUM("a_star", a_star); NUM("c_qs", cost_qs(0.25)); NUM("c_xl", bx["cost"]); NUM("comm", comm_eq)
b_chk = assess(a_star * gross + 0.25 * a_star * premium, a_star * premium)
assert abs(b_chk["saving"] / bx["saving"] - 1) < 0.05 and abs(b_chk["cost"] / cost_qs(0.25) - 1) < 0.05
```
<!--output-->
```text
NUM x_dk 2955755.5482
NUM a_star 0.21201224205775812
NUM c_qs 437020.4364128392
NUM c_xl 877657.48588
NUM comm 0.19958621922992809
```

### Solution 6.12

We scan the retention of a stop-loss with a limit of \$10 million and keep the highest one for which ruin stays below 1%.

```python
res = []
for a in np.arange(34, 42, 0.5):
    rec = T.layer(gross, a * 1e6, 10e6)
    b = assess(rec, 1.4 * rec.mean()); res.append((a, b["cost"], b["ruin"]))
ok = [r for r in res if r[2] < 0.01]
print("retention $%.1fM | cost $%.3fM | ruin %.2f%%" % (ok[-1][0], ok[-1][1] / 1e6, 100 * ok[-1][2]) if ok else "no retention is enough")
```
<!--output-->
```text
retention $38.5M | cost $0.032M | ruin 0.02%
```

The highest retention is \$38.5 million, for a cost of \$0.032 million a year and a ruin probability of 0.02%. Above it, some of the years in which the capital of \$8 million is used up (gross loss above \$38.9 million) are no longer covered: **the retention must stay below the point where the capital is exhausted**.

```python hide
res = []
for a_ in np.arange(34, 42, 0.5):
    rec_ = T.layer(gross, a_ * 1e6, 10e6)
    b_ = assess(rec_, 1.4 * rec_.mean()); res.append((a_, b_["cost"], b_["ruin"]))
ok_ = [r for r in res if r[2] < 0.01]
NUM("rmax", ok_[-1][0]); NUM("cmax", ok_[-1][1]); NUM("ruinmax", ok_[-1][2]); NUM("ruin_threshold", 0.75 * premium + 8e6)
assert ok_ and ok_[-1][0] < 41
```
<!--output-->
```text
NUM rmax 38.5
NUM cmax 31785.67775999999
NUM ruinmax 0.0002
NUM ruin_threshold 38919471.831285715
```
