# Chapter 4: Regulatory Frameworks — exercises and applications

> 🧭 This workbook chapter goes with chapter 4 of the book. The **applications** redo step by step what the book summarized: the IRB capital of a loan portfolio, the simulation of the loss at the 99.9% quantile, the procyclicality of capital, the aggregation of an insurer's solvency capital, its risk margin and its resistance to shocks, the contractual service margin of IFRS 17, the comparison of Takaful models, and the detection of suspicious transactions. The **exercises** (⭐ to ⭐⭐⭐) rely on the sections of the book; each has its solution at the end of the file. All the parameters (coefficients, correlation matrix, fee rates, alert thresholds) are **illustrative values**; nothing here is legal, accounting, or financial advice, and the regulatory texts in force in your jurisdiction take precedence.

## Setup

A single cell reloads the data and refits the book's probability of default model (a logistic regression estimated on one half of the sample, applied to the other half), along with the functions of the chapter, kept in `build/tools_ch04.py`: IRB formula, aggregation of the solvency capital, simulation of a Takaful fund, features per account for anti-money laundering. All the data are **simulated** (fixed seeds).

```python
import os, sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np
import pandas as pd
from scipy.stats import norm
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from tools_ch04 import *

loans = load("consumer_loans.csv")
recov = load("recoveries.csv")
Xc = pd.get_dummies(loans.drop(columns=["loan_id", "default_12m"]), drop_first=True).astype(float)
Xc = Xc.fillna(Xc.median())
Xa, Xb, ya, yb = train_test_split(Xc, loans["default_12m"], test_size=0.5, random_state=0)
mu_c, sd_c = Xa.mean(), Xa.std()
pd_hat = LogisticRegression(max_iter=3000).fit((Xa - mu_c) / sd_c, ya).predict_proba((Xb - mu_c) / sd_c)[:, 1]
LGD = round(recov["realized_lgd"].mean(), 2)
pf = pd.DataFrame({"pd": np.clip(pd_hat, 0.0003, 0.60), "ead": loans.loc[Xb.index, "amount"].values * 0.7, "default": yb.values})
EAD = pf["ead"].sum()
print("loans:", len(pf), "| exposure ($ million):", round(EAD / 1e6, 1), "| LGD:", LGD, "| average PD:", round(pf["pd"].mean(), 4))
```
<!--output-->
```text
loans: 20000 | exposure ($ million): 135.5 | LGD: 0.46 | average PD: 0.0582
```

## Applications

### Application 4.1 — The IRB capital of a portfolio, from PD to risk weight

*Sections 4.1.4 and 4.1.5 of the book.* **Goal**: compute the expected loss, the capital, and the risk-weighted assets of a loan portfolio, then look at **where** the capital is concentrated.

**Step 1: the capital of each loan.** `k_retail` applies the "other retail exposures" formula: asset correlation as a function of the PD, no maturity adjustment, PD floor at 0.03% (the Basel II value; finalized Basel III raised it, to be checked in the text in force).

```python
pf["k"] = k_retail(pf["pd"], LGD)                 # capital per dollar of exposure
pf["rwa"] = 12.5 * pf["k"] * pf["ead"]            # risk-weighted assets
EL = (pf["pd"] * LGD * pf["ead"]).sum()
print("expected loss: $%.2fM (%.2f%%)" % (EL / 1e6, 100 * EL / EAD))
print("IRB capital  : $%.2fM (%.2f%%)" % ((pf["k"] * pf["ead"]).sum() / 1e6, 100 * (pf["k"] * pf["ead"]).sum() / EAD))
print("IRB RWA      : $%.1fM (average weight %.1f%%) against $%.1fM standardized at 75%%" % (
    pf["rwa"].sum() / 1e6, 100 * pf["rwa"].sum() / EAD, 0.75 * EAD / 1e6))
```
<!--output-->
```text
expected loss: $4.47M (3.30%)
IRB capital  : $7.44M (5.49%)
IRB RWA      : $93.0M (average weight 68.6%) against $101.6M standardized at 75%
```

**Step 2: where is the capital?** We split the portfolio into five PD classes of equal size (quintiles) and look, for each class, at the average PD, the IRB risk weight, and the share of the total capital.

```python
pf["class"] = pd.qcut(pf["pd"], 5, labels=["C1 (safe)", "C2", "C3", "C4", "C5 (risky)"])
g = pf.groupby("class", observed=True)
tab = pd.DataFrame({"average PD (%)": 100 * g["pd"].mean(), "exposure ($M)": g["ead"].sum() / 1e6,
                    "IRB weight (%)": 100 * g["rwa"].sum() / g["ead"].sum(),
                    "share of capital (%)": 100 * g["rwa"].sum() / pf["rwa"].sum(),
                    "observed defaults (%)": 100 * g["default"].mean()})
print(tab.round(1).to_string())
```
<!--output-->
```text
            average PD (%)  exposure ($M)  IRB weight (%)  share of capital (%)  observed defaults (%)
class                                                                                                 
C1 (safe)              1.0           22.7            44.3                  10.8                    1.0
C2                     2.2           24.2            60.3                  15.7                    2.7
C3                     3.6           25.5            65.7                  18.0                    4.0
C4                     6.0           27.6            69.4                  20.6                    6.2
C5 (risky)            16.3           35.5            91.3                  34.9                   16.2
```

**Step 3: IRB against standardized, class by class.** The standardized weight (75%) does not depend on the class: in which classes is the internal model more favorable, and in which is it more severe?

```python
tab["IRB gain vs standardized (points of weight)"] = 75 - tab["IRB weight (%)"]
print(tab[["IRB weight (%)", "IRB gain vs standardized (points of weight)"]].round(1).to_string())
```
<!--output-->
```text
            IRB weight (%)  IRB gain vs standardized (points of weight)
class                                                                  
C1 (safe)             44.3                                         30.7
C2                    60.3                                         14.7
C3                    65.7                                          9.3
C4                    69.4                                          5.6
C5 (risky)            91.3                                        -16.3
```

**Reading the result.** The expected loss is \$4.47M (3.3% of the exposure) and the capital \$7.44M (5.5%), an average risk weight of 68.6% against 75% in the standardized approach. **Capital is concentrated on the bad borrowers**: the riskiest class (C5, average PD 16%) makes up only 26% of the exposure but carries **35% of the capital**; its risk weight (91%) is the only one to exceed the standardized 75% (16 points more), while the safest class (C1, PD 1%) is at 44%, 31 points less. The internal model is therefore **more favorable for good borrowers and more severe for bad ones**: this is what a risk-sensitive framework does. The defaults observed by class (1.0%, 2.7%, 4.0%, 6.2%, 16.2%) follow the average PD: the PD model is well calibrated, which the capital takes for granted.

