# Chapter 5: ➕ Life Insurance — exercises and applications

> 🧭 This workbook chapter goes with chapter 5 of the book (life tables, life insurance mathematics, the Lee–Carter model). It contains **eight guided applications** (small studies on the volume's data), then **twelve graded exercises** (⭐ direct, ⭐⭐ requires some reasoning, ⭐⭐⭐ more delicate), all solved at the end. The data are **simulated** (`build/risk_data5.py`): the programmed truth is known and serves as the judge. The file is **self-contained**: it reloads its data and its tools (`build/tools_ch05.py`). Try each question before reading the solution.

```python
import os, sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np, pandas as pd
from tools_ch05 import *

pop = load()                                                      # deaths and exposures (sex, age, year)
M = {s: surface(pop, s) for s in "FM"}; E = {s: surface(pop, s, "exposure") for s in "FM"}; D = {s: surface(pop, s, "deaths") for s in "FM"}
AX, BX, KT = truth()                                             # programmed truth (a_x, b_x, k_t)
pf = pd.read_csv(os.path.join(DATA, "life_portfolio.csv"))
ages = np.arange(100)
I = 0.02; V_, D_ = 1 / (1 + I), I / (1 + I)                       # technical rate for illustration
a30 = np.arange(30, 100)
P_GM = {s: gm_fit(a30, D[s][2019].loc[a30].to_numpy(), E[s][2019].loc[a30].to_numpy()) for s in "FM"}      # Gompertz–Makeham 2019
Q = {s: extend(q_from_m(M[s][2019].to_numpy()), P_GM[s]) for s in "FM"}                                 # 2019 q_x closed at age 120
T = {s: life_table(Q[s]) for s in "FM"}
print({s: (round(float(T[s].e[0]), 2), round(float(T[s].e[65]), 2)) for s in "FM"})
```
<!--output-->
```text
{'F': (74.39, 14.45), 'M': (71.54, 12.68)}
```

```python hide
def NUM(key, value):
    print("NUM", key, value)
```

## Applications

### Application 5.1 — Period table for men and comparison with the truth (section 5.1)

**Goal.** Build the 2019 table for men, compare the life expectancies of the two sexes, and judge the estimation error against the programmed truth.

**Step 1: the table.** The setup cell has already built `T["M"]` (and `T["F"]`): observed rates, $q=1-e^{-m}$, closure at age 120 by the Gompertz–Makeham law fitted on ages 30 to 99.

**Step 2: compare with the true table.** Compute the table obtained with the true rates $m_x=\exp(a_x+b_xk_t)$ of 2019 (function `true_m`) and compare $e_0$ and $e_{65}$ for both sexes.

```python
true_tab = {s: life_table(extend(q_from_m(true_m(s, 2019)), P_GM[s])) for s in "FM"}
for s in "FM":
    print(s, "e0 estimated", round(T[s].e[0], 2), "true", round(true_tab[s].e[0], 2), "| e65 estimated", round(T[s].e[65], 2), "true", round(true_tab[s].e[65], 2))
```
<!--output-->
```text
F e0 estimated 74.39 true 74.37 | e65 estimated 14.45 true 14.5
M e0 estimated 71.54 true 71.53 | e65 estimated 12.68 true 12.66
```

**Step 3: the excess mortality of men.** Does the men/women ratio of rates vary with age? A ratio computed age by age is very noisy (a few dozen deaths per cell): group by ten-year age bands, dividing the total deaths by the total exposures of the band.

```python
def decade_rate(s, a0):
    cols = slice(a0, a0 + 9)
    return D[s][2019].loc[cols].sum() / E[s][2019].loc[cols].sum()
ratios = {f"{a0}–{a0 + 9}": round(float(decade_rate("M", a0) / decade_rate("F", a0)), 2) for a0 in range(30, 90, 10)}
print(ratios)
print("gap in life expectancy at age 65 (F − M):", round(T["F"].e[65] - T["M"].e[65], 2), "years")
```
<!--output-->
```text
{'30–39': 1.47, '40–49': 1.23, '50–59': 1.32, '60–69': 1.32, '70–79': 1.3, '80–89': 1.33}
gap in life expectancy at age 65 (F − M): 1.77 years
```

**Conclusion.** The gaps between estimated and true values are a few hundredths of a year (a population of several million people). The men/women ratio is **roughly constant** around 1.3: this is a property of the simulation (male mortality programmed at 1.35 times female mortality, attenuated by a more favorable trend). On real data, it varies markedly with age, with a maximum among young adults.

```python hide
NUM("e0M", round(T["M"].e[0], 2)); NUM("e65M", round(T["M"].e[65], 2)); NUM("e65M_v", round(true_tab["M"].e[65], 2))
NUM("e0F", round(T["F"].e[0], 2)); NUM("e65F", round(T["F"].e[65], 2)); NUM("e65F_v", round(true_tab["F"].e[65], 2))
NUM("ratio_min", min(ratios.values())); NUM("ratio_max", max(ratios.values()))
NUM("gap65", round(T["F"].e[65] - T["M"].e[65], 2))
assert abs(T["M"].e[65] - true_tab["M"].e[65]) < 0.1 and all(1.1 < r < 1.5 for r in ratios.values())
```
<!--output-->
```text
NUM e0M 71.54
NUM e65M 12.68
NUM e65M_v 12.66
NUM e0F 74.39
NUM e65F 14.45
NUM e65F_v 14.5
NUM ratio_min 1.23
NUM ratio_max 1.47
NUM gap65 1.77
```

### Application 5.2 — Smoothing the rates of a portfolio: raw, Gompertz–Makeham, Whittaker–Henderson (section 5.1.4)

**Goal.** Compare three estimates of the mortality of the insured by age and judge which one comes closest to the programmed truth (0.75 × the population).

**Step 1: the raw rates.** We rebuild the contract-year rows, then deaths and exposures by age.

```python
L = policy_year_rows(pf)
L["m_ref"] = [M[s].loc[a, t] for s, a, t in zip(L["sex"], L["age"], L["year"])]
L["expected"] = L["expo"] * L["m_ref"]
g = L.groupby("age").agg(D=("deaths", "sum"), E=("expo", "sum"), exp_d=("expected", "sum")).reset_index()
g = g[(g["age"] >= 30) & (g["age"] <= 79) & (g["E"] > 0)].reset_index(drop=True)
g["raw"] = g["D"] / g["E"]
g["true"] = 0.75 * g["exp_d"] / g["E"]         # expected rate from the population table × 0.75 (by age, with the actual composition)
print(g[["age", "D", "E", "raw", "true"]].head(4).round(4).to_string(index=False))
```
<!--output-->
```text
 age  D      E    raw   true
  30  0 1042.0 0.0000 0.0007
  31  1 1176.5 0.0008 0.0008
  32  2 1301.0 0.0015 0.0009
  33  2 1499.0 0.0013 0.0009
```

**Step 2: Gompertz–Makeham.** Fit the law by Poisson maximum likelihood on these ages and evaluate it.

```python
p_pf = gm_fit(g["age"], g["D"], g["E"])
g["gm"] = gm_mu(g["age"] + 0.5, p_pf)
print("doubling every", round(np.log(2) / np.exp(p_pf[2]), 2), "years")
```
<!--output-->
```text
doubling every 6.41 years
```

**Step 3: Whittaker–Henderson.** We look for the vector $\hat g=\ln \hat m$ that minimizes the **penalized Poisson likelihood** $\sum_x\big(E_xe^{g_x}-D_xg_x\big)+\tfrac{\lambda}{2}\sum_x(\Delta^3g_x)^2$: fidelity to the data, plus a penalty on the third differences (a parabola is not penalized). The criterion is convex: we solve it with Newton iterations, with gradient $E e^{g}-D+\lambda\Delta^{3\top}\Delta^3 g$ and Hessian $\mathrm{diag}(Ee^{g})+\lambda\Delta^{3\top}\Delta^3$.

```python
def whittaker(D, E, lam, order=3, it=40):
    n = len(D)
    Dm = np.diff(np.eye(n), order, axis=0)                  # matrix of third-order differences
    P = lam * Dm.T @ Dm
    g = np.full(n, np.log(D.sum() / E.sum()))              # start: constant rate
    for _ in range(it):
        mu = E * np.exp(g)
        g = g - np.linalg.solve(np.diag(mu) + P, mu - D + P @ g)
    return np.exp(g)
g["wh"] = whittaker(g["D"].to_numpy(float), g["E"].to_numpy(float), lam=100.0)
```

**Step 4: judge.** For each method, compute the mean relative error (absolute value) with respect to `true`. Then try $\lambda=1$, $10$, $100$, $10^4$.

```python
for col in ("raw", "gm", "wh"):
    print(col, round(float(np.mean(np.abs(g[col] / g["true"] - 1))), 3))
for lam in (1, 10, 100, 1e4):
    h = whittaker(g["D"].to_numpy(float), g["E"].to_numpy(float), lam)
    print("lambda", lam, round(float(np.mean(np.abs(h / g["true"] - 1))), 3))
```
<!--output-->
```text
raw 0.332
gm 0.069
wh 0.134
lambda 1 0.206
lambda 10 0.143
lambda 100 0.134
lambda 10000.0 0.095
```

**Conclusion.** The mean relative error with respect to the truth is 33% for the raw rates, 7% for Gompertz–Makeham and 13% for Whittaker–Henderson ($\lambda=100$). Both smoothing methods bring us much closer to the truth. Whittaker–Henderson depends on $\lambda$ (21% for $\lambda=1$, 10% for $\lambda=10^4$: too small, it sticks to the noise; very large, it tends to a parabola of the logarithm), whereas Gompertz–Makeham has nothing to tune but **imposes a shape**: here that shape is exactly the one used in the simulation, which works in its favor.

```python hide
err = {c: float(np.mean(np.abs(g[c] / g["true"] - 1))) for c in ("raw", "gm", "wh")}
for c, v in err.items():
    NUM("err_" + c, round(100 * v))
NUM("dbl_pf", round(np.log(2) / np.exp(p_pf[2]), 2))
errs_lam = {lam: float(np.mean(np.abs(whittaker(g["D"].to_numpy(float), g["E"].to_numpy(float), lam) / g["true"] - 1))) for lam in (1, 10, 100, 1e4)}
for lam, v in errs_lam.items():
    NUM(f"errlam_{int(lam)}", round(100 * v))
assert err["gm"] < err["raw"] and err["wh"] < err["raw"]
```
<!--output-->
```text
NUM err_raw 33
NUM err_gm 7
NUM err_wh 13
NUM dbl_pf 6.41
NUM errlam_1 21
NUM errlam_10 14
NUM errlam_100 13
NUM errlam_10000 10
```

### Application 5.3 — Actual-to-expected ratio by sex, contract and sum insured (section 5.1.5)

**Goal.** Break down the actual-to-expected ratio and **weight it by the sum insured**.

**Step 1: by sex and by contract.** Compute $D$, the expected deaths and the ratio with its Poisson interval for each sex, then for each type of contract.

```python
L["expected"] = L["expo"] * L["m_ref"]
def ae_table(by):
    rows = []
    for k, h in L.groupby(by):
        r, b, hi = ae_ci(int(h["deaths"].sum()), h["expected"].sum())
        rows.append((k, int(h["deaths"].sum()), round(h["expected"].sum(), 1), round(r, 3), round(b, 3), round(hi, 3)))
    return pd.DataFrame(rows, columns=[by, "deaths", "expected", "A/E", "low", "high"])
print(ae_table("sex").to_string(index=False)); print(ae_table("contract").to_string(index=False))
```
<!--output-->
```text
sex  deaths  expected   A/E   low  high
  F     326     424.2 0.768 0.687 0.857
  M     506     664.0 0.762 0.697 0.831
  contract  deaths  expected   A/E   low  high
   term_10     255     328.8 0.776 0.683 0.877
   term_20     303     379.1 0.799 0.712 0.895
whole_life     274     380.3 0.720 0.638 0.811
```

**Step 2: weight by the sum insured.** The cost of a death is the sum insured: the ratio that matters for the result is $\sum C_i\delta_i / \sum C_iE_i m^{\text{ref}}_i$. Compute it and compare it with the ratio by number.

```python
ae_n = L["deaths"].sum() / L["expected"].sum()
ae_c = (L["sum_insured"] * L["deaths"]).sum() / (L["sum_insured"] * L["expected"]).sum()
print(f"A/E by number {ae_n:.3f}   A/E weighted by sum insured {ae_c:.3f}")
```
<!--output-->
```text
A/E by number 0.765   A/E weighted by sum insured 0.768
```

**Step 3: precision.** The Poisson interval no longer applies as it stands to the weighted ratio. Suggest a method (hint: a *bootstrap* over contracts) and apply it with 500 resamples.

```python
rng = np.random.default_rng(1)
by_contract = L.groupby("contract_id").agg(dth=("deaths", "sum"), exp_d=("expected", "sum"), cap=("sum_insured", "first"))
n = len(by_contract); vals = []
for _ in range(500):
    h = by_contract.iloc[rng.integers(0, n, n)]
    vals.append((h["cap"] * h["dth"]).sum() / (h["cap"] * h["exp_d"]).sum())
print("weighted A/E: 95% bootstrap CI =", np.percentile(vals, [2.5, 97.5]).round(3))
```
<!--output-->
```text
weighted A/E: 95% bootstrap CI = [0.704 0.831]
```

**Conclusion.** By sex or by contract, **no subgroup stands apart** from 0.75 (the programmed selection is the same everywhere); the ratio weighted by the sum insured is very close to the ratio by number, but its interval is **wider**, because one death with a large sum insured weighs a lot.

```python hide
for c in ("sex", "contract"):
    tt = ae_table(c)
    assert (tt["low"] < 0.75).all() and (tt["high"] > 0.75).all(), tt
NUM("ae_n", round(ae_n, 3)); NUM("ae_c", round(ae_c, 3))
lo, hi = np.percentile(vals, [2.5, 97.5]); NUM("ae_c_lo", round(lo, 3)); NUM("ae_c_hi", round(hi, 3))
ae_all, b_all, h_all = ae_ci(int(L["deaths"].sum()), L["expected"].sum())
NUM("width_n", round(h_all - b_all, 3)); NUM("width_c", round(hi - lo, 3))
```
<!--output-->
```text
NUM ae_n 0.765
NUM ae_c 0.768
NUM ae_c_lo 0.704
NUM ae_c_hi 0.831
NUM width_n 0.105
NUM width_c 0.127
```

### Application 5.4 — Premium grid and the cost of unisex pricing (section 5.2)

**Goal.** Build a grid of pure premiums and measure the effect of a single premium for both sexes.

**Step 1: the grid.** For term insurance of 10, 20 and 30 years taken out at ages 30, 40 and 50, compute the annual pure premium for a sum insured of \$1,000, for each sex (2019 table, 2%).

```python
def premium_per_1000(q, x, n):
    At, at = term_values(q, I, x, n)
    return 1000 * At / at
rows = [(x, n, round(premium_per_1000(Q["F"], x, n), 2), round(premium_per_1000(Q["M"], x, n), 2)) for x in (30, 40, 50) for n in (10, 20, 30)]
print(pd.DataFrame(rows, columns=["age", "term", "women", "men"]).to_string(index=False))
```
<!--output-->
```text
 age  term  women   men
  30    10   0.98  1.43
  30    20   1.74  2.26
  30    30   3.11  4.06
  40    10   2.68  3.30
  40    20   4.59  5.90
  40    30   8.23 10.55
  50    10   7.03  9.26
  50    20  12.31 16.04
  50    30  20.66 25.58
```

**Step 2: the unisex premium.** If the insurer offers **the same premium** to both sexes, the equivalence holds over the whole insured population: the unisex premium is $P_u=\dfrac{w_M A^M+w_F A^F}{w_M\,\ddot a^M+w_F\,\ddot a^F}$, where $w_M,w_F$ are the shares of each sex (we take 55% men, as in the portfolio). Compute it for a 20-year term insurance at age 40, and the implicit transfer between the sexes.

```python
x, n, wM = 40, 20, 0.55
AF_, aF_ = term_values(Q["F"], I, x, n); AM_, aM_ = term_values(Q["M"], I, x, n)
Pu = 1000 * (wM * AM_ + (1 - wM) * AF_) / (wM * aM_ + (1 - wM) * aF_)
Pf, Pm = premium_per_1000(Q["F"], x, n), premium_per_1000(Q["M"], x, n)
print(f"F {Pf:.2f}  M {Pm:.2f}  unisex {Pu:.2f}   → women pay {100 * (Pu / Pf - 1):.0f}% more, men {100 * (1 - Pu / Pm):.0f}% less")
```
<!--output-->
```text
F 4.59  M 5.90  unisex 5.31   → women pay 16% more, men 10% less
```

**Conclusion.** A single premium **redistributes**: women subsidize men. If the composition of the portfolio changes (more men, who find the offer attractive, and fewer women, who find it expensive), the unisex premium becomes insufficient: this is **adverse selection**.

```python hide
NUM("Pf", round(Pf, 2)); NUM("Pm", round(Pm, 2)); NUM("Pu", round(Pu, 2)); NUM("sub_f", round(100 * (Pu / Pf - 1))); NUM("sub_m", round(100 * (1 - Pu / Pm)))
assert Pf < Pu < Pm
```
<!--output-->
```text
NUM Pf 4.59
NUM Pm 5.9
NUM Pu 5.31
NUM sub_f 16
NUM sub_m 10
```

### Application 5.5 — Reserves: prospective, retrospective, change of basis (section 5.2.4)

**Goal.** Compute the reserve of a whole life insurance and measure what happens when the table changes during the contract.

**Step 1: whole life at age 40.** Sum insured \$100,000, annual pure premium payable for life. Compute the premium, then the reserve at durations 10, 20 and 30 years.

```python
A_, a_ = actuarial_values(Q["F"], I)
x = 40; C = 100000.0
P = C * A_[x] / a_[x]
for t in (10, 20, 30):
    print(f"t = {t:2d}   reserve = ${C * A_[x + t] - P * a_[x + t]:,.0f}   ({100 * (C * A_[x + t] - P * a_[x + t]) / C:.1f}% of the sum insured)")
print("annual premium:", round(P, 1))
```
<!--output-->
```text
t = 10   reserve = $19,253   (19.3% of the sum insured)
t = 20   reserve = $39,997   (40.0% of the sum insured)
t = 30   reserve = $60,144   (60.1% of the sum insured)
annual premium: 1961.7
```

**Step 2: change of basis.** The premium was set with the **1980** table (2%). Ten years later, the reserve is valued with the **2019** table: this gives the **gain or loss from the change of basis**. Compute it for a 20-year term insurance at age 40, sum insured \$100,000, after 10 years.

```python
q80 = extend(q_from_m(M["F"][1980].to_numpy()), P_GM["F"])
At, at = term_values(q80, I, 40, 20); P80 = 100000 * At / at
V80 = prospective_reserve(q80, I, 40, 20, 100000, P80, 10)           # reserve on the old basis
V19 = prospective_reserve(Q["F"], I, 40, 20, 100000, P80, 10)         # same contract, new basis
print(f"premium {P80:,.1f}   reserve on old basis {V80:,.0f}   new basis {V19:,.0f}   difference {V19 - V80:,.0f} (dollars)")
```
<!--output-->
```text
premium 815.6   reserve on old basis 3,730   new basis -1,004   difference -4,734 (dollars)
```

**Conclusion.** The reserve of a whole life insurance climbs to 19.3%, 40.0% and then 60.1% of the sum insured at durations 10, 20 and 30 years. For the term insurance, mortality has fallen since 1980: the reserve of the same policy is \$3,730 on the old basis and -\$1,004 on the new one (a **negative** amount: the future premiums are worth more than the future claims, since the 1980 premium overpays the risk of 2019). In practice, no negative reserve is recorded (it is floored at zero) and a gain is released; for an annuity it would be the opposite: a **loss** to fund.

```python hide
for t in (10, 20, 30):
    NUM(f"V_{t}", round(C * A_[x + t] - P * a_[x + t])); NUM(f"Vp_{t}", round(100 * (C * A_[x + t] - P * a_[x + t]) / C, 1))
NUM("P_whole", round(P, 1)); NUM("P80", round(P80, 1)); NUM("V80", round(V80)); NUM("V19", round(V19)); NUM("basis_gap", round(V19 - V80))
assert V19 < V80
```
<!--output-->
```text
NUM V_10 19253
NUM Vp_10 19.3
NUM V_20 39997
NUM Vp_20 40.0
NUM V_30 60144
NUM Vp_30 60.1
NUM P_whole 1961.7
NUM P80 815.6
NUM V80 3730
NUM V19 -1004
NUM basis_gap -4734
```

### Application 5.6 — Lee–Carter for men: fit, truth and projection (section 5.3)

**Goal.** Redo the book's analysis for men, from start to finish.

**Step 1: fit.** Fit the model (SVD, then readjustment) and measure the gap from the truth.

```python
M_, E_, D_m = M["M"], E["M"], D["M"]
ax_, bx_, kt_, sv = lc_fit(M_)
kt_r = lc_refit(ax_, bx_, kt_, D_m.to_numpy(), E_.to_numpy())
ktv = KT["kt_M"].to_numpy()
print(f"first component: {100 * sv[0] ** 2 / (sv ** 2).sum():.1f}%   rmse k: SVD {np.sqrt(np.mean((kt_ - ktv) ** 2)):.2f}  readjusted {np.sqrt(np.mean((kt_r - ktv) ** 2)):.2f}")
print("correlation of estimated and true b:", round(np.corrcoef(bx_, BX)[0, 1], 3), "   max |a_x − true a_x|:", round(np.abs(ax_ - AX["M"]).max(), 3))
```
<!--output-->
```text
first component: 72.3%   rmse k: SVD 1.16  readjusted 0.50
correlation of estimated and true b: 0.961    max |a_x − true a_x|: 0.054
```

**Step 2: drift and standard deviation.** Estimate the drift and σ, with the raw 2018 value, then with 2018 replaced by interpolation.

```python
i18 = list(YEARS).index(2018)
k_i = kt_r.copy(); k_i[i18] = (k_i[i18 - 1] + k_i[i18 + 1]) / 2
print("raw:", np.round(drift_sigma(kt_r), 3), "  2018 interpolated:", np.round(drift_sigma(k_i), 3))
```
<!--output-->
```text
raw: [-1.335  1.876]   2018 interpolated: [-1.335  1.497]
```

**Step 3: project.** Simulate 1,000 paths over 30 years and give life expectancy at age 65 in 2049 (median and 90% interval). Life expectancy is computed from $k$ with $a_x+b_xk$ and the Gompertz–Makeham closure fitted on men.

```python
delta, sigma = drift_sigma(k_i)
sim = lc_project(ax_, bx_, kt_r, 30, 1000, delta, sigma, np.random.default_rng(5))
e65 = lambda k: life_table(extend(q_from_m(np.exp(ax_ + bx_ * k)), P_GM["M"])).e[65]
k49 = np.percentile(sim[:, -1], [5, 50, 95])
print("e65 2019:", round(e65(kt_r[-1]), 2), "   e65 2049 (5%, median, 95%):", [round(float(e65(k)), 2) for k in k49[::-1]])
```
<!--output-->
```text
e65 2019: 12.68    e65 2049 (5%, median, 95%): [13.86, 14.48, 15.02]
```

**Conclusion.** For men as for women, the drift is well estimated (true drift: −1.2 × 1.1 = −1.32 for men, since $k^M=1.1\,k^F$ in the dataset) and σ is inflated by the 2018 shock and by the estimation error.

```python hide
dm, sm = drift_sigma(kt_r); di, si = drift_sigma(k_i)
NUM("share_M", round(100 * sv[0] ** 2 / (sv ** 2).sum(), 1)); NUM("rmse_M", round(np.sqrt(np.mean((kt_r - ktv) ** 2)), 2))
NUM("delta_M", round(dm, 2)); NUM("sig_M", round(sm, 2)); NUM("sig_Mi", round(si, 2)); NUM("e65_M19", round(e65(kt_r[-1]), 2)); NUM("e65_M49", round(e65(k49[1]), 2))
assert abs(dm - (-1.32)) < 0.3
```
<!--output-->
```text
NUM share_M 72.3
NUM rmse_M 0.5
NUM delta_M -1.33
NUM sig_M 1.88
NUM sig_Mi 1.5
NUM e65_M19 12.68
NUM e65_M49 14.48
```

### Application 5.7 — Annuities: trend risk against individual risk (section 5.3.4)

**Goal.** Put a number on the longevity risk of a portfolio of annuitants aged 65 (men), with and without parameter uncertainty.

**Step 1: the cost of an annuity for each path.** For each path of $k$, we compute the cost of an annuity of \$1 per year paid in advance at age 65 (2% rate), following the cohort: the mortality of year $2019+j$ applies to age $65+j$.

```python
def annuity_cost(paths):
    n = paths.shape[0]; pv = np.zeros(n); surv = np.ones(n)
    kk = np.column_stack([np.full(n, kt_r[-1]), paths[:, :54]])
    for j in range(55):
        age = 65 + j; pv += V_ ** j * surv
        m = np.exp(ax_[age] + bx_[age] * kk[:, j]) if age < 100 else gm_mu(age + 0.5, P_GM["M"])
        surv = surv * np.exp(-m)
    return pv
rng = np.random.default_rng(3)
sim55 = lc_project(ax_, bx_, kt_r, 55, 2000, delta, sigma, rng)
pv_without = annuity_cost(sim55)
print("without parameter uncertainty: mean", round(pv_without.mean(), 2), " 99.5% quantile", round(np.quantile(pv_without, 0.995), 2))
```
<!--output-->
```text
without parameter uncertainty: mean 11.7  99.5% quantile 11.99
```

**Step 2: with parameter uncertainty.** Draw the drift of each path from $\mathcal N(\hat\delta,\ \sigma/\sqrt{T-1})$ (mean and standard deviation).

```python
sd_d = sigma / np.sqrt(len(kt_r) - 1)
paths = kt_r[-1] + np.cumsum(rng.normal(delta, sd_d, 2000)[:, None] + rng.normal(0, sigma, (2000, 55)), axis=1)
pv_with = annuity_cost(paths)
print("with parameter uncertainty: mean", round(pv_with.mean(), 2), " 99.5% quantile", round(np.quantile(pv_with, 0.995), 2), " relative standard deviation", round(100 * pv_with.std() / pv_with.mean(), 2), "%")
```
<!--output-->
```text
with parameter uncertainty: mean 11.71  99.5% quantile 12.03  relative standard deviation 1.13 %
```

**Step 3: the diversification threshold.** A single annuitant has a coefficient of variation of cost (from the distribution of lifetimes) of about 45%. From how many annuitants does trend risk dominate? Use $N^*=(cv_{\text{indiv}}/cv_{\text{trend}})^2$.

```python
cv_t = pv_with.std() / pv_with.mean()
print("N* ≈", round((0.45 / cv_t) ** 2, -2))
```
<!--output-->
```text
N* ≈ 1600.0
```

**Conclusion.** Parameter uncertainty widens the distribution a little, but **does not change the order of magnitude** of trend risk (about 1.13%), far below a flat shock of 20% on death rates (which raises the cost of the annuity by 9.9%). Beyond about 1,600 annuitants, the remaining risk is that of the trend: **it cannot be pooled away**.

```python hide
NUM("pv_mean", round(pv_without.mean(), 2)); NUM("pv_q", round(np.quantile(pv_without, 0.995), 2)); NUM("pv_mean_w", round(pv_with.mean(), 2)); NUM("pv_q_w", round(np.quantile(pv_with, 0.995), 2))
NUM("cv_w", round(100 * cv_t, 2)); NUM("Nstar", round((0.45 / cv_t) ** 2, -2))
q19 = Q["M"]
a_per = actuarial_values(q19, I)[1][65]; a_sh = actuarial_values(np.minimum(0.8 * q19, 1), I)[1][65]
NUM("a_per_M", round(a_per, 2)); NUM("shock_M", round(100 * (a_sh / a_per - 1), 1)); NUM("cohort_M", round(100 * (pv_with.mean() / a_per - 1), 1))
assert pv_with.std() >= pv_without.std() * 0.95
```
<!--output-->
```text
NUM pv_mean 11.7
NUM pv_q 11.99
NUM pv_mean_w 11.71
NUM pv_q_w 12.03
NUM cv_w 1.13
NUM Nstar 1600.0
NUM a_per_M 11.35
NUM shock_M 9.9
NUM cohort_M 3.1
```

### Application 5.8 — Out-of-time validation: several cutoff dates (section 5.3.4)

**Goal.** Repeat the book's test for several cutoff dates, and judge whether the Lee–Carter projection consistently beats the frozen table.

**Step 1: the loop.** For each cutoff date $c\in\{2004, 2009, 2014\}$, fit the model on the years up to $c$, project the median to 2019 and compare the predicted life expectancy at age 65 with that of the **observed** 2019 table; compare with the table of year $c$ kept frozen.

```python
e65_obs = T["F"].e[65]
e65_of = lambda a_, b_, k: life_table(extend(q_from_m(np.exp(a_ + b_ * k)), P_GM["F"])).e[65]
rows = []
for c in (2004, 2009, 2014):
    cols = [t for t in YEARS if t <= c]
    Mc = M["F"].loc[:, cols]
    a_, b_, k_, _ = lc_fit(Mc)
    k_ = lc_refit(a_, b_, k_, D["F"].loc[:, cols].to_numpy(), E["F"].loc[:, cols].to_numpy())
    dl, sg = drift_sigma(k_)
    h = 2019 - c
    pred = e65_of(a_, b_, k_[-1] + h * dl); frozen = e65_of(a_, b_, k_[-1])
    rows.append((c, h, round(pred, 2), round(frozen, 2), round(abs(pred - e65_obs), 2), round(abs(frozen - e65_obs), 2)))
print(pd.DataFrame(rows, columns=["cutoff", "horizon", "projected e65", "frozen e65", "projection error", "frozen error"]).to_string(index=False))
```
<!--output-->
```text
 cutoff  horizon  projected e65  frozen e65  projection error  frozen error
   2004       15          14.51       13.63              0.06          0.82
   2009       10          14.33       13.79              0.12          0.66
   2014        5          14.36       14.09              0.09          0.36
```

**Step 2: conclude.** Compute the average ratio of the errors. A single cutoff date is not enough to conclude: why?

**Conclusion.** For all three dates, the projection has a smaller error than the frozen table (7.7 times smaller on average), and the advantage **grows with the horizon**: the error of the frozen table increases with the horizon, while that of the projection stays small. But the three fits share the same 2019 data as their judge (and the projection error is itself uncertain, of the order of the precision of the observed life expectancy): the **robustness** of a conclusion is judged over several dates.

```python hide
errs = np.array([[r[4], r[5]] for r in rows])
NUM("err_ratio", round(float((errs[:, 1] / errs[:, 0]).mean()), 1))
for r in rows:
    NUM(f"err_proj_{r[0]}", r[4]); NUM(f"err_frozen_{r[0]}", r[5])
assert (errs[:, 0] < errs[:, 1]).all()
```
<!--output-->
```text
NUM err_ratio 7.7
NUM err_proj_2004 0.06
NUM err_frozen_2004 0.82
NUM err_proj_2009 0.12
NUM err_frozen_2009 0.66
NUM err_proj_2014 0.09
NUM err_frozen_2014 0.36
```

## Exercises

### Exercise 5.1 ⭐ — From rate to probability (section 5.1.1)

In a cell for age 70, we observe 1,850 deaths for 63,000 person-years. (1) Compute the central rate $m_{70}$ and the death probability $q_{70}$ under both conventions (constant force, uniform deaths). (2) Give the relative error of $\hat m$ and an approximate 95% interval for $m$. (3) From what value of $m$ do the two conventions differ by more than 1% (in relative terms)? What age does this correspond to in the 2019 table for women?

### Exercise 5.2 ⭐ — A table by hand (section 5.1.2)

Let $q_{60}=0.010$, $q_{61}=0.012$, $q_{62}=0.014$, $q_{63}=0.017$. Starting from $\ell_{60}=100{,}000$, compute $\ell_{61},\dots,\ell_{64}$, the deaths $d_x$, the 4-year survival probability ${}_4p_{60}$ and the probability of dying **between ages 62 and 64** (that is, ${}_{2|2}q_{60}$).

### Exercise 5.3 ⭐⭐ — Gompertz and doubling (section 5.1.4)

Take the law $\mu(x)=B\,e^{c\,x}$ (we neglect $A$), with $c=0.10$ and $\mu(60)=0.012$. (1) Compute $\mu(70)$ and $\mu(80)$. (2) Show that mortality doubles every $\ln 2/c$ years and give this number. (3) Compute the probability of surviving from 60 to 70, $\exp\!\big(-\int_{60}^{70}\mu\big)$, in closed form, then numerically.

### Exercise 5.4 ⭐⭐ — How many deaths for a precise A/E? (section 5.1.5)

A portfolio shows 120 deaths for 160 expected. (1) Give the actual-to-expected ratio and an approximate 95% interval from the normal distribution. (2) Compute the exact Poisson interval with `ae_ci`. (3) For the same ratio, how many deaths would be needed for the half-width of the interval to be 5% of the ratio? (4) What do you conclude about the possibility of producing ratios by age band and by sum insured for this portfolio?

### Exercise 5.5 ⭐ — Premium of a 3-year term insurance (section 5.2.1)

Redo the book's calculation by hand with $q_{60}=0.012$, $q_{61}=0.013$, $q_{62}=0.015$, $i=3\%$ and a sum insured of \$50,000. Give the pure single premium, then the annual level premium paid in advance.

### Exercise 5.6 ⭐⭐ — Death benefit and annuity with constant mortality (section 5.2.2)

Suppose that $q_x=q$ is constant at all ages. (1) Show that $\ddot a=\dfrac{1}{1-v(1-q)}$ and $A=\dfrac{vq}{1-v(1-q)}$. (2) Check that $A=1-d\,\ddot a$. (3) Numerical application: $q=0.02$ and $i=2\%$.

### Exercise 5.7 ⭐⭐ — Sensitivity of the annuity to the technical rate (section 5.2.5)

(1) Compute the cost of a life annuity of \$1,000 per year at age 65 (women, 2019 table) for technical rates of 0%, 1%, 2%, 3% and 4%. (2) For which interest rate does the annuity cost exactly the average remaining lifetime (counted in payments, undiscounted), and what is this duration? (3) By how much does the cost fall when the rate goes from 1% to 2%? Compare with changing the table from 2019 to 1980.

### Exercise 5.8 ⭐⭐ — Reserve after one year, two methods (section 5.2.4)

Take a 3-year term insurance at age 60, $q=(0.013,\,0.014,\,0.015)$, $i=2\%$, sum insured \$100,000 and the book's level premium (\$1,370.4). Compute ${}_1V$ with the prospective method, then with the retrospective method, and check the recursion $(\,{}_0V+P)(1+i)=q_{60}C+p_{60}\,{}_1V$.

### Exercise 5.9 ⭐⭐⭐ — Identifiability and constraints of Lee–Carter (section 5.3.1)

(1) Show that the two transformations $(a_x,b_x,k_t)\mapsto(a_x+c\,b_x,\,b_x,\,k_t-c)$ and $(a_x,b_x,k_t)\mapsto(a_x,\,\lambda b_x,\,k_t/\lambda)$ leave all the rates unchanged. (2) Are the constraints $\sum_tk_t=0$ and $\sum_xb_x=1$ enough to fix a unique solution? (3) Numerically: take the $k_t$ estimated for women in the dataset, apply the transformation with $c=5$, then $\lambda=2$, and check that the fitted rates do not change; what do $\sum b_x$ and $\sum k_t$ become?

### Exercise 5.10 ⭐⭐ — A rank-1 SVD on a small matrix (section 5.3.2)

Here is the matrix of the $\ln m$ centered by row, for 3 ages and 4 years:

$$
Z=\begin{pmatrix}0.30&0.10&-0.10&-0.30\\0.15&0.05&-0.05&-0.15\\0.33&0.08&-0.12&-0.29\end{pmatrix}.
$$

(1) Compute the SVD with `numpy` and give the share of variation of the first component. (2) Deduce $b_x$ (sum 1) and $k_t$, and check that $b_xk_t$ reproduces $Z$ to within a few hundredths. (3) Why does this matrix factor almost perfectly, unlike the data of the chapter?

### Exercise 5.11 ⭐⭐ — Uncertainty on the drift (section 5.3.3)

We estimate $\hat\delta=(k_T-k_1)/(T-1)$ with $T=40$ years and a standard deviation of the increments $\sigma=1.57$. (1) What is the standard deviation of $\hat\delta$ if the $k_t$ were observed without error? (2) Give a 95% interval for $\delta$ around $-1.29$. (3) How many years would be needed to reduce the standard deviation of $\hat\delta$ to 0.10? What do you think of that?

### Exercise 5.12 ⭐⭐⭐ — Diversification and trend (section 5.3.4)

A single annuitant has a coefficient of variation $cv_1=0.45$ of discounted cost; trend risk has a coefficient of variation $cv_t=0.010$ for any portfolio. (1) Write the coefficient of variation of the **average** cost of a portfolio of $N$ annuitants, assuming that the two risks are independent and adding the variances. (2) Compute it for $N=100$, $1{,}000$, $10{,}000$, $100{,}000$. (3) From what $N$ does trend risk provide more than half of the total variance? (4) What management decision does this suggest?

## Solutions

### Solution 5.1

```python
from scipy.optimize import brentq
D1, E1 = 1850, 63000
m1 = D1 / E1
print("m70 =", round(m1, 5), "  q (constant force) =", round(1 - np.exp(-m1), 5), "  q (uniform) =", round(m1 / (1 + m1 / 2), 5))
print("relative error =", round(100 / np.sqrt(D1), 2), "%   95% CI for m:", np.round([m1 * (1 - 1.96 / np.sqrt(D1)), m1 * (1 + 1.96 / np.sqrt(D1))], 5))
gap = lambda m: (m / (1 + m / 2)) / (1 - np.exp(-m)) - 1
m_crit = brentq(lambda m: gap(m) - 0.01, 0.01, 2.0)
age_crit = int(np.argmax(M["F"][2019].to_numpy() > m_crit))
print("relative gap at m = 0.1:", round(100 * gap(0.1), 2), "%  at m = 0.2:", round(100 * gap(0.2), 2), "%  1% threshold: m =", round(m_crit, 3), " reached at age", age_crit)
```
<!--output-->
```text
m70 = 0.02937   q (constant force) = 0.02894   q (uniform) = 0.02894
relative error = 2.32 %   95% CI for m: [0.02803 0.0307 ]
relative gap at m = 0.1: 0.08 %  at m = 0.2: 0.3 %  1% threshold: m = 0.378  reached at age 93
```

(1) $m_{70}=0.02937$; $q^{\text{const}}=0.02894$ and $q^{\text{unif}}=0.02894$, almost identical. (2) The relative error is $1/\sqrt{1850}\approx2.32\%$, which gives a 95% interval of [0.02803, 0.0307]. (3) The relative gap between the two conventions is 0.08% at $m=0.1$ and 0.3% at $m=0.2$; it reaches 1% for $m\approx0.38$, a value that the 2019 table for women crosses at age 93. The two conventions therefore differ only at very old ages.

```python hide
NUM("m70", round(m1, 5)); NUM("q70c", round(1 - np.exp(-m1), 5)); NUM("q70u", round(m1 / (1 + m1 / 2), 5))
NUM("err_rel70", round(100 / np.sqrt(D1), 2)); NUM("m70_lo", round(m1 * (1 - 1.96 / np.sqrt(D1)), 5)); NUM("m70_hi", round(m1 * (1 + 1.96 / np.sqrt(D1)), 5))
NUM("gap01", round(100 * gap(0.1), 2)); NUM("gap02", round(100 * gap(0.2), 2)); NUM("m_crit", round(m_crit, 2)); NUM("age_crit", age_crit)
```
<!--output-->
```text
NUM m70 0.02937
NUM q70c 0.02894
NUM q70u 0.02894
NUM err_rel70 2.32
NUM m70_lo 0.02803
NUM m70_hi 0.0307
NUM gap01 0.08
NUM gap02 0.3
NUM m_crit 0.38
NUM age_crit 93
```

### Solution 5.2

$\ell_{61}=100{,}000\times0.990=99{,}000$; $\ell_{62}=99{,}000\times0.988=97{,}812$; $\ell_{63}=97{,}812\times0.986=96{,}442.6$; $\ell_{64}=96{,}442.6\times0.983=94{,}803.1$. Deaths: $d_{60}=1{,}000$, $d_{61}=1{,}188$, $d_{62}=1{,}369.4$, $d_{63}=1{,}639.5$. Survival: ${}_4p_{60}=0.99\times0.988\times0.986\times0.983=0.94803$. Finally,

$$
{}_{2|2}q_{60}=({}_2p_{60})\,(1-{}_2p_{62})=\dfrac{\ell_{62}-\ell_{64}}{\ell_{60}}=0.97812-0.94803=0.03009 :
$$

a person aged 60 has about a 3% chance of dying between ages 62 and 64.

```python
q = np.array([0.010, 0.012, 0.014, 0.017]); l = 100000 * np.concatenate([[1], np.cumprod(1 - q)])
print(np.round(l, 1), np.round(l[:-1] * q, 1), round(l[4] / l[0], 5), round((l[2] - l[4]) / l[0], 5))
assert abs(l[3] - 96442.6) < 0.1 and abs(l[4] - 94803.1) < 0.1 and abs((l[2] - l[4]) / l[0] - 0.03009) < 1e-5
```
<!--output-->
```text
[100000.   99000.   97812.   96442.6  94803.1] [1000.  1188.  1369.4 1639.5] 0.94803 0.03009
```

### Solution 5.3

(1) $\mu(70)=0.012\,e^{1}=0.03262$ and $\mu(80)=0.012\,e^{2}=0.08867$. (2) $\mu(x+h)/\mu(x)=e^{c h}=2\iff h=\ln2/c=6.93$ years. (3) $\int_{60}^{70}\mu=\frac{\mu(60)}{c}(e^{c\cdot10}-1)=0.12\,(e-1)\approx0.2062$, so the survival probability is $e^{-0.2062}=0.8137$.

```python
c, mu60 = 0.10, 0.012
from scipy.integrate import quad
I_ = quad(lambda x: mu60 * np.exp(c * (x - 60)), 60, 70)[0]
print(round(mu60 * np.exp(c * 10), 5), round(mu60 * np.exp(c * 20), 5), round(np.log(2) / c, 2), round(I_, 5), round(np.exp(-I_), 4))
```
<!--output-->
```text
0.03262 0.08867 6.93 0.20619 0.8137
```

```python hide
NUM("dbl_ex", round(np.log(2) / c, 2)); NUM("int_mu", round(I_, 4)); NUM("surv_ex", round(np.exp(-I_), 4))
assert abs(I_ - 0.12 * (np.e - 1)) < 1e-9
```
<!--output-->
```text
NUM dbl_ex 6.93
NUM int_mu 0.2062
NUM surv_ex 0.8137
```

### Solution 5.4

```python
ae0, b0, h0 = ae_ci(120, 160)
print("A/E =", round(ae0, 3), " normal:", round(ae0 * (1 - 1.96 / np.sqrt(120)), 3), round(ae0 * (1 + 1.96 / np.sqrt(120)), 3), " exact:", round(b0, 3), round(h0, 3))
print("deaths needed for ±5%:", int(np.ceil((1.96 / 0.05) ** 2)))
```
<!--output-->
```text
A/E = 0.75  normal: 0.616 0.884  exact: 0.622 0.897
deaths needed for ±5%: 1537
```

(1) The ratio is $120/160=0.75$; the normal interval is [0.616, 0.884]. (2) The exact interval is [0.622, 0.897], slightly **asymmetric** and wider on the upper side (the Poisson distribution is asymmetric for a small number of deaths). (3) $1.96/\sqrt{D}\le0.05\iff D\ge1{,}537$. (4) With 120 deaths, **no subgroup analysis is possible**: if we split into three age bands, each would have about 40 deaths, that is, a precision of ±31%. We must group, or give up on the detailed analysis.

```python hide
NUM("ae4", round(ae0, 3)); NUM("ae4_nlo", round(ae0 * (1 - 1.96 / np.sqrt(120)), 3)); NUM("ae4_nhi", round(ae0 * (1 + 1.96 / np.sqrt(120)), 3)); NUM("ae4_lo", round(b0, 3)); NUM("ae4_hi", round(h0, 3))
assert int(np.ceil((1.96 / 0.05) ** 2)) == 1537
```
<!--output-->
```text
NUM ae4 0.75
NUM ae4_nlo 0.616
NUM ae4_nhi 0.884
NUM ae4_lo 0.622
NUM ae4_hi 0.897
```

### Solution 5.5

With $i=3\%$, $v=0.970874$, $v^2=0.942596$ and $v^3=0.915142$; $p_{60}=0.988$ and $p_{61}=0.987$. Deaths: $q_{60}=0.012$; $p_{60}q_{61}=0.988\times0.013=0.012844$; $p_{60}p_{61}q_{62}=0.988\times0.987\times0.015=0.014627$. Hence

$$
\begin{aligned}
A^1&=0.970874\times0.012+0.942596\times0.012844+0.915142\times0.014627\\
&=0.011650+0.012107+0.013386=0.037143 .
\end{aligned}
$$

The **single premium** is $50{,}000\times0.037143=1{,}857.2$ dollars. For the temporary annuity,

$$
\begin{aligned}
\ddot a&=1+0.970874\times0.988+0.942596\times0.988\times0.987\\
&=1+0.959223+0.919178=2.878401 ,
\end{aligned}
$$

and the **annual premium** is $1{,}857.2/2.8784=645.2$ dollars.

```python
qq = np.array([0.012, 0.013, 0.015]); v3 = 1 / 1.03
pp = np.cumprod(np.r_[1, 1 - qq[:-1]])
A1 = sum(v3 ** (k + 1) * pp[k] * qq[k] for k in range(3)); a1 = sum(v3 ** k * pp[k] for k in range(3))
print(round(A1, 6), round(50000 * A1, 1), round(a1, 6), round(50000 * A1 / a1, 1))
assert abs(50000 * A1 - 1857.2) < 0.1 and abs(a1 - 2.878401) < 1e-5 and abs(50000 * A1 / a1 - 645.2) < 0.1
```
<!--output-->
```text
0.037143 1857.2 2.878401 645.2
```

### Solution 5.6

(1) With $q$ constant, ${}_kp=(1-q)^k$ and $\ddot a=\sum_{k\ge0}\big(v(1-q)\big)^k=\dfrac{1}{1-v(1-q)}$; $A=\sum_{k\ge0}v^{k+1}(1-q)^kq=vq\,\ddot a$. (2) $1-d\,\ddot a=\dfrac{1-v(1-q)-(1-v)}{1-v(1-q)}=\dfrac{vq}{1-v(1-q)}=A$ (since $d=1-v$). (3) With $q=0.02$ and $v=1/1.02$: $1-v(1-q)=1-0.960784=0.039216$, so $\ddot a=25.5$ and $A=0.5$.

```python
q0, v0 = 0.02, 1 / 1.02
a0 = 1 / (1 - v0 * (1 - q0)); A0 = v0 * q0 * a0
print(round(a0, 4), round(A0, 4), round(1 - (1 - v0) * a0, 4))
```
<!--output-->
```text
25.5 0.5 0.5
```

```python hide
NUM("a_const", round(a0, 3)); NUM("A_const", round(A0, 4))
assert abs(A0 - (1 - (1 - v0) * a0)) < 1e-12
```
<!--output-->
```text
NUM a_const 25.5
NUM A_const 0.5
```

### Solution 5.7

```python
for ii in (0.0, 0.01, 0.02, 0.03, 0.04):
    print(ii, round(1000 * actuarial_values(Q["F"], ii)[1][65]))
a0_ = actuarial_values(Q["F"], 0.0)[1][65]
q80 = extend(q_from_m(M["F"][1980].to_numpy()), P_GM["F"])
print("average duration (ä at 0%):", round(a0_, 2), "  1980 vs 2019 at 2%:", round(actuarial_values(q80, 0.02)[1][65], 3), round(actuarial_values(Q["F"], 0.02)[1][65], 3))
```
<!--output-->
```text
0.0 14951
0.01 13720
0.02 12653
0.03 11723
0.04 10907
average duration (ä at 0%): 14.95   1980 vs 2019 at 2%: 10.948 12.653
```

(1) The costs are \$14,951, \$13,720, \$12,653, \$11,723 and \$10,907 for 0%, 1%, 2%, 3% and 4%. (2) At 0%, the annuity simply costs the **average number of payments** (the first being paid in advance): 14.95, that is, about $e_{65}+\tfrac12$; this is the average remaining lifetime, to within half a year. (3) From 1% to 2%, the cost falls by 7.8%; moving from the 2019 table to the 1980 table at 2% would lower the cost by 13.5%: **a table some forty years old weighs more than one point of technical rate**.

```python hide
cc = {ii: 1000 * actuarial_values(Q["F"], ii)[1][65] for ii in (0.0, 0.01, 0.02, 0.03, 0.04)}
for k, ii in enumerate((0.0, 0.01, 0.02, 0.03, 0.04)):
    NUM(f"r{k}", round(cc[ii]))
NUM("avg_dur", round(a0_, 2)); NUM("drop_12", round(100 * (1 - cc[0.02] / cc[0.01]), 1))
NUM("drop_tab", round(100 * (1 - actuarial_values(q80, 0.02)[1][65] / actuarial_values(Q["F"], 0.02)[1][65]), 1))
assert abs(a0_ - (1 + T["F"].e[65] - 0.5)) < 0.1, (a0_, T["F"].e[65])
```
<!--output-->
```text
NUM r0 14951
NUM r1 13720
NUM r2 12653
NUM r3 11723
NUM r4 10907
NUM avg_dur 14.95
NUM drop_12 7.8
NUM drop_tab 13.5
```

### Solution 5.8

Prospective: ${}_1V=C\,A^1_{61:\overline2|}-P\,\ddot a_{61:\overline2|}$ with $A^1_{61:\overline 2|}=vq_{61}+v^2p_{61}q_{62}=0.013725+0.014215=0.027941$ (rounded at the end) and $\ddot a_{61:\overline2|}=1+v\,p_{61}=1.966667$, so ${}_1V=2{,}794.1-1{,}370.4\times1.966667\approx99$ dollars. Retrospective: ${}_1V=\dfrac{P(1+i)-C\,q_{60}}{p_{60}}$ (a single year has elapsed). Thiele's recursion: $({}_0V+P)(1+i)=q_{60}C+p_{60}\,{}_1V$ with ${}_0V=0$: this is exactly the retrospective formula.

```python
qq3 = [0.013, 0.014, 0.015]; C3, P3 = 100000, 1370.4
Q3 = np.zeros(65); Q3[60:63] = qq3; Q3[63] = 1.0
V1_pro = prospective_reserve(Q3, I, 60, 3, C3, P3, 1)
V1_retro = (P3 * (1 + I) - C3 * qq3[0]) / (1 - qq3[0])
print(round(V1_pro, 2), round(V1_retro, 2), round((0 + P3) * (1 + I) - (qq3[0] * C3 + (1 - qq3[0]) * V1_pro), 3))
```
<!--output-->
```text
99.0 99.1 0.097
```

The two methods give ${}_1V=99.0$ dollars (prospective) and $99.1$ dollars (retrospective); the gap of about ten cents comes from rounding the premium to \$1,370.4 (the exact premium is about \$1,370.36).

```python hide
NUM("V1_pro", round(V1_pro, 1)); NUM("V1_retro", round(V1_retro, 1))
assert abs(V1_pro - V1_retro) < 0.5 and abs(V1_pro - 99.0) < 0.3, V1_pro
```
<!--output-->
```text
NUM V1_pro 99.0
NUM V1_retro 99.1
```

### Solution 5.9

(1) For the first transformation: $a_x+c\,b_x+b_x(k_t-c)=a_x+b_xk_t$; for the second: $a_x+(\lambda b_x)(k_t/\lambda)=a_x+b_xk_t$. (2) The first degree of freedom is removed by $\sum k_t=0$ (we can no longer move a constant), the second by $\sum b_x=1$ (we can no longer trade a scale): **the solution is unique**. Even the common sign ($b\to-b$, $k\to-k$, same rates), which the SVD leaves free, is fixed: with $-b_x$, the sum would be $-1$. (3) Check:

```python
ax_f, bx_f, kt_f, _ = lc_fit(M["F"])
base = np.exp(ax_f[:, None] + bx_f[:, None] * kt_f[None, :])
c_, lam = 5.0, 2.0
a2, b2, k2 = ax_f + c_ * bx_f, bx_f, kt_f - c_
a3, b3, k3 = a2, lam * b2, k2 / lam
print(np.abs(np.exp(a3[:, None] + b3[:, None] * k3[None, :]) / base - 1).max(), round(b3.sum(), 2), round(k3.sum(), 1))
```
<!--output-->
```text
1.887379141862766e-15 2.0 -100.0
```

The rates are identical (maximum relative gap of the order of $10^{-15}$), but $\sum b_x=2.0$ and $\sum k_t=-100.0$: we have left the normalization. This is why we **always compare estimates with values normalized in the same way**.

```python hide
NUM("sb3", round(b3.sum(), 2)); NUM("sk3", round(k3.sum(), 1))
assert np.abs(np.exp(a3[:, None] + b3[:, None] * k3[None, :]) / base - 1).max() < 1e-12
```
<!--output-->
```text
NUM sb3 2.0
NUM sk3 -100.0
```

### Solution 5.10

```python
Z = np.array([[0.30, 0.10, -0.10, -0.30], [0.15, 0.05, -0.05, -0.15], [0.33, 0.08, -0.12, -0.29]])
U, S, Vt = np.linalg.svd(Z, full_matrices=False)
b = U[:, 0] / U[:, 0].sum(); k = S[0] * Vt[0] * U[:, 0].sum()
print("share of the 1st component:", round(S[0] ** 2 / (S ** 2).sum(), 4), " b =", b.round(3), " k =", k.round(3))
print("maximum gap |Z − b k|:", np.abs(Z - np.outer(b, k)).max().round(3))
```
<!--output-->
```text
share of the 1st component: 0.9981  b = [0.395 0.197 0.408]  k = [ 0.783  0.227 -0.272 -0.737]
maximum gap |Z − b k|: 0.013
```

(1) The first component explains 99.81% of the variation. (2) We get $b=(0.395, 0.197, 0.408)$ and $k=(0.783, 0.227, -0.272, -0.737)$, and the product $b_xk_t$ reproduces $Z$ to within 0.013. (3) This matrix was **constructed** (almost exactly of rank 1, up to small deviations): there is no Poisson noise. The data of the chapter contain random deaths: there, the first component explains only 64%.

```python hide
NUM("share10", round(100 * S[0] ** 2 / (S ** 2).sum(), 2)); NUM("b10", "; ".join(f"{v:.3f}" for v in b)); NUM("k10", "; ".join(f"{v:.3f}" for v in k)); NUM("gap10", round(float(np.abs(Z - np.outer(b, k)).max()), 3))
assert S[0] ** 2 / (S ** 2).sum() > 0.99
```
<!--output-->
```text
NUM share10 99.81
NUM b10 0.395; 0.197; 0.408
NUM k10 0.783; 0.227; -0.272; -0.737
NUM gap10 0.013
```

### Solution 5.11

(1) The increments are independent with variance $\sigma^2$, so $\mathrm{Var}(\hat\delta)=\sigma^2(T-1)/(T-1)^2=\sigma^2/(T-1)$ and the standard deviation is $\sigma/\sqrt{T-1}=0.25$. (2) 95% interval: $-1.29\pm1.96\times0.25$, that is, [-1.78, -0.8]: the drift is known to within about ±38%. (3) We would need $T-1=\sigma^2/0.10^2\approx246$ years, almost two and a half centuries of annual data: **this uncertainty cannot be reduced by collecting data**, only acknowledged and carried into the projections.

```python
sg, T_ = 1.57, 40
sd = sg / np.sqrt(T_ - 1)
print(round(sd, 3), np.round([-1.29 - 1.96 * sd, -1.29 + 1.96 * sd], 2), round(100 * 1.96 * sd / 1.29), "%", round(sg ** 2 / 0.10 ** 2))
```
<!--output-->
```text
0.251 [-1.78 -0.8 ] 38 % 246
```

```python hide
NUM("sd11", round(sd, 2)); NUM("lo11", round(-1.29 - 1.96 * sd, 2)); NUM("hi11", round(-1.29 + 1.96 * sd, 2)); NUM("pct11", round(100 * 1.96 * sd / 1.29)); NUM("T11", round(sg ** 2 / 0.10 ** 2))
```
<!--output-->
```text
NUM sd11 0.25
NUM lo11 -1.78
NUM hi11 -0.8
NUM pct11 38
NUM T11 246
```

### Solution 5.12

(1) The variances add up: $cv^2(N)=cv_1^2/N+cv_t^2$. (2) The code gives the values below. (3) Trend risk provides more than half of the total variance when $cv_t^2>cv_1^2/N$, that is, $N>(cv_1/cv_t)^2=2{,}025$. (4) Beyond a few thousand annuitants, **growing no longer reduces the risk**: it must be transferred (longevity reinsurance, chapter 6) or covered by a margin or capital, rather than waiting for pooling to do the job.

```python
cv1, cvt = 0.45, 0.010
for N in (100, 1000, 10000, 100000):
    print(N, round(100 * np.sqrt(cv1 ** 2 / N + cvt ** 2), 2), "%   share of the trend:", round(100 * cvt ** 2 / (cv1 ** 2 / N + cvt ** 2)), "%")
print("N* =", round((cv1 / cvt) ** 2))
```
<!--output-->
```text
100 4.61 %   share of the trend: 5 %
1000 1.74 %   share of the trend: 33 %
10000 1.1 %   share of the trend: 83 %
100000 1.01 %   share of the trend: 98 %
N* = 2025
```

```python hide
for N in (100, 1000, 10000, 100000):
    NUM(f"cvN_{N}", round(100 * np.sqrt(cv1 ** 2 / N + cvt ** 2), 2))
assert round((cv1 / cvt) ** 2) == 2025
```
<!--output-->
```text
NUM cvN_100 4.61
NUM cvN_1000 1.74
NUM cvN_10000 1.1
NUM cvN_100000 1.01
```