**Going further.** (1) Replace the average LGD with an LGD by type of security (`recoveries.csv`): what happens to the capital? (2) Apply the "corporates" formula (`k_corporate`, maturity 2.5 years) to the same portfolio: by how much does the capital increase? Does it make sense for loans to individuals? (3) The PDs exceed 0.5 for a few loans: cap them at 0.30 and measure the effect.

### Application 4.2 — Simulating the loss at the 99.9% quantile: granularity and correlation

*Sections 4.1.4 and 4.1.6 of the book.* **Goal**: recover the IRB formula by simulation, and measure the effect of the size of the portfolio and of the asset correlation.

**Step 1: a simulation.** We draw 200,000 "years" for a portfolio of 20,000 loans with a PD of 6% and an asset correlation of 4.6%.

```python
p0, rho0 = 0.06, float(rho_other_retail(0.06))
losses = vasicek_portfolio_loss(p0, rho0, 20000, 200000, seed=3)
q_sim = np.quantile(losses, 0.999)
q_for = float(k_vasicek(p0, 1.0, rho0)) + p0
print("rho = %.4f | simulated mean loss = %.4f | simulated quantile = %.4f | formula = %.4f" % (rho0, losses.mean(), q_sim, q_for))
```
<!--output-->
```text
rho = 0.0459 | simulated mean loss = 0.0600 | simulated quantile = 0.1811 | formula = 0.1804
```

**Step 2: granularity.** The formula assumes infinitely many small loans. What happens to the quantile with 50, 200, 1,000, or 20,000 loans?

```python
res = {}
for n in (50, 200, 1000, 20000):
    L = vasicek_portfolio_loss(p0, rho0, n, 200000, seed=4)
    res[n] = round(float(np.quantile(L, 0.999)), 4)
print("99.9% quantile by number of loans:", res, "| formula:", round(q_for, 4))
```
<!--output-->
```text
99.9% quantile by number of loans: {50: 0.24, 200: 0.2, 1000: 0.183, 20000: 0.1795} | formula: 0.1804
```

**Step 3: the correlation.** The correlation is imposed by the text; what happens if the true one is twice as large?

```python
for r in (0.02, rho0, 0.09, 0.18):
    L = vasicek_portfolio_loss(p0, r, 20000, 200000, seed=5)
    print("rho = %.3f: simulated 99.9%% quantile = %.4f | by the formula = %.4f" % (r, np.quantile(L, 0.999), float(k_vasicek(p0, 1.0, r)) + p0))
```
<!--output-->
```text
rho = 0.020: simulated 99.9% quantile = 0.1287 | by the formula = 0.1294
rho = 0.046: simulated 99.9% quantile = 0.1793 | by the formula = 0.1804
rho = 0.090: simulated 99.9% quantile = 0.2529 | by the formula = 0.2553
rho = 0.180: simulated 99.9% quantile = 0.3897 | by the formula = 0.3939
```

**Reading the result.** For 20,000 loans, the simulated quantile (0.1811) is within 0.4% of the formula (0.1804): the gap is simulation noise. **Granularity** matters much more: with 50 loans the 99.9% quantile is 0.24, with 200 loans 0.20, with 1,000 loans 0.183; it meets the formula (0.1795 for 20,000 loans, 0.1804 by the formula) only with many loans. A portfolio of a few dozen large loans therefore cannot be handled by the IRB formula without a concentration adjustment: this is the purpose of Pillar 2. As for the **correlation**, it is the most influential parameter: the quantile goes from 0.129 for $\rho=0.02$ to 0.390 for $\rho=0.18$, a factor of 3. The simulation confirms the formula for each of the values.

**Going further.** Plot the histogram of `losses` and mark the expected loss and the quantile on it; compute the **99% quantile** and the **99.99% quantile**: by how much would the capital change if the regulator changed the confidence level?

### Application 4.3 — The procyclicality of capital

*Section 4.1.6 of the book.* **Goal**: measure what happens when the PD used is that of the moment (*point in time*) rather than the average over the cycle (*through the cycle*).

**Step 1: the data.** `macro_default_rates.csv` gives the default rate of a portfolio over 80 quarters. We take it as the PD of the moment.

```python
macro = load("macro_default_rates.csv")
macro["pd_pit"] = macro["default_rate"]
macro["pd_ttc"] = macro["pd_pit"].mean()
print("default rate: mean %.2f%% | minimum %.2f%% | maximum %.2f%% (quarter %d)" % (
    100 * macro["pd_pit"].mean(), 100 * macro["pd_pit"].min(), 100 * macro["pd_pit"].max(), macro.loc[macro["pd_pit"].idxmax(), "quarter"]))
```
<!--output-->
```text
default rate: mean 3.06% | minimum 0.99% | maximum 12.83% (quarter 52)
```

**Step 2: capital depending on the PD.** For an LGD of 46%, we compute the capital per dollar of exposure with the PD of the moment, with the average PD, and with a **smoothed** PD (moving average over 16 quarters).

```python
macro["k_pit"] = k_retail(macro["pd_pit"], LGD)
macro["k_ttc"] = k_retail(macro["pd_ttc"], LGD)
macro["pd_smooth"] = macro["pd_pit"].rolling(16, min_periods=1).mean()
macro["k_smooth"] = k_retail(macro["pd_smooth"], LGD)
peak = macro["pd_pit"].idxmax()
print("capital at the peak of the crisis: moment %.2f%% | cycle average %.2f%% | smoothed %.2f%%" % (
    100 * macro.loc[peak, "k_pit"], 100 * macro.loc[peak, "k_ttc"], 100 * macro.loc[peak, "k_smooth"]))
print("minimum / maximum capital (moment): %.2f%% / %.2f%%" % (100 * macro["k_pit"].min(), 100 * macro["k_pit"].max()))
```
<!--output-->
```text
capital at the peak of the crisis: moment 6.78% | cycle average 5.15% | smoothed 5.04%
minimum / maximum capital (moment): 3.73% / 6.78%
```

**Step 3: the bank's ratio.** Suppose the bank holds capital equal to 1.3 times the **average** IRB requirement (computed with the average PD) and does not increase it. What ratio of "capital held / capital required" does it get, quarter after quarter?

```python
held = 1.3 * macro["k_ttc"].iloc[0]
for name in ("k_pit", "k_smooth"):
    ratio = held / macro[name]
    print("%-8s: minimum ratio %.2f (quarter %d) | quarters below 1.00: %d" % (name, ratio.min(), macro.loc[ratio.idxmin(), "quarter"], int((ratio < 1).sum())))
```
<!--output-->
```text
k_pit   : minimum ratio 0.99 (quarter 52) | quarters below 1.00: 1
k_smooth: minimum ratio 1.23 (quarter 65) | quarters below 1.00: 0
```

**Reading the result.** At the peak of the crisis (quarter 52, default rate of 12.8%), the capital computed with the PD of the moment is 6.78% of the exposure, against 5.15% with the average PD of the cycle: **+32%** in the middle of a crisis; from trough (3.73%) to peak (6.78%), it increases by **82%**. A bank holding capital equal to 1.3 times the average requirement would see its ratio fall to 0.99: for one quarter it goes **below the requirement**, although the capital it holds has not moved. With a PD smoothed over 16 quarters, the ratio does not fall below 1.23, but the requirement **reacts late** (the minimum comes in quarter 65, after the crisis): smoothing removes procyclicality at the price of capital that is underestimated when the crisis breaks out. Neither solution is free: hence countercyclical buffers, which ask for more capital **before** the crisis.

**Going further.** A **countercyclical buffer** means requiring more capital when credit is growing fast. Define a buffer proportional to the gap between the smoothed PD and its mean, and see whether it flattens the ratio.

### Application 4.4 — Aggregating the modules of the solvency capital

*Sections 4.2.4 and 4.2.5 of the book.* **Goal**: compute an insurer's solvency capital requirement by aggregating modules, measure diversification, and test the sensitivity to the correlation matrix.

**Step 1: the reference calculation.** The modules are those of the book (in \$ million): market 110, counterparty default 20, life 30, health 45, non-life 140.

```python
modules = ["market", "default", "life", "health", "non-life"]
charges = np.array([110, 20, 30, 45, 140.])
corr = np.array([[1, .25, .25, .25, .25], [.25, 1, .25, .25, .5], [.25, .25, 1, .25, 0],
                 [.25, .25, .25, 1, .5], [.25, .5, 0, .5, 1]])
bscr = aggregate(charges, corr)
print("sum %.0f | basic SCR %.1f | diversification %.1f (%.1f%%)" % (charges.sum(), bscr, charges.sum() - bscr, 100 * (charges.sum() - bscr) / charges.sum()))
```
<!--output-->
```text
sum 345 | basic SCR 241.8 | diversification 103.2 (29.9%)
```

**Step 2: extreme cases and a variant.** Correlation 1 everywhere (no diversification), 0 everywhere (independent modules), the reference matrix, and the same matrix with a correlation of 0.5 between market and non-life (a great storm that also brings the markets down).

```python
R1 = np.ones((5, 5))
R0 = np.eye(5)
Rv = corr.copy(); Rv[0, 4] = Rv[4, 0] = 0.5
for name, R in (("correlation 1", R1), ("reference", corr), ("market/non-life at 0.5", Rv), ("correlation 0", R0)):
    print("%-22s basic SCR %.1f" % (name, aggregate(charges, R)))
```
<!--output-->
```text
correlation 1          basic SCR 345.0
reference              basic SCR 241.8
market/non-life at 0.5 basic SCR 257.2
correlation 0          basic SCR 187.1
```

**Step 3: the contribution of each module.** The derivative of the basic SCR with respect to a charge is called its **marginal contribution**; the sum of the contributions (charge × derivative) gives back the basic SCR (Euler's theorem).

```python
contrib = charges * (corr @ charges) / bscr
print(pd.DataFrame({"module": modules, "charge": charges, "contribution": contrib.round(1), "share (%)": (100 * contrib / bscr).round(1)}).to_string(index=False))
print("sum of the contributions:", round(contrib.sum(), 1), "= basic SCR", round(bscr, 1))
```
<!--output-->
```text
  module  charge  contribution  share (%)
  market   110.0          76.8       31.7
 default    20.0          11.3        4.7
    life    30.0           9.1        3.8
  health    45.0          28.8       11.9
non-life   140.0         115.8       47.9
sum of the contributions: 241.8 = basic SCR 241.8
```

**Reading the result.** Diversification is considerable but **depends on the matrix**: the basic SCR is \$345M if everything is perfectly correlated, \$241.8M with the reference matrix, \$187.1M if the modules were independent. Changing a **single** correlation (market/non-life from 0.25 to 0.5) takes it to \$257.2M (+\$15.4M, +6%). The contributions show that **the two largest modules carry 80% of the basic SCR** (non-life 47.9%, market 31.7%) although they represent 72.5% of the sum of the charges: the small modules benefit more from diversification, the large ones less. The sum of the contributions gives back exactly the basic SCR (homogeneity of degree 1).

**Going further.** The non-life module itself aggregates sub-modules (premiums and reserves, catastrophes): split the \$140M into 120 and 60 with a correlation of 0.25, and check whether the overall total stays consistent.

### Application 4.5 — Risk margin and resistance to shocks

*Sections 4.2.3 and 4.2.6 of the book.* **Goal**: compute the risk margin with the cost of capital method, see how it depends on the run-off pattern, then test the solvency ratio after market shocks.

**Step 1: the risk margin.** We take the SCR of the book (\$253.8M), a cost of capital of 6%, and discounting at 2%. Three run-off patterns for the commitments: fast, central, slow.

```python
scr = bscr + 12.0                                       # with $12M of operational risk
def risk_margin(scr0, pattern, rate=0.02, c=0.06):
    return c * sum(scr0 * m / (1 + rate) ** (t + 1) for t, m in enumerate(pattern))
patterns = {"fast": [1, .5, .2, .05], "central": [1, .7, .45, .25, .1], "slow": [1, .85, .7, .55, .4, .28, .18, .1, .05]}
RM = {name: risk_margin(scr, m) for name, m in patterns.items()}
print({name: round(v, 1) for name, v in RM.items()})
```
<!--output-->
```text
{'fast': 25.8, 'central': 36.5, 'slow': 58.8}
```

**Step 2: the ratio after a shock.** With \$1,270M of assets and \$900M of best estimate, own funds are assets − best estimate − risk margin. A market shock lowers the assets; we also assume (a simple hypothesis) that the SCR rises by 10% for every \$50M of shock, because the investment portfolio becomes more concentrated.

```python
OF0 = 1270 - 900 - RM["central"]
rows = []
for shock in (0, 50, 100, 150, 200):
    of = OF0 - shock
    scr_c = scr * (1 + 0.10 * shock / 50)
    rows.append({"shock ($M)": shock, "own funds": round(of, 1), "ratio, fixed SCR (%)": round(100 * of / scr, 1),
                 "ratio, rising SCR (%)": round(100 * of / scr_c, 1)})
print(pd.DataFrame(rows).to_string(index=False))
```
<!--output-->
```text
 shock ($M)  own funds  ratio, fixed SCR (%)  ratio, rising SCR (%)
          0      333.5                 131.4                  131.4
         50      283.5                 111.7                  101.5
        100      233.5                  92.0                   76.7
        150      183.5                  72.3                   55.6
        200      133.5                  52.6                   37.6
```

**Reading the result.** The risk margin depends on the **run-off pattern**: \$25.8M for a portfolio that runs off in four years, \$36.5M for the central pattern (five years), \$58.8M for a slow pattern (nine years), that is **2.3 times** the fast one: long-tail lines tie up capital for longer. As for the ratio, with a constant SCR the mutual insurer withstands a shock of \$79.7M before going below 100%; if the SCR rises too (here +10% for every \$50M), the limit falls to **about \$53M**, and at \$100M of shock the ratio is 76.7% instead of 92%. **The ratio is squeezed from above and from below at once**: own funds decrease and the capital required increases.

**Going further.** What is the largest shock the mutual insurer can withstand without going below 100%? Find it with a search (bisection) under both assumptions.

### Application 4.6 — The contractual service margin, year by year

*Section 4.4.1 of the book.* **Goal**: program the life of the CSM of a group of contracts over three years, with an experience variance and a revision of assumptions.

**Step 1: the function.** It takes the premium, the present value of the expected claims, the risk adjustment, the coverage period, the claims actually observed each year, and the revisions of the present value of **future claims** (positive = more claims). Zero discount rate, as in the book.

```python
def ifrs17(premium, pv_claims, ra, years, obs_claims=None, revisions=None):
    csm = premium - (pv_claims + ra)
    if csm < 0:                                          # onerous contract: immediate loss
        return pd.DataFrame([{"year": 0, "opening CSM": 0.0, "release": 0.0, "revenue": 0.0, "claims expense": 0.0, "service result": csm}])
    exp_claims, ra_year, rows = pv_claims / years, ra / years, []
    for a in range(1, years + 1):
        rev = (revisions or {}).get(a, 0.0)
        csm -= rev                                       # a rise in future claims reduces the CSM...
        exp_claims += rev / (years - a + 1)              # ... and raises the expected claims of the remaining years
        rel = csm / (years - a + 1)
        obs = (obs_claims or {}).get(a, exp_claims)
        rows.append({"year": a, "opening CSM": round(csm, 2), "release": round(rel, 2), "revenue": round(exp_claims + ra_year + rel, 2),
                     "claims expense": round(obs, 2), "service result": round(exp_claims + ra_year + rel - obs, 2)})
        csm -= rel
    return pd.DataFrame(rows)
print(ifrs17(100, 70, 8, 3).to_string(index=False))
```
<!--output-->
```text
 year  opening CSM  release  revenue  claims expense  service result
    1        22.00     7.33    33.33           23.33            10.0
    2        14.67     7.33    33.33           23.33            10.0
    3         7.33     7.33    33.33           23.33            10.0
```

**Step 2: bad news.** The claims of year 1 are 28 (instead of 23.33) and, at the start of year 2, the present value of future claims is revised by +6.

```python
print(ifrs17(100, 70, 8, 3, obs_claims={1: 28.0}, revisions={2: 6.0}).to_string(index=False))
```
<!--output-->
```text
 year  opening CSM  release  revenue  claims expense  service result
    1        22.00     7.33    33.33           28.00            5.33
    2         8.67     4.33    33.33           26.33            7.00
    3         4.33     4.33    33.33           26.33            7.00
```

**Step 3: an onerous contract.** Expected claims of 95.

```python
print(ifrs17(100, 95, 8, 3).to_string(index=False))
```
<!--output-->
```text
 year  opening CSM  release  revenue  claims expense  service result
    0          0.0      0.0      0.0             0.0              -3
```

**Reading the result.** Without surprises, the service result is 10 per year and the revenue 33.33 (one third of the premium). With the bad news of year 1, that year's result falls to 5.33 (the experience variance of 4.67 hits the result **immediately**); the revision of +6 in future claims, for its part, **reduces the CSM** and lowers the release in years 2 and 3 from 7.33 to 4.33. Revenue stays at 33.33 (3 more of expected claims, 3 less of CSM), but the claims expense rises to 26.33: the result of those two years is 7 (10 minus 3) instead of 10. Over three years, the cumulative result is $19.33=30-4.67-6$: **the past variance and the future variance are both paid for, but at different dates**. The onerous contract, finally, triggers a loss of 3 **on day one** and has no CSM to release.

**Going further.** Add a discount rate of 3% on the fulfillment cash flows and the **accretion of interest** on the CSM at the rate locked in at inception: by how much does the CSM released change?

### Application 4.7 — Comparing Takaful models: where both sides come out ahead

*Sections 4.3.2 and 4.5.2 to 4.5.5 of the book.* **Goal**: explore the parameters of the hybrid model for the auto fund, and find those for which neither the operator nor the participants systematically lose.

**Step 1: one fund, one model.** `simulate_fund` runs the fifteen years of a fund and returns a yearly table: surplus, interest-free loan, repayment, distribution, reserve, operator's result.

```python
tk = load("takaful_funds.csv")
auto = tk[tk["fund"] == "auto"]
r = simulate_fund(auto, "hybrid", wakala=0.12, mudaraba_share=0.30)
print((r.set_index("year")[["surplus", "new_qard", "distributed", "closing_reserve", "operator_result"]].tail(5) / 1e6).round(2).to_string())
```
<!--output-->
```text
      surplus  new_qard  distributed  closing_reserve  operator_result
year                                                                  
2020     4.68       0.0         3.28            14.91             1.40
2021     6.07       0.0         4.25            16.73             1.30
2022     7.28       0.0         5.10            18.91             1.43
2023    11.51       0.0         8.06            22.36             1.62
2024     4.96       0.0         3.48            23.85             1.76
```

**Step 2: a grid of parameters.** We vary the wakala rate (from 10% to 22%) and the mudaraba share (0, 30%, 60%) and record, for each pair, the operator's cumulative result, the years in deficit, and the amounts distributed.

```python
rows = []
for w in (0.10, 0.12, 0.14, 0.16, 0.18, 0.20, 0.22):
    for m in (0.0, 0.30, 0.60):
        r = simulate_fund(auto, "hybrid", wakala=w, mudaraba_share=m)
        rows.append({"wakala (%)": round(100 * w), "mudaraba (%)": round(100 * m), "operator ($M)": r["operator_result"].sum() / 1e6,
                     "deficit years": int((r["surplus"] < 0).sum()), "distributed ($M)": r["distributed"].sum() / 1e6})
grid = pd.DataFrame(rows)
print(grid.pivot(index="wakala (%)", columns="mudaraba (%)", values="operator ($M)").round(1).to_string())
```
<!--output-->
```text
mudaraba (%)    0     30    60
wakala (%)                    
10            -0.0   2.3   4.5
12            15.1  17.0  18.9
14            30.2  31.7  33.2
16            45.3  46.4  47.5
18            60.4  61.0  61.6
20            75.5  75.7  75.9
22            90.6  90.6  90.7
```

**Step 3: the viable region.** We look for the pairs where the operator earns at least \$5M over fifteen years, the fund has at most 2 years in deficit, and the participants receive at least \$40M.

```python
viable = grid[(grid["operator ($M)"] >= 5) & (grid["deficit years"] <= 2) & (grid["distributed ($M)"] >= 40)]
print(viable.round(1).to_string(index=False) if len(viable) else "no viable pair")
print(grid[grid["mudaraba (%)"] == 30][["wakala (%)", "deficit years", "distributed ($M)"]].round(1).to_string(index=False))
```
<!--output-->
```text
 wakala (%)  mudaraba (%)  operator ($M)  deficit years  distributed ($M)
         12             0           15.1              0              57.1
         12            30           17.0              0              55.7
         12            60           18.9              0              54.3
         14             0           30.2              0              45.6
         14            30           31.7              0              44.5
         14            60           33.2              0              43.4
 wakala (%)  deficit years  distributed ($M)
         10              0              66.9
         12              0              55.7
         14              0              44.5
         16              1              33.4
         18              2              23.1
         20              6              13.9
         22              8               2.4
```

**Reading the result.** The operator's result is **almost linear** in the wakala rate: \$15M more for every two points (at 10%, the operator only just covers its actual expenses), while the mudaraba share adds little (\$4.5M at most for 60 points). On the participants' side, the distribution falls by about \$11M with each 2-point rise in the wakala rate (from \$67M at 10% to \$2M at 22%, for a mudaraba share of 30%), and deficit years appear from 16% on (one year), then 18% (two), 20% (six), 22% (eight). The **viable region** (operator ≥ \$5M, at most 2 years in deficit, participants ≥ \$40M) is narrow: it comes down to wakala rates of **12% to 14%** (with any of the mudaraba shares tested). Above, the condition on the participants is violated; below, the operator earns too little. **The rate of a Takaful contract is therefore a negotiation between two constraints, and the fund's ratio of claims to contributions sets its window.**

**Going further.** Add a performance fee of 10% of the positive surplus for the operator and see whether it widens the viable region. Draw no conclusion from **a single** draw of fifteen years: simulate the claims (gamma distribution with a mean of 78% of contributions and a standard deviation of 4.5 points) and look at the **distribution** of the operator's result.

### Application 4.8 — Detecting suspicious transactions, from end to end

*Sections 4.6.2 to 4.6.7 of the book.* **Goal**: chain together features per account, rules, graph, anomalies, and supervised learning, then choose the number of alerts to examine with a cost calculation.

**Step 1: features per account and rules.**

```python
tx, accounts, truth = load("aml_transactions.csv"), load("aml_accounts.csv"), load("aml_truth.csv")
F = account_features(tx, accounts).merge(truth, on="account_id")
y = F["suspicious"].values
rule = (F["max_deposits_below_14d"] >= 5) | ((F["max_transfers_in_3d"] >= 8) & (F["risk_outflow_share"] >= 0.5)) | (F["n_out_risk_country"] >= 4)
print("accounts:", len(F), "| suspicious:", int(y.sum()), "| alerts from the rules:", int(rule.sum()), "| true cases found:", int((rule & (y == 1)).sum()))
```
<!--output-->
```text
accounts: 3000 | suspicious: 57 | alerts from the rules: 42 | true cases found: 42
```

**Step 2: the graph.** Transfers of at least \$2,000, cycles of length at most 4.

```python
import networkx as nx
large = tx[(tx["type"] == "transfer") & (tx["direction"] == "debit") & (tx["counterparty"] > 0) & (tx["amount"] >= 2000)]
G = nx.DiGraph(); G.add_edges_from(zip(large["account_id"], large["counterparty"]))
F["in_cycle"] = F["account_id"].isin(set(c for cyc in nx.simple_cycles(G, length_bound=4) for c in cyc)).astype(int)
print("accounts in a cycle:", int(F["in_cycle"].sum()), "| of which suspicious:", int(F.loc[F["in_cycle"] == 1, "suspicious"].sum()))
```
<!--output-->
```text
accounts in a cycle: 12 | of which suspicious: 12
```

**Step 3: anomalies and supervised learning.** An isolation forest (no labels) and a boosting (labels, stratified cross-validation), with the graph feature.

```python
from sklearn.ensemble import IsolationForest
from sklearn.model_selection import StratifiedKFold, cross_val_predict
import lightgbm as lgb
cols = ["n_tx", "total_amount", "n_deposits_below", "max_deposits_below_14d", "max_transfers_in_3d", "n_out_risk_country", "amount_risk_country", "risk_outflow_share"]
Xl = np.log1p(F[cols].values)
score_if = -IsolationForest(n_estimators=200, random_state=0, contamination=0.02).fit(Xl).score_samples(Xl)
gbm = lgb.LGBMClassifier(n_estimators=150, learning_rate=0.05, num_leaves=8, min_child_samples=5, verbose=-1, random_state=0, n_jobs=1)
score_gbm = cross_val_predict(gbm, np.column_stack([Xl, F["in_cycle"]]), y, cv=StratifiedKFold(5, shuffle=True, random_state=0), method="predict_proba")[:, 1]
```

**Step 4: choosing the number of alerts.** An examination costs \$200; a missed case costs \$15,000 (illustrative values). The total cost of $k$ alerts examined is $200k+15{,}000\times(\text{cases not found})$.

```python
def cost(score, k):
    found = y[np.argsort(-score)[:k]].sum()
    return 200 * k + 15000 * (y.sum() - found)
for name, s in (("isolation forest", score_if), ("boosting + cycle", score_gbm)):
    ks = np.arange(0, 601)
    c = np.array([cost(s, k) for k in ks])
    print("%-17s optimal k = %3d | minimum cost = $%.0f | cost with no alert at all = $%.0f" % (name, ks[c.argmin()], c.min(), c[0]))
```
<!--output-->
```text
isolation forest  optimal k = 292 | minimum cost = $58400 | cost with no alert at all = $855000
boosting + cycle  optimal k =  61 | minimum cost = $12200 | cost with no alert at all = $855000
```

**Reading the result.** The rules raise 42 alerts, all correct (a recall of 74%), and the graph points to 12 accounts in cycles, all suspicious: the two methods complement each other. For the choice of the number of alerts, **boosting enriched with the graph** has a minimum cost of \$12,200, examining 61 accounts (barely more than the 57 real cases), against \$855,000 with no alert at all (57 missed cases × \$15,000). The **isolation forest** needs 292 alerts to reach its optimum, and its minimum cost is \$58,400, almost five times more: its alerts are less precise, and more of them have to be examined to find the same cases. The **optimal threshold** depends directly on the ratio between the cost of a missed case and that of an examination (here 75 to 1): the more a missed case costs, the more unnecessary alerts we accept.

**Going further.** Vary the cost of a missed case (\$1,000, \$15,000, \$150,000): how does the optimal number of alerts change? What does the comparison with the team's actual capacity teach you?

## Exercises

### Exercise 4.1 ⭐ — The IRB formula by hand (section 4.1.4)

A retail exposure has a PD of 1%, an LGD of 45%, and an asset correlation of 12%. Compute the capital per dollar of exposure $K$ and the risk weight. You are given $\Phi^{-1}(0.01)=-2.3263$, $\Phi^{-1}(0.999)=3.0902$, and $\Phi(-1.34)\approx 0.0901$.

### Exercise 4.2 ⭐ — Ratios and buffers (section 4.1.2)

A bank has \$200M of risk-weighted assets, \$12M of Common Equity Tier 1 (CET1), \$2M of hybrid Tier 1 instruments, and \$4M of Tier 2. With minimums of 4.5%, 6%, and 8% and a conservation buffer of 2.5%, what are the requirements and the shortfall, if any? How much CET1 must be raised to satisfy everything?

### Exercise 4.3 ⭐⭐ — The expected loss of the Vasicek model (section 4.1.4)

Check numerically that the expected value of the conditional PD $p(Z)$ equals the PD, for two pairs (PD, $\rho$) of your choice. Why does this property justify subtracting the expected loss to obtain the capital?

### Exercise 4.4 ⭐⭐ — From which PD does IRB become more severe than the standardized approach? (section 4.1.5)

With an LGD of 46%, for which PD does the risk weight of the "other retail exposures" formula exceed 75%? Compare with the weight of the corporate formula (maturity 2.5 years) at this PD.

### Exercise 4.5 ⭐⭐ — Sensitivities of the capital (sections 4.1.5, 4.1.6)

For a homogeneous portfolio (PD 6%, LGD 46%), compute the capital per dollar of exposure: (a) with the correlation of the formula; (b) with a doubled correlation; (c) with a downturn LGD of 56%; (d) with both changes. Which parameter weighs the most?

### Exercise 4.6 ⭐⭐ — An SCR with three modules, by hand (section 4.2.4)

Modules: market 100, non-life 60, life 40 (\$ million). Correlations: market/non-life 0.25, market/life 0.25, non-life/life 0. Compute the basic SCR and the diversification.

### Exercise 4.7 ⭐⭐ — A risk margin, by hand (section 4.2.3)

The future capital required for a portfolio in run-off is \$60M, \$30M, and \$10M at the next three dates; the discount rate is 3% and the cost of capital 6%. Compute the risk margin. What does it become if the run-off is twice as slow (60, 60, 30, 30, 10, 10)?

### Exercise 4.8 ⭐⭐⭐ — Tails and aggregation (section 4.2.5)

Take the five modules of application 4.4 again. Simulate the 99.5% quantile of the total loss with a Student t copula with 3, 4, 8, and 30 degrees of freedom, and normal margins calibrated on the same stand-alone charges. What do you observe when the number of degrees of freedom increases?

### Exercise 4.9 ⭐ — A CSM by hand (section 4.4.1)

A group of four-year contracts collects 200 of premiums; expected claims have a present value of 130, and the risk adjustment is 20. Zero discount rate, constant coverage. Compute the initial CSM, its annual release, and the annual revenue. Then: at the end of year 2, the present value of future claims is revised by +10; what does the release of years 3 and 4 become?

### Exercise 4.10 ⭐⭐ — The wakala rate that suits both sides (section 4.5.2)

For each of the three funds, compute the interval of wakala rates between the operator's actual expenses (10% of contributions) and the rate that brings the participants' average surplus to zero. What can you say about the fund with the narrowest interval?

### Exercise 4.11 ⭐⭐ — Tuning a structuring rule (section 4.6.3)

For the rule "at least $n$ cash deposits between \$9,000 and \$10,000 in a window of $w$ days", vary $n$ (3 to 8) and $w$ (7, 14, 30). Which pair would you choose if the team cannot examine more than 30 accounts?

### Exercise 4.12 ⭐⭐⭐ — The full graph points to nobody (section 4.6.4)

Build the graph of **all** transfers between accounts and measure the size of its largest strongly connected component. Then keep only the transfers of at least \$500, \$1,000, \$2,000, and \$3,000, and give, for each threshold, the number of cycles of length at most 4 and the share of the accounts found that are true circular transfers.

## Solutions

### Solution 4.1

We first compute $\sqrt{\rho}=\sqrt{0.12}=0.3464$ and $\sqrt{1-\rho}=\sqrt{0.88}=0.9381$. The numerator of the argument of $\Phi$ is $-2.3263+0.3464\times3.0902=-1.2558$; divided by $0.9381$, it gives $-1.3386$, and $\Phi(-1.3386)\approx0.0903$. So $K=0.45\times(0.0903-0.01)=0.45\times0.0803\approx0.0361$: about **3.6% of the exposure** (with the rounded value given in the exercise, $\Phi(-1.34)\approx0.0901$, we find 3.60%), that is a risk weight of about **45%** ($12.5\times0.0361\approx45.2\%$). Check:

```python
print(round(float(k_vasicek(0.01, 0.45, 0.12)), 4), "| risk weight:", round(12.5 * float(k_vasicek(0.01, 0.45, 0.12)), 3))
```
<!--output-->
```text
0.0361 | risk weight: 0.452
```

### Solution 4.2

Requirements in \$ million for \$200M of RWA:

- CET1: $4.5+2.5=7\%$, that is 14;
- Tier 1: $6+2.5=8.5\%$, that is 17;
- total: $8+2.5=10.5\%$, that is 21.

Available: CET1 12, Tier 1 $12+2=14$, total $14+4=18$. Shortfalls: $14-12=2$, $17-14=3$, $21-18=3$. Raising **\$3M of CET1** solves everything: CET1 15 (≥ 14), Tier 1 17 (≥ 17), total 21 (≥ 21). Raising only \$2M (the CET1 shortfall) would not be enough, because Tier 1 and the total would remain \$1M short: CET1 that is raised counts **in all three ratios at once**.

### Solution 4.3

```python
rng = np.random.default_rng(0)
Z = rng.standard_normal(2_000_000)
for p_, r_ in ((0.02, 0.10), (0.15, 0.04)):
    pc = norm.cdf((norm.ppf(p_) - np.sqrt(r_) * Z) / np.sqrt(1 - r_))
    print("PD = %.2f, rho = %.2f: mean of p(Z) = %.4f" % (p_, r_, pc.mean()))
```
<!--output-->
```text
PD = 0.02, rho = 0.10: mean of p(Z) = 0.0200
PD = 0.15, rho = 0.04: mean of p(Z) = 0.1500
```

The expected value of $p(Z)$ is the PD: this is the **identity** $E[\Phi((c-\sqrt\rho Z)/\sqrt{1-\rho})]=\Phi(c)$, which says that the unconditional probability of default is the PD. Since the mean loss rate is therefore LGD × PD, it is the **expected loss**; the quantile of $p(Z)$ minus this mean is the excess loss, the **unexpected loss**.

### Solution 4.4

```python
from scipy.optimize import brentq
pd_crit = brentq(lambda p_: 12.5 * float(k_retail(p_, 0.46)) - 0.75, 0.001, 0.5)
print("critical PD (retail): %.4f | corporate weight at this PD: %.3f" % (pd_crit, 12.5 * float(k_corporate(pd_crit, 0.46))))
```
<!--output-->
```text
critical PD (retail): 0.0908 | corporate weight at this PD: 1.904
```

The retail formula becomes more severe than the standardized 75% for a PD of about **9%**; below that, it is more favorable. For the same PD, the corporate formula gives a much higher weight (stronger correlation, maturity adjustment): **the class of the exposure matters as much as its PD**, hence the importance of classifying exposures correctly.

### Solution 4.5

```python
rho_h = float(rho_other_retail(0.06))
for name, r_, l_ in (("reference", rho_h, 0.46), ("doubled correlation", 2 * rho_h, 0.46), ("downturn LGD 56%", rho_h, 0.56), ("both", 2 * rho_h, 0.56)):
    print("%-20s K = %.4f" % (name, float(k_vasicek(0.06, l_, r_))))
```
<!--output-->
```text
reference            K = 0.0554
doubled correlation  K = 0.0912
downturn LGD 56%     K = 0.0674
both                 K = 0.1110
```

Raising the LGD by 10 points (+22%) increases the capital **in the same proportion** (+22%); doubling the correlation increases it by about **65%** (from 5.54% to 9.12%). Of these two changes, then, the doubled correlation weighs the most (for the same relative change, the LGD would weigh more, since its effect is proportional). It is easy to see why the regulator **imposes** the correlation: left to the banks' choice, it would be the most tempting variable to adjust. The two effects multiply (the last case).

### Solution 4.6

$$\text{BSCR}^2=100^2+60^2+40^2+2(0.25)(100)(60)+2(0.25)(100)(40)+2(0)(60)(40)$$

$$=10{,}000+3{,}600+1{,}600+3{,}000+2{,}000=20{,}200,$$

so $\text{BSCR}=\sqrt{20{,}200}\approx142.1$ million dollars. The sum of the charges is 200: **diversification** removes $200-142.1\approx57.9$ million dollars (29%).

```python
print(round(aggregate([100, 60, 40], [[1, .25, .25], [.25, 1, 0], [.25, 0, 1]]), 1))
```
<!--output-->
```text
142.1
```

### Solution 4.7

$$\text{RM}=0.06\,(60/1.03+30/1.03^2+10/1.03^3)=0.06\,(58.25+28.28+9.15)=0.06\times95.68\approx5.74$$

million dollars. With a run-off twice as slow, the discounted sum is

$$60/1.03+60/1.03^2+30/1.03^3+30/1.03^4+10/1.03^5+10/1.03^6$$

and the margin is **\$11.16M**, almost double (×1.9).

```python
def rm_(srs, rate=0.03, c=0.06):
    return c * sum(s / (1 + rate) ** (t + 1) for t, s in enumerate(srs))
print(round(rm_([60, 30, 10]), 2), round(rm_([60, 60, 30, 30, 10, 10]), 2))
```
<!--output-->
```text
5.74 11.16
```

### Solution 4.8

```python
from scipy.stats import t as t_dist
corr5 = np.array([[1, .25, .25, .25, .25], [.25, 1, .25, .25, .5], [.25, .25, 1, .25, 0], [.25, .25, .25, 1, .5], [.25, .5, 0, .5, 1]])
c5 = np.array([110, 20, 30, 45, 140.])
rng = np.random.default_rng(0)
Z = rng.standard_normal((300000, 5)) @ np.linalg.cholesky(corr5).T
for df in (3, 4, 8, 30):
    W = rng.chisquare(df, 300000) / df
    T = Z / np.sqrt(W)[:, None]
    tot = (norm.ppf(t_dist.cdf(T, df)) * c5 / norm.ppf(0.995)).sum(axis=1)
    print("Student t copula, %2d df: 99.5%% quantile = %.1f" % (df, np.quantile(tot, 0.995)))
print("standard formula:", round(aggregate(c5, corr5), 1))
```
<!--output-->
```text
Student t copula,  3 df: 99.5% quantile = 266.5
Student t copula,  4 df: 99.5% quantile = 258.5
Student t copula,  8 df: 99.5% quantile = 252.0
Student t copula, 30 df: 99.5% quantile = 243.9
standard formula: 241.8
```

The **smaller** the number of degrees of freedom, the stronger the tail dependence, and the more the loss at the 99.5% quantile exceeds the standard formula. At 30 degrees of freedom the Student t copula is almost Gaussian, and the quantile comes back close to the formula: **it is dependence in the tails, not linear correlation, that makes the difference** (section 4.2.5).

### Solution 4.9

Initial CSM: $200-(130+20)=50$. Annual release: $50/4=12.5$. Annual revenue: expected claims $130/4=32.5$, plus risk adjustment $20/4=5$, plus CSM $12.5$: **50** per year, one quarter of the premium. After year 2, the remaining CSM is $50-2\times12.5=25$; the revision of +10 in future claims brings it down to 15, released half in year 3 and half in year 4: **7.5 per year** instead of 12.5 (revenue stays at 50, because expected claims rise by 5 per year). Check:

```python
print(ifrs17(200, 130, 20, 4, revisions={3: 10.0}).to_string(index=False))
```
<!--output-->
```text
 year  opening CSM  release  revenue  claims expense  service result
    1         50.0     12.5     50.0            32.5            17.5
    2         37.5     12.5     50.0            32.5            17.5
    3         15.0      7.5     50.0            37.5            12.5
    4          7.5      7.5     50.0            37.5            12.5
```

### Solution 4.10

```python
for fund in ("family", "auto", "health"):
    d = tk[tk["fund"] == fund]
    lr = (d["claims"] / d["contributions"]).mean()
    fr = (d["management_fees"] / d["contributions"]).mean()
    print("%-7s actual expenses %.1f%% | rate that zeroes the average surplus %.1f%% | width of the interval %.1f points" % (fund, 100 * fr, 100 * (1 - lr), 100 * (1 - lr - fr)))
```
<!--output-->
```text
family  actual expenses 10.0% | rate that zeroes the average surplus 26.4% | width of the interval 16.4 points
auto    actual expenses 10.0% | rate that zeroes the average surplus 21.9% | width of the interval 11.9 points
health  actual expenses 10.0% | rate that zeroes the average surplus 24.3% | width of the interval 14.3 points
```

The interval is narrowest for the **auto fund** (from 10% to 21.9%, that is 11.9 points): its ratio of claims to contributions is the highest. A wakala rate inside this interval makes the operator earn money but leaves little room for the yearly variations in claims (standard deviation of 4.5 points): **the narrower the interval, the more delicate it is to set the rate**, and the more the fund will depend on an interest-free loan from the operator.

### Solution 4.11

```python
tx, accounts, truth = load("aml_transactions.csv"), load("aml_accounts.csv"), load("aml_truth.csv")
dep = tx[(tx["type"] == "cash") & (tx["direction"] == "credit") & (tx["amount"] >= 9000) & (tx["amount"] < 10000)].copy()
dep["day"] = (pd.to_datetime(dep["date"]) - pd.to_datetime("2024-01-01")).dt.days
susp = set(truth.loc[truth["suspicious"] == 1, "account_id"])
rows = []
for w in (7, 14, 30):
    mx = dep.groupby("account_id")["day"].apply(lambda s: max_window(np.sort(s.values), w))
    for n in range(3, 9):
        al = set(mx[mx >= n].index)
        rows.append({"window (d)": w, "n": n, "alerts": len(al), "true cases": len(al & susp), "precision": round(len(al & susp) / max(len(al), 1), 2)})
res = pd.DataFrame(rows)
print(res[res["n"].isin([3, 5, 8])].to_string(index=False))
```
<!--output-->
```text
 window (d)  n  alerts  true cases  precision
          7  3      23          15       0.65
          7  5      15          15       1.00
          7  8       9           9       1.00
         14  3      40          15       0.38
         14  5      15          15       1.00
         14  8      15          15       1.00
         30  3      46          15       0.33
         30  5      19          15       0.79
         30  8      15          15       1.00
```

For a capacity of 30 accounts, the rule **(14 days, at least 5 deposits)** raises 15 alerts, all true cases (the 15 structurers): precision and recall of 100% **on this scheme**. A lower threshold (3 deposits) raises 40 alerts with a precision of 38% (beyond capacity); a wider window (30 days) lets legitimate businesses in (19 alerts, precision of 79% for $n=5$); a 7-day window is suitable for $n=5$ (15 cases out of 15) but loses 6 cases out of 15 for $n=8$. The best pair is therefore one that is **selective without losing any cases**.

### Solution 4.12

```python
import networkx as nx
tr = tx[(tx["type"] == "transfer") & (tx["direction"] == "debit") & (tx["counterparty"] > 0)]
Gall = nx.DiGraph(); Gall.add_edges_from(zip(tr["account_id"], tr["counterparty"]))
cc = max(nx.strongly_connected_components(Gall), key=len)
print("full graph: %d distinct transfers, largest strongly connected component: %d accounts" % (Gall.number_of_edges(), len(cc)))
rings = set(truth.loc[truth["scheme"] == "circular", "account_id"])
for threshold in (500, 1000, 2000, 3000):
    e = tr[tr["amount"] >= threshold]
    Gs = nx.DiGraph(); Gs.add_edges_from(zip(e["account_id"], e["counterparty"]))
    cyc = list(nx.simple_cycles(Gs, length_bound=4))
    cs = set(c for cy in cyc for c in cy)
    print("threshold $%4d: %4d transfers | %2d cycles | %3d accounts | share of true rings %.2f" % (threshold, Gs.number_of_edges(), len(cyc), len(cs), len(cs & rings) / max(len(cs), 1)))
```
<!--output-->
```text
full graph: 17652 distinct transfers, largest strongly connected component: 2969 accounts
threshold $ 500: 2669 transfers |  4 cycles |  13 accounts | share of true rings 0.92
threshold $1000:  904 transfers |  3 cycles |  12 accounts | share of true rings 1.00
threshold $2000:  226 transfers |  3 cycles |  12 accounts | share of true rings 1.00
threshold $3000:   80 transfers |  3 cycles |  12 accounts | share of true rings 1.00
```

The full graph has 17,652 distinct transfers and a strongly connected component of **2,969 accounts out of 3,000**: almost every account can be reached from all the others, and looking for cycles in this graph identifies nobody. With a threshold of \$500, we find 4 cycles and 13 accounts, 92% of which are true circular transfers (one chance cycle is added); from \$1,000 on, the 12 accounts found are all circular transfers. **Restricting the graph** (by amount, by period, by length of the cycles) is the condition for pattern detection to mean anything.
