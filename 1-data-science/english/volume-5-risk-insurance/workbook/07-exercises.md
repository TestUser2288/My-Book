# Chapter 7: ➕ Asset-Liability Management and Portfolio Theory — exercises and applications

> 🧭 This workbook chapter goes with chapter 7 of the book (asset-liability management, portfolio theory, surplus). Like the chapter, it is **optional**. The **applications** go back over the book's calculations in code, in small steps; the **exercises** (⭐ direct, ⭐⭐ needs some thought, ⭐⭐⭐ a proof or a small study) end with **solutions**: try first, look afterward.

> ⚠️ **Simulated data, toy model.** The yield curves and the market returns are simulated and **independent**; the liability is a fixed schedule without lapses or options. Nothing here is investment advice.

## Setup

The whole chapter rests on a module written by hand, `build/tools_ch07.py` (life table, cash flows of a life liability, present value, duration, efficient frontier, surplus scenarios). The applications **depend on it only to load the data** and for the long parts; the basic calculations are rewritten here.

```python
import sys
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.optimize import minimize

sys.path.insert(0, "build")
import tools_ch07 as T

pd.set_option("display.width", 200)
b = T.BalanceSheet(surplus=0.10)   # toy balance sheet: liability of a life portfolio, asset = 110% of the liability
c, rets, regimes, lp, mo = T.load()
print(f"liability: ${b.L0/1e6:.1f}M; asset: ${b.A0/1e6:.1f}M; {b.n_contracts} contracts")
```
<!--output-->
```text
liability: $460.2M; asset: $506.2M; 16908 contracts
```

```python hide
def NUM(k, v):
    print("NUM", k, v)
```

## Applications

### Application 7.1 — Price, duration, and convexity of a bond

*Section 7.1.2 of the book.* **Goal**: write the price, the duration and the convexity yourself, check them by finite differences and measure the error of the approximations.

**Step 1: price and duration by hand.** A 10-year bond, coupon 5%, face value 100, rate 3% (annual compounding).

```python
def price(flows, y):
    t = np.arange(1, len(flows) + 1)
    return float((flows / (1 + y) ** t).sum())

def duration_mac(flows, y):
    t = np.arange(1, len(flows) + 1)
    pv = flows / (1 + y) ** t
    return float((t * pv).sum() / pv.sum())

flows = np.r_[np.full(9, 5.0), 105.0]
P0 = price(flows, 0.03)
print(round(P0, 3), round(duration_mac(flows, 0.03), 3), round(duration_mac(flows, 0.03) / 1.03, 3))
```
<!--output-->
```text
117.06 8.272 8.031
```

**Step 2: check by finite differences.** The modified duration is $-\frac1P\frac{dP}{dy}$, the convexity $\frac1P\frac{d^2P}{dy^2}$.

```python
h = 1e-4
Pm, Pp = price(flows, 0.03 - h), price(flows, 0.03 + h)
dmod_num = -(Pp - Pm) / (2 * h) / P0
conv_num = (Pp - 2 * P0 + Pm) / h**2 / P0
print(round(dmod_num, 4), round(conv_num, 3))
```
<!--output-->
```text
8.0308 80.023
```

**Step 3: error of the approximations.** We compare the exact price after a shock $\Delta y$ with the approximations "duration alone" and "duration + convexity".

```python
dm, cv = duration_mac(flows, 0.03) / 1.03, conv_num
rows = []
for dy in (-0.03, -0.01, -0.005, 0.005, 0.01, 0.03):
    exact = price(flows, 0.03 + dy) / P0 - 1
    rows.append([100 * dy, 100 * exact, 100 * (-dm * dy), 100 * (-dm * dy + 0.5 * cv * dy**2)])
print(pd.DataFrame(rows, columns=["shock (pt)", "exact (%)", "duration (%)", "with convexity (%)"]).round(3).to_string(index=False))
```
<!--output-->
```text
 shock (pt)  exact (%)  duration (%)  with convexity (%)
       -3.0     28.139        24.092              27.693
       -1.0      8.446         8.031               8.431
       -0.5      4.117         4.015               4.115
        0.5     -3.917        -4.015              -3.915
        1.0     -7.645        -8.031              -7.631
        3.0    -20.861       -24.092             -20.491
```

**What we see.** For ±0.5 points, duration alone is almost exact; at 3 points it is off by several percentage points, and convexity corrects most of the error. The error of duration alone is **always in the same direction** (it underestimates the price): this is the sign of positive convexity.

```python hide
NUM("a1_P0", P0); NUM("a1_dmod", dm); NUM("a1_conv", cv)
e3 = price(flows, 0.06) / P0 - 1
NUM("a1_err3", 100 * (e3 - (-dm * 0.03)))
NUM("a1_err3c", 100 * (e3 - (-dm * 0.03 + 0.5 * cv * 0.03**2)))
```
<!--output-->
```text
NUM a1_P0 117.06040567355164
NUM a1_dmod 8.030779348385579
NUM a1_conv 80.02320988797824
NUM a1_err3 3.230892550880704
NUM a1_err3c -0.37015189407831606
```

Here $P=117.06$, $D_{\text{mod}}=8.03$ and $C=80.0$; at +3 points, the gap between the exact price and the approximation by duration alone is 3.23 percentage points, brought down to −0.37 with convexity.

**Going further.** Redo the calculation for a 10-year zero-coupon bond ($D_{\text{mod}}=10/1.03$): its convexity is larger than that of the coupon bond of the same maturity. Why?

### Application 7.2 — Building the liability of a life insurance portfolio

*Section 7.1.3 of the book.* **Goal**: go from the life table to the duration of the liability, and measure how sensitive the result is to the assumptions.

**Step 1: the life table.** Total deaths over 2015–2019 divided by the exposures, by sex and age, then $q=1-e^{-m}$.

```python
d = mo[mo["year"].between(2015, 2019)].groupby(["sex", "age"])[["deaths", "exposure"]].sum()
q = {s: 1 - np.exp(-(d.loc[s, "deaths"] / d.loc[s, "exposure"]).clip(upper=0.9)) for s in ("F", "M")}
tab = pd.DataFrame(q)
print(tab.loc[[0, 30, 50, 70, 90]].round(5))
```
<!--output-->
```text
           F        M
age                  
0    0.00337  0.00439
30   0.00080  0.00105
50   0.00497  0.00610
70   0.03620  0.04804
90   0.25820  0.32794
```

**Step 2: the ratio of actual to expected deaths of the portfolio.** We apply the table to each contract (age reached in 2017) and compare with the number of observed deaths.

```python
age_mid = np.clip(lp["issue_age"] + (2017 - lp["issue_year"]).clip(lower=0), 0, 99)
expected = np.array([tab.loc[a, s] for a, s in zip(age_mid, lp["sex"])]) * lp["exposure_2015_2019"]
ae = lp["deaths"].sum() / expected.sum()
print(lp["deaths"].sum(), "observed deaths;", round(expected.sum(), 1), "expected; A/E =", round(ae, 3))
```
<!--output-->
```text
832 observed deaths; 1061.9 expected; A/E = 0.783
```

**Step 3: cash flows, present value, and duration.** `T.liability_flows` builds the schedule of the contracts in force on January 1, 2020 (no death in 2015–2019, not expired).

```python
flows, n = T.liability_flows(lp, tab, ae)
y = T.annual_rates(b.c0)
print(f"{n} contracts; total cash flow ${flows.sum() / 1e6:.1f}M; PV ${T.present_value(flows, y) / 1e6:.1f}M")
print("Macaulay duration", round(T.macaulay_duration(flows, y), 2), "; modified", round(T.modified_duration(flows, y), 2))
```
<!--output-->
```text
16908 contracts; total cash flow $716.4M; PV $460.2M
Macaulay duration 16.57 ; modified 16.18
```

**Step 4: sensitivity to the assumptions.** We vary the A/E ratio (lower or higher mortality) and add **lapses** (each year, 3% of the contracts still in force disappear).

```python
def liability(ratio, lapse=0.0):
    f, _ = T.liability_flows(lp, tab, ratio)
    f = f * (1 - lapse) ** np.arange(len(f))            # survival of the contract to lapses
    return f, T.present_value(f, y), T.modified_duration(f, y)
rows = {f"A/E = {r:.2f}, lapses {100*k:.0f}%": (liability(r, k)[1] / 1e6, liability(r, k)[2]) for r, k in ((ae, 0), (0.6, 0), (1.0, 0), (ae, 0.03))}
print(pd.DataFrame(rows, index=["PV ($M)", "modified duration"]).T.round(2).to_string())
```
<!--output-->
```text
                       PV ($M)  modified duration
A/E = 0.78, lapses 0%   460.23              16.18
A/E = 0.60, lapses 0%   412.18              17.51
A/E = 1.00, lapses 0%   507.14              14.96
A/E = 0.78, lapses 3%   303.70              12.58
```

**What we see.** Higher mortality brings deaths forward: the present value goes up and the duration goes down. Lapses remove the distant cash flows: the duration falls a lot. A duration calculated on a liability without lapses therefore **overstates** the sensitivity to rates.

```python hide
f6, V6, D6 = liability(0.6); f1, V1, D1 = liability(1.0); fr, Vr, Dr = liability(ae, 0.03)
NUM("a2_ae", ae); NUM("a2_D", T.modified_duration(flows, y)); NUM("a2_D06", D6); NUM("a2_D10", D1); NUM("a2_Dr", Dr)
```
<!--output-->
```text
NUM a2_ae 0.7834922632458028
NUM a2_D 16.17581223089837
NUM a2_D06 17.510657380734905
NUM a2_D10 14.962602419408364
NUM a2_Dr 12.582741341934609
```

Here, A/E = 0.783 and $D_{\text{mod}}=16.2$; it is 17.5 with A/E = 0.6, 15.0 with A/E = 1, and 12.6 with lapses of 3% a year.

### Application 7.3 — Matching the asset to the liability

*Section 7.1.4 of the book.* **Goal**: calculate the dollar duration gap, build a matched portfolio of zero-coupon bonds, and test Redington's conditions by full revaluation.

**Step 1: revaluation functions.** We revalue the liability and a portfolio of zero-coupon bonds (weights by maturity, initial value $A_0$) after a parallel shift.

```python
y0 = b.y0
def asset_value(w, ys):
    return sum(b.A0 * wk * (1 + ys[m - 1]) ** (-m) / (1 + y0[m - 1]) ** (-m) for m, wk in w.items())
def dS(w, dy):
    ys = y0 + dy
    return (asset_value(w, ys) - b.A0 - (T.present_value(b.flows, ys) - b.L0)) / 1e6
D_L = T.modified_duration(b.flows, y0)
D_target = D_L * b.L0 / b.A0
print("D_L =", round(D_L, 2), "; target duration of the asset =", round(D_target, 2))
```
<!--output-->
```text
D_L = 16.18 ; target duration of the asset = 14.71
```

**Step 2: two zero-coupon bonds, at 10 and 20 years.** We look for the weights $(1-w,w)$ that give the target duration.

```python
d10, d20 = 10 / (1 + y0[9]), 20 / (1 + y0[19])
w20 = (D_target - d10) / (d20 - d10)
w_match = {10: 1 - w20, 20: w20}
print({k: round(float(v), 3) for k, v in w_match.items()})
print(pd.Series({f"{100*dy:+.0f} pt": round(dS(w_match, dy), 1) for dy in (-0.03, -0.01, 0.01, 0.03)}).to_string())
```
<!--output-->
```text
{10: 0.493, 20: 0.507}
-3 pt   -48.3
-1 pt    -3.6
+1 pt    -2.5
+3 pt   -15.6
```

**Step 3: which pair of maturities protects best?** For each pair $(m_1,m_2)$, we match the target duration, then measure the **worst change in the surplus** over parallel shocks between −3 and +3 points.

```python
shocks = np.linspace(-0.03, 0.03, 13)
res = []
for m1 in (2, 3, 5, 7, 10):
    for m2 in (15, 20, 25, 30, 40):
        d1, d2 = m1 / (1 + y0[m1 - 1]), m2 / (1 + y0[m2 - 1])
        w2 = (D_target - d1) / (d2 - d1)
        if 0 <= w2 <= 1:
            w = {m1: 1 - w2, m2: w2}
            res.append((m1, m2, min(dS(w, dy) for dy in shocks)))
res = sorted(res, key=lambda r: -r[2])
print(pd.DataFrame(res[:5], columns=["m1", "m2", "worst change in the surplus ($M)"]).round(2).to_string(index=False))
print(pd.DataFrame(res[-3:], columns=["m1", "m2", "worst change in the surplus ($M)"]).round(2).to_string(index=False))
```
<!--output-->
```text
 m1  m2  worst change in the surplus ($M)
  2  30                               0.0
  2  40                               0.0
  3  40                               0.0
  5  40                               0.0
  7  40                               0.0
 m1  m2  worst change in the surplus ($M)
  5  20                            -40.47
  7  20                            -43.52
 10  20                            -48.31
```

**What we see.** The best pairs are the most **distant** ones (a barbell with a very short and a very long end): this is Redington's convexity condition (the dollar convexity of the asset must exceed that of the liability). Pairs close to the liability (10 and 20 years, for example, the pair of step 2) leave a loss of tens of millions of dollars for a 3 point shock.

```python hide
NUM("a3_target", D_target); NUM("a3_best_m1", res[0][0]); NUM("a3_best_m2", res[0][1]); NUM("a3_best", res[0][2])
NUM("a3_worst_m1", res[-1][0]); NUM("a3_worst_m2", res[-1][1]); NUM("a3_worst", res[-1][2])
```
<!--output-->
```text
NUM a3_target 14.705283846271243
NUM a3_best_m1 2
NUM a3_best_m2 30
NUM a3_best 5.960464477539062e-14
NUM a3_worst_m1 10
NUM a3_worst_m2 20
NUM a3_worst -48.31053162424678
```

Here, the pair (2, 30) years comes first, tied with the four other pairs displayed: their worst change, \$0.00M, is that of the zero shock, so the surplus does not fall under any of the shocks we tried. The least good pair is (10, 20) years, at −\$48.3M.

### Application 7.4 — Curve shocks and key rate durations

*Sections 7.1.5 and 7.1.7 of the book.* **Goal**: read the exposure of the liability node by node and test it on shocks that are not parallel, then on the worst movements of the history.

**Step 1: key rate durations.** We move one node of the nine-point curve by 1 basis point and measure the change in the value of the liability.

```python
nodes = [0.25, 1, 2, 3, 5, 7, 10, 20, 30]
kr = {}
for k, m in enumerate(nodes):
    cc = b.c0.copy(); cc[k] += 0.0001
    kr[m] = (T.present_value(b.flows, T.annual_rates(cc)) - b.L0) / 1e3
print("change in the liability for +1 bp ($ thousand)")
print(pd.Series(kr).round(0).to_string())
```
<!--output-->
```text
change in the liability for +1 bp ($ thousand)
0.25       0.0
1.00      -2.0
2.00      -4.0
3.00      -9.0
5.00     -19.0
7.00     -32.0
10.00   -111.0
20.00   -196.0
30.00   -373.0
```

**Step 2: three shocks.** Parallel (+1 pt), steepening (short rates −0.5 pt, long rates +1 pt) and flattening. We measure the change in the surplus of the matched portfolio of application 7.3.

```python
def dS_curve(w, ys):
    return (asset_value(w, ys) - b.A0 - (T.present_value(b.flows, ys) - b.L0)) / 1e6
for name, ys in (("parallel +1", y0 + 0.01), ("steepening", T.slope_shock(y0, -0.005, 0.01)),
                 ("flattening", T.slope_shock(y0, 0.01, -0.005))):
    print(f"{name:12s} change in the surplus = {dS_curve(w_match, ys):6.1f} ($M)")
```
<!--output-->
```text
parallel +1  change in the surplus =   -2.5 ($M)
steepening   change in the surplus =   -7.2 ($M)
flattening   change in the surplus =    4.2 ($M)
```

**Step 3: the worst movements of the history.** From `yield_curve.csv`, we calculate the changes in the curve over rolling 12-month periods, then revalue the balance sheet with the change that is **worst** for the surplus.

```python
C = b.curve
var12 = C[12:] - C[:-12]
losses = []
for v in var12:
    ys = T.annual_rates(np.maximum(b.c0 + v, 0.0))
    losses.append(dS_curve(w_match, ys))
i = int(np.argmin(losses))
print("worst 12-month change:", round(losses[i], 1), "($M); change in the 5-year rate:", round(100 * var12[i][4], 2), "pt")
```
<!--output-->
```text
worst 12-month change: -11.2 ($M); change in the 5-year rate: -1.28 pt
```

**What we see.** The steepening costs about three times more than the parallel shock: the asset (10 and 20 years) loses as much in both cases, but the liability falls less, because its near cash flows **gain** value when short rates fall. The worst 12-month movement is a **fall** in rates: the risk identified in 7.1.7.

```python hide
NUM("a4_kr30", -kr[30]); NUM("a4_kr10", -kr[10]); NUM("a4_steep", dS_curve(w_match, T.slope_shock(y0, -0.005, 0.01)))
NUM("a4_para", dS_curve(w_match, y0 + 0.01)); NUM("a4_worst", losses[i]); NUM("a4_worst5", 100 * var12[i][4])
```
<!--output-->
```text
NUM a4_kr30 372.71548620176316
NUM a4_kr10 110.6460590569973
NUM a4_steep -7.202248812294125
NUM a4_para -2.4546971838560103
NUM a4_worst -11.24689786761397
NUM a4_worst5 -1.279
```

Here, the 30-year node carries \$373,000 per basis point against \$111,000 for the 10-year node; the steepening costs \$7.2M against \$2.5M for the parallel shock; the worst 12-month movement costs \$11.2M (5-year rate: −1.28 points).

### Application 7.5 — The efficient frontier with five assets

*Sections 7.2.1 to 7.2.3 of the book.* **Goal**: estimate $\mu$ and $\Sigma$, draw the frontier, compare the minimum-variance and tangency portfolios, with and without short sales.

**Step 1: annualized parameters.**

```python
ASSETS = list(rets.columns)
mu, S = T.annual_stats(rets)
sd = np.sqrt(np.diag(S))
print(pd.DataFrame({"return (%)": 100 * mu, "volatility (%)": 100 * sd}, index=ASSETS).round(1).to_string())
```
<!--output-->
```text
             return (%)  volatility (%)
equities_A          5.6            18.7
equities_B          4.3            22.8
bonds               4.0             4.4
real_estate         5.7            13.2
commodities        -2.9            22.0
```

**Step 2: minimum variance, closed formula and optimization.** With no sign constraint, $w=\Sigma^{-1}\mathbf 1/(\mathbf 1^\top\Sigma^{-1}\mathbf 1)$. With the constraint that weights cannot be negative, we use the optimizer.

```python
ones = np.ones(5)
w_free = np.linalg.solve(S, ones); w_free /= w_free.sum()
w_pos = T.min_variance(S)
print(pd.DataFrame({"unconstrained": w_free, "no short sales": w_pos}, index=ASSETS).round(3).to_string())
print("volatility:", round(100 * T.portfolio_vol(w_free, S), 3), "%", round(100 * T.portfolio_vol(w_pos, S), 3), "%")
```
<!--output-->
```text
             unconstrained  no short sales
equities_A           0.019           0.019
equities_B           0.012           0.012
bonds                0.888           0.888
real_estate          0.062           0.062
commodities          0.019           0.019
volatility: 4.09 % 4.09 %
```

**Step 3: the frontier.** For 30 target returns, we look for the minimum-variance weights (no short sales); we draw the frontier with the assets.

```python
targets = np.linspace(w_pos @ mu, mu.max(), 30)
W = T.frontier(mu, S, targets)
vols = np.sqrt(np.einsum("ij,jk,ik->i", W, S, W))
fig, ax = plt.subplots(figsize=(6, 3.6))
ax.plot(100 * vols, 100 * targets); ax.scatter(100 * sd, 100 * mu, color="black")
for i, a in enumerate(ASSETS): ax.annotate(a, (100 * sd[i], 100 * mu[i]), fontsize=7)
ax.set_xlabel("standard deviation (%)"); ax.set_ylabel("return (%)")
plt.close(fig)                     # in a notebook: plt.show()
print("points on the frontier:", len(W), "; min. vol.", round(100 * vols[0], 2), "%; max. vol.", round(100 * vols[-1], 2), "%")
```
<!--output-->
```text
points on the frontier: 30 ; min. vol. 4.09 %; max. vol. 13.2 %
```

**Step 4: the tangency portfolio.** Highest Sharpe ratio for a risk-free rate of 1.5%, with and without short sales.

```python
w_t = T.tangency(mu, S, 0.015)
w_t_free = np.linalg.solve(S, mu - 0.015); w_t_free /= w_t_free.sum()
print(pd.DataFrame({"no short sales": w_t, "unconstrained": w_t_free}, index=ASSETS).round(3).to_string())
sh = lambda w: (w @ mu - 0.015) / T.portfolio_vol(w, S)
print("Sharpe:", round(sh(w_t), 3), "(no short sales),", round(sh(w_t_free), 3), "(unconstrained)")
```
<!--output-->
```text
             no short sales  unconstrained
equities_A            0.038          0.069
equities_B            0.000         -0.001
bonds                 0.840          0.880
real_estate           0.122          0.151
commodities           0.000         -0.099
Sharpe: 0.666 (no short sales), 0.734 (unconstrained)
```

**What we see.** With no sign constraint, the optimizer sells short the assets whose estimated return is low and uses leverage on those it finds attractive; the Sharpe ratio goes up, **on the history**, at the price of short positions (here in commodities) that many managers are not allowed to take. Forbidding short sales is a form of **regularization**.

```python hide
NUM("a5_vol_free", 100 * T.portfolio_vol(w_free, S)); NUM("a5_vol_pos", 100 * T.portfolio_vol(w_pos, S))
NUM("a5_wmin_free", 100 * w_free.min()); NUM("a5_wmax_free", 100 * w_free.max())
NUM("a5_sh_pos", sh(w_t)); NUM("a5_sh_free", sh(w_t_free)); NUM("a5_tfree_min", 100 * w_t_free.min()); NUM("a5_tfree_max", 100 * w_t_free.max())
```
<!--output-->
```text
NUM a5_vol_free 4.089868238088254
NUM a5_vol_pos 4.089868238090334
NUM a5_wmin_free 1.2054329219495883
NUM a5_wmax_free 88.8416590103852
NUM a5_sh_pos 0.6656596636347749
NUM a5_sh_free 0.7340739698341316
NUM a5_tfree_min -9.874386963228163
NUM a5_tfree_max 88.00048380101163
```

Here, the minimum variance is **the same** with or without the sign constraint (4.09% volatility), because all the weights of the closed formula are positive (1% to 89%). The unconstrained tangency portfolio has a Sharpe ratio of 0.73 against 0.67 without short sales, but its weights range from −10% to 88%.

### Application 7.6 — Risk contributions and risk parity

*Section 7.2.4 of the book.* **Goal**: calculate the Euler contributions, check that they add up, and find the risk parity portfolio with a simple algorithm.

**Step 1: contributions of an equally weighted portfolio.**

```python
we = np.full(5, 0.2)
def rc(w): return w * (S @ w) / np.sqrt(w @ S @ w)
r = rc(we)
print(pd.DataFrame({"contribution": r, "share (%)": 100 * r / r.sum()}, index=ASSETS).round(4).to_string())
print("sum =", round(r.sum(), 6), "; volatility =", round(T.portfolio_vol(we, S), 6))
```
<!--output-->
```text
             contribution  share (%)
equities_A         0.0305    26.1926
equities_B         0.0381    32.7021
bonds              0.0002     0.1310
real_estate        0.0186    15.9192
commodities        0.0292    25.0551
sum = 0.116558 ; volatility = 0.116558
```

**Step 2: risk parity by iterations.** We bring each contribution closer to the target $\sigma/n$ by multiplying the weights by $(\text{target}/\text{contribution})^{0.5}$, then normalize again.

```python
w = np.full(5, 0.2)
for it in range(2000):
    r = rc(w)
    if np.abs(r / r.sum() - 0.2).max() < 1e-8:          # contributions equal to within 1e-8: stop
        break
    w = w * (r.mean() / r) ** 0.5
    w /= w.sum()
print("iterations:", it, "; weights:", w.round(3))
print("contributions (%):", (100 * rc(w) / rc(w).sum()).round(2))
```
<!--output-->
```text
iterations: 18 ; weights: [0.087 0.073 0.623 0.128 0.089]
contributions (%): [20. 20. 20. 20. 20.]
```

**Step 3: comparison.** Return, volatility and Sharpe ratio of the three portfolios (equal weights, minimum variance, risk parity).

```python
w_min = T.min_variance(S)
tab = {name: [100 * (v @ mu), 100 * T.portfolio_vol(v, S), (v @ mu - 0.015) / T.portfolio_vol(v, S)] for name, v in
       (("equal", we), ("min. variance", w_min), ("parity", w))}
print(pd.DataFrame(tab, index=["return (%)", "volatility (%)", "Sharpe"]).T.round(2).to_string())
```
<!--output-->
```text
               return (%)  volatility (%)  Sharpe
equal                3.36           11.66    0.16
min. variance        4.03            4.09    0.62
parity               3.78            5.78    0.40
```

**What we see.** The risk parity portfolio is a compromise: more risk than minimum variance, far less than equal weights, and it uses no estimate of returns (only $\Sigma$): this is its main appeal.

```python hide
NUM("a6_wbonds", 100 * w[2]); NUM("a6_vol", 100 * T.portfolio_vol(w, S)); NUM("a6_it", it)
NUM("a6_eq_bonds", 100 * rc(we)[2] / rc(we).sum())
```
<!--output-->
```text
NUM a6_wbonds 62.29466908051376
NUM a6_vol 5.7800750893469734
NUM a6_it 18
NUM a6_eq_bonds 0.13104321161395846
```

Here, parity asks for 62% in bonds, for a volatility of 5.8%, reached in 18 iterations; in the equally weighted portfolio, bonds produce 0.1% of the risk.

### Application 7.7 — Estimation, instability, and shrinkage

*Section 7.2.6 of the book.* **Goal**: measure the uncertainty of the optimal weights by resampling, then the effect of shrinkage as the number of assets changes.

**Step 1: resampling by one-year blocks.** We draw 15 blocks of 250 days (with replacement), recalculate the tangency portfolio, and repeat 100 times.

```python
rng = np.random.default_rng(0)
blocks = [rets.iloc[s:s + 250] for s in range(0, len(rets) - 250, 250)]
W = []
for _ in range(100):
    sample = pd.concat([blocks[i] for i in rng.integers(0, len(blocks), len(blocks))])
    m_, S_ = T.annual_stats(sample)
    W.append(T.tangency(m_, S_, 0.015))
W = np.array(W)
print(pd.DataFrame({"mean": W.mean(axis=0), "std. dev.": W.std(axis=0), "min": W.min(axis=0), "max": W.max(axis=0)}, index=ASSETS).round(2).to_string())
```
<!--output-->
```text
             mean  std. dev.   min   max
equities_A   0.05       0.06  0.00  0.21
equities_B   0.02       0.03  0.00  0.12
bonds        0.81       0.12  0.36  1.00
real_estate  0.12       0.13  0.00  0.64
commodities  0.00       0.01  0.00  0.07
```

**Step 2: the same thing for minimum variance.**

```python
Wm = np.array([T.min_variance(T.annual_stats(pd.concat([blocks[i] for i in rng.integers(0, len(blocks), len(blocks))]))[1]) for _ in range(100)])
print("standard deviation of the weights (min. variance):", Wm.std(axis=0).round(3))
```
<!--output-->
```text
standard deviation of the weights (min. variance): [0.011 0.007 0.015 0.01  0.006]
```

**Step 3: shrinkage and the number of assets.** True volatility of the unconstrained minimum-variance portfolio, built on 120 observations, for $n$ simulated assets (factor model): sample covariance, shrunk covariance (Ledoit–Wolf), equal weights, and optimum.

```python
rows = {}
for n in (10, 30, 60, 100):
    rows[n] = 100 * T.shrinkage_experiment(n=n, T=120, reps=40, seed=1)
print(pd.DataFrame(rows, index=["sample", "Ledoit–Wolf", "equal weights", "optimum"]).T.round(2).to_string())
```
<!--output-->
```text
     sample  Ledoit–Wolf  equal weights  optimum
10     1.98         1.98           5.39     1.91
30     1.35         1.30           9.92     1.18
60     1.03         0.90          10.28     0.73
100    1.60         0.80          11.25     0.64
```

**What we see.** The weights of the tangency portfolio vary enormously from one resample to the next; those of minimum variance much less. When $n$ grows with $T=120$ fixed, the sample covariance gets worse (once $n$ reaches $T$, it is no longer even invertible) and shrinkage becomes very useful.

```python hide
NUM("a7_sd_tan_bonds", W[:, 2].std()); NUM("a7_sd_min_bonds", Wm[:, 2].std())
NUM("a7_lw10_e", rows[10][0]); NUM("a7_lw10_l", rows[10][1]); NUM("a7_lw100_e", rows[100][0]); NUM("a7_lw100_l", rows[100][1])
```
<!--output-->
```text
NUM a7_sd_tan_bonds 0.12041583574478183
NUM a7_sd_min_bonds 0.014603276669007847
NUM a7_lw10_e 1.9820608494856382
NUM a7_lw10_l 1.9832504071180737
NUM a7_lw100_e 1.602277654448308
NUM a7_lw100_l 0.8042975829687375
```

Here, the standard deviation of the weight of bonds is 0.12 for the tangency portfolio and 0.01 for minimum variance. At $n=10$, the sample covariance and the shrunk covariance are close (1.98% and 1.98%); at $n=100$, the gap is clear (1.60% against 0.80%).

### Application 7.8 — Surplus, VaR, and a ten-year simulation

*Section 7.3 of the book.* **Goal**: measure the risk of the surplus for several allocations, optimize under a risk budget, simulate the funding ratio, then test the effect of a correlation between rates and equities.

**Step 1: one-year scenarios.** Curve and markets drawn from the history; dollar gain of six instruments and change in the liability.

```python
dY, ann = T.annual_draws(b, 5000, 21)
X, dliab = T.instrument_pnl(b, dY, ann)
S0 = b.A0 - b.L0
w_match_v = T.weight_vector(w_match)
w_market = T.weight_vector({5: 0.40, "eq": 0.45, "re": 0.15})
print("amounts in $ million")
for name, w in (("matched", w_match_v), ("market", w_market)):
    dSs = X @ w - dliab
    v, e = T.var_es(dSs)
    print(f"{name:8s} sd {dSs.std()/1e6:6.1f}  VaR 99.5% {v/1e6:6.1f}  ES 99% {e/1e6:6.1f}  S0/VaR {S0/v:5.2f}")
```
<!--output-->
```text
amounts in $ million
matched  sd    2.0  VaR 99.5%    5.1  ES 99%    5.9  S0/VaR  8.94
market   sd   58.2  VaR 99.5%  134.1  ES 99%  138.6  S0/VaR  0.34
```

**Step 2: optimal allocation under a risk budget.** We look for the allocation with the largest expected gain among those whose surplus has a standard deviation of at most \$15M.

```python
w_opt = T.surplus_frontier(X, dliab, [15e6])[0]
d_opt = X @ w_opt - dliab
print({k: round(float(v), 2) for k, v in zip(T.INSTR_NAMES, w_opt)})
print(f"expected gain ${d_opt.mean() / 1e6:.1f}M; sd ${d_opt.std() / 1e6:.1f}M; VaR ${T.var_es(d_opt)[0] / 1e6:.1f}M")
```
<!--output-->
```text
{'5-year zero': 0.29, '10-year zero': 0.0, '20-year zero': 0.0, '30-year zero': 0.55, 'equities': 0.07, 'real estate': 0.09}
expected gain $5.0M; sd $15.0M; VaR $28.4M
```

**Step 3: funding ratio over ten years.** 1,000 paths, three allocations.

```python
w_market_d = {5: 0.40, "eq": 0.45, "re": 0.15}
w_opt_d = {k: v for k, v in zip(T.INSTR, w_opt) if v > 1e-6}
rows = {}
for name, w in (("market", w_market_d), ("matched", w_match), ("optimized", w_opt_d)):
    FR = T.simulate_alm(b, w, N=1000, years=10, seed=3)
    rows[name] = [np.median(FR[:, 10]), 100 * (FR.min(axis=1) < 1).mean()]
print(pd.DataFrame(rows, index=["median A/L at 10 years", "P(A/L < 1 ever) %"]).T.round(2).to_string())
```
<!--output-->
```text
           median A/L at 10 years  P(A/L < 1 ever) %
market                       1.43               46.0
matched                      1.14                0.2
optimized                    1.26                6.0
```

**Step 4: what if rates and equities were correlated?** The draws are independent. We impose a correlation $\rho$ between the change in the **level** of the curve (10-year rate) and the returns of equities and real estate, by reordering their scenarios (Gaussian copula), then recalculate the VaR of the "market" allocation.

```python
from scipy.stats import norm, rankdata
def with_correlation(rho, seed=0):
    rng = np.random.default_rng(seed)
    u = norm.ppf(rankdata(dY[:, 6]) / (len(dY) + 1))                 # ranks of the changes in the 10-year rate, on a normal scale
    z = rho * u + np.sqrt(1 - rho**2) * rng.normal(size=len(dY))
    target = np.argsort(np.argsort(z))                               # target rank of the equity returns
    ann2 = ann.copy()
    ann2[:, :2] = np.sort(ann[:, :2], axis=0)[target]
    ann2[:, 3] = np.sort(ann[:, 3])[target]
    return T.instrument_pnl(b, dY, ann2)
for rho in (-0.5, 0.0, 0.5):
    X2, dl2 = with_correlation(rho)
    print(f"correlation {rho:+.1f}: 99.5% VaR of the market portfolio = {T.var_es(X2 @ w_market - dl2)[0] / 1e6:6.1f} ($M)")
```
<!--output-->
```text
correlation -0.5: 99.5% VaR of the market portfolio =  110.0 ($M)
correlation +0.0: 99.5% VaR of the market portfolio =  144.8 ($M)
correlation +0.5: 99.5% VaR of the market portfolio =  166.5 ($M)
```

**What we see.** The "matched" allocation has a tiny surplus risk, the "market" allocation a risk far above the initial surplus. In step 4, the correlation between rates and equities changes the VaR: when it is **positive**, falls in rates (which inflate the liability) coincide with falls in equities, which piles the bad news on the liability on top of the bad news on the asset; when it is negative, they offset each other. The independence assumption of the book is therefore not neutral. (At $\rho=0$, we do not get back exactly the VaR of step 1: the reordering puts equities and real estate in the same order, and so removes the diversification between them.)

```python hide
v_a = T.var_es(X @ w_match_v - dliab)[0]; v_m = T.var_es(X @ w_market - dliab)[0]
NUM("a8_var_mat", v_a / 1e6); NUM("a8_var_mar", v_m / 1e6); NUM("a8_S0", S0 / 1e6)
NUM("a8_gain_opt", d_opt.mean() / 1e6); NUM("a8_var_opt", T.var_es(d_opt)[0] / 1e6)
vr = {rho: T.var_es(X2 @ w_market - dl2)[0] / 1e6 for rho in (-0.5, 0.5) for X2, dl2 in [with_correlation(rho)]}
NUM("a8_var_m05", vr[-0.5]); NUM("a8_var_p05", vr[0.5])
```
<!--output-->
```text
NUM a8_var_mat 5.149561246166238
NUM a8_var_mar 134.1491567818308
NUM a8_S0 46.02259525825697
NUM a8_gain_opt 4.970110434369783
NUM a8_var_opt 28.37760356984003
NUM a8_var_m05 110.00211015125527
NUM a8_var_p05 166.52259440792182
```

Here, the initial surplus is \$46M; the VaR of the matched allocation is \$5.1M, that of the market allocation \$134M. The allocation optimized at \$15M of risk has an expected gain of \$5.0M and a VaR of \$28M. With a correlation of −0.5, the "market" VaR is \$110M; with +0.5, it is \$167M.

## Exercises

### Exercise 7.1 ⭐ — Price and duration by hand (section 7.1.2 of the book)

A two-year bond with a face value of \$100 pays a coupon of \$5 a year. The rate is 4%. Calculate by hand its price, its Macaulay duration and its modified duration.

### Exercise 7.2 ⭐ — Change in the price: duration and convexity (section 7.1.2)

For the bond of exercise 7.1, calculate the convexity, then the relative change in the price for a 1 point rise in the rate: with duration alone, with duration and convexity, and exactly.

### Exercise 7.3 ⭐⭐ — Remarkable durations (sections 7.1.2 and 7.1.3)

(a) Show that the Macaulay duration of a zero-coupon bond of maturity $m$ is $m$. (b) Show that that of a perpetuity with annual coupon $c$, at the rate $y$, is $(1+y)/y$. (c) What is it at 2%? What do you conclude for a liability with a very long duration?

### Exercise 7.4 ⭐⭐ — The dollar duration gap (section 7.1.4)

An insurer has an asset of \$110M and a liability of \$100M, with a modified duration of 8 years. (a) What modified duration must the asset have for the surplus to be insensitive to a parallel shift in rates? (b) If the durations are made equal (8 and 8), by how much does the surplus change for a 1 point rise? For a 1 point fall?

### Exercise 7.5 ⭐⭐ — Redington's conditions in numbers (section 7.1.4)

The liability is a single payment of \$1,000 in 5 years; the curve is flat at 5%. We cover it with zero-coupon bonds of maturities 3 and 7 years. (a) What values should be invested in each to match the present value **and** the duration? (b) Check the convexity condition. (c) Calculate the change in the surplus after a shift in the rate of +2 points and of −2 points. Interpret.

### Exercise 7.6 ⭐ — Return and risk of a portfolio (section 7.2.1)

Two assets: $\mu=(8\%,4\%)$, $\sigma=(25\%,8\%)$, correlation 0.3. For the 40%/60% portfolio, calculate the expected return and the standard deviation. What would the standard deviation be with a correlation of 1?

### Exercise 7.7 ⭐⭐ — Minimum variance with two assets (section 7.2.2)

With the numbers of exercise 7.6: (a) calculate the minimum-variance weight of the risky asset with the book's formula. (b) From what correlation does this weight become negative? (c) For $\rho=0.5$, what is the minimum-variance portfolio with and without short sales, and what are the volatilities?

### Exercise 7.8 ⭐⭐ — Risk contributions by hand (section 7.2.4)

Three assets with volatilities 10%, 20%, and 30%, and correlations $\rho_{12}=0.5$, $\rho_{13}=0.2$, $\rho_{23}=0.1$, are held at 50%, 30%, and 20%. Calculate the volatility of the portfolio and the contribution of each asset; check that the contributions add up to the volatility.

### Exercise 7.9 ⭐⭐⭐ — The tangency portfolio (section 7.2.3)

(a) Show, by maximizing the Sharpe ratio, that the tangency portfolio with no sign constraint is proportional to $\Sigma^{-1}(\mu-r_f\mathbf 1)$. (b) Check it numerically on the five assets (risk-free rate of 1.5%) by comparing with the result of the optimizer with `long_only=False`.

### Exercise 7.10 ⭐⭐ — How many years to tell two assets apart? (section 7.2.6)

Two assets have the same volatility of 15% and a correlation of 0.5. Their expected returns differ by 3 points. How many years of observation are needed for this difference to exceed two standard errors? Compare with the length of the chapter's history, and check by simulation the probability of estimating the right sign with 16 years.

### Exercise 7.11 ⭐⭐⭐ — Precision of a 99.5% VaR (section 7.3.3)

For the "Mixed" allocation (80% matched, 14% equities, 6% real estate), estimate the 99.5% VaR of the surplus with $N=500$, 2,000, and 8,000 scenarios, repeating each estimate with 8 seeds. Calculate the standard deviation of the estimates and comment on how it decreases with $N$.

### Exercise 7.12 ⭐⭐ — A bank's repricing schedule (sections 7.1.5 and 7.1.6)

Take again the book's schedule (assets of \$200M, \$150M, \$400M, and \$250M; liabilities of \$430M, \$250M, \$170M, and \$100M; shares of the year left 0.875, 0.375, 0, 0). (a) Calculate the change in net interest income for −1 point and +1 point. (b) What additional amount of variable-rate assets (band "under 3 months") cancels the sensitivity to a parallel shift? (c) What is the effect, for this bank, of a steepening (short rates +0.5 points, long rates +1.5 points, the band "3 to 12 months" at +1 point)?

## Solutions

### Solution 7.1

Cash flows: 5 at $t=1$, 105 at $t=2$. Present values: $5/1.04=4.8077$ and $105/1.04^2=97.0784$, so **$P$ = \$101.8861**. Macaulay duration: $(1\times4.8077+2\times97.0784)/101.8861=198.9645/101.8861\approx$ **1.953 years**. Modified duration: $1.953/1.04\approx$ **1.878**.

```python
f = np.array([5.0, 105.0]); t = np.array([1, 2]); pv = f / 1.04 ** t
P = pv.sum(); D = (t * pv).sum() / P
print(round(P, 4), round(D, 4), round(D / 1.04, 4))
```
<!--output-->
```text
101.8861 1.9528 1.8777
```

### Solution 7.2

Convexity:
$$C=\frac{\sum_t t(t+1)\,\mathrm{PV}_t}{(1+y)^2P}=\frac{2\times4.8077+6\times97.0784}{1.0816\times101.8861}\approx5.373 .$$
For $\Delta y=+0.01$:

- **duration alone**: −1.878 × 0.01 = −1.878%;
- **with convexity**: −1.878% + ½ × 5.373 × 0.0001 = −1.851%;
- **exact**: at 5%, the price is $5/1.05+105/1.05^2=100$ dollars, and $100/101.8861-1=$ **−1.851%**.

At two years, convexity is enough to recover the exact result to within a thousandth of a point.

```python
D_mod = D / 1.04
C = (t * (t + 1) * pv).sum() / (1.04 ** 2 * P)
exact = (f / 1.05 ** t).sum() / P - 1
print(round(C, 3), round(-D_mod * 0.01, 5), round(-D_mod * 0.01 + 0.5 * C * 0.01**2, 5), round(exact, 5))
```
<!--output-->
```text
5.373 -0.01878 -0.01851 -0.01851
```

### Solution 7.3

(a) A single cash flow $F$ at date $m$: with $v=1/(1+y)$, $D=m\,Fv^m/(Fv^m)=m$. (b) $P=c\sum_{t\ge1} v^t=c/y$ and $\sum_{t\ge1} t\,v^t=v/(1-v)^2=(1+y)/y^2$. Hence
$$D=\frac{c\,(1+y)/y^2}{c/y}=\frac{1+y}{y}.$$
(c) At 2%: $1.02/0.02=$ **51 years**. A commitment with no fixed term (life annuity, whole life contract) can have a very long duration when rates are low: for the perpetuity, a 1 point fall (from 2% to 1%) **doubles** the value, and a 1 point rise takes away a third of it. This is what makes life insurers so sensitive to interest rate risk.

```python
y = 0.02
t = np.arange(1, 5000)
pv = 1 / (1 + y) ** t
print(round((t * pv).sum() / pv.sum(), 3), round((1 + y) / y, 3))
```
<!--output-->
```text
51.0 51.0
```

### Solution 7.4

(a) $D_A=D_L\times L/A=8\times100/110=$ **7.27 years**. (b) With $D_A=D_L=8$: $\Delta A\approx-8\times110\times0.01=-8.8$ and $\Delta L\approx-8\times100\times0.01=-8.0$ (in millions of dollars), so $\Delta S\approx$ **−\$0.8M** for +1 point, and **+\$0.8M** for −1 point (to first order). Equal durations leave a sensitivity of \$0.8M per point, or 10% of the sensitivity of the liability.

```python
A, L, D = 110.0, 100.0, 8.0
print(round(D * L / A, 3), round(-D * A * 0.01 + D * L * 0.01, 3))
```
<!--output-->
```text
7.273 -0.8
```

### Solution 7.5

(a) Present value of the liability: $1{,}000/1.05^5=783.53$ dollars. Modified duration of the liability: $5/1.05=4.762$. The modified duration of a zero-coupon bond of maturity $m$ is $m/1.05$. With values $x_3$ and $x_7$, we need
$$x_3+x_7=783.53,\qquad \frac{3x_3+7x_7}{1.05}=4.762\times783.53,$$
hence $3x_3+7x_7=3{,}917.6$. With $x_3=783.53-x_7$: $2{,}350.6+4x_7=3{,}917.6$, so $x_7=391.76$ and $x_3=391.76$: **half and half**.

(b) The convexity of a zero-coupon bond of maturity $m$ is $m(m+1)/1.05^2$: 10.884 and 50.794 for 3 and 7 years, an average of 30.839 with equal weights; for the liability, $5\times6/1.05^2=27.211$. The asset is **more convex**: condition (iii) is satisfied.

(c) The asset is worth
$$x_3\left(\frac{1.05}{1.05+\Delta y}\right)^3+x_7\left(\frac{1.05}{1.05+\Delta y}\right)^7$$
and the liability $1{,}000/(1.05+\Delta y)^5$ (see the code). The surplus **increases** in both directions (+\$0.51 for +2 points and +\$0.64 for −2 points, on a liability of \$784): exactly what Redington promises.

```python
y, dy = 0.05, 0.02
L0 = 1000 / (1 + y) ** 5
x3 = x7 = L0 / 2
for d_ in (-dy, dy):
    A1 = x3 * ((1 + y) / (1 + y + d_)) ** 3 + x7 * ((1 + y) / (1 + y + d_)) ** 7
    L1 = 1000 / (1 + y + d_) ** 5
    print(f"Δy = {d_:+.2f}: ΔS = {A1 - L1:+.3f} dollars")
```
<!--output-->
```text
Δy = -0.02: ΔS = +0.638 dollars
Δy = +0.02: ΔS = +0.508 dollars
```

```python hide
def _dS5(d_):
    return x3 * ((1 + y) / (1 + y + d_)) ** 3 + x7 * ((1 + y) / (1 + y + d_)) ** 7 - 1000 / (1 + y + d_) ** 5
NUM("c5_dp", _dS5(dy)); NUM("c5_dm", _dS5(-dy))
```
<!--output-->
```text
NUM c5_dp 0.5077345015737365
NUM c5_dm 0.6381422430247312
```

### Solution 7.6

Expected return: 0.4 × 8 + 0.6 × 4 = **5.6%**. Variance:
$$0.4^2\times0.0625+0.6^2\times0.0064+2\times0.4\times0.6\times0.3\times0.25\times0.08=0.01+0.002304+0.00288=0.015184,$$
a standard deviation of **12.32%**. With $\rho=1$: 0.4 × 25 + 0.6 × 8 = **14.8%**: diversification removes 2.5 points of volatility.

```python
w = np.array([0.4, 0.6]); s = np.array([0.25, 0.08])
for rho in (0.3, 1.0):
    Sg = np.array([[s[0]**2, rho * s[0] * s[1]], [rho * s[0] * s[1], s[1]**2]])
    print(rho, round(100 * np.sqrt(w @ Sg @ w), 2))
```
<!--output-->
```text
0.3 12.32
1.0 14.8
```

### Solution 7.7

(a) The formula gives
$$w^\star=\frac{\sigma_2^2-\rho\sigma_1\sigma_2}{\sigma_1^2+\sigma_2^2-2\rho\sigma_1\sigma_2}=\frac{0.0064-0.006}{0.0625+0.0064-0.012}=\frac{0.0004}{0.0569},$$
or about **0.7%**. (b) The numerator is zero for $\rho=\sigma_2/\sigma_1=0.08/0.25=$ **0.32**; beyond that, $w^\star<0$. (c) For $\rho=0.5$: numerator $0.0064-0.01=-0.0036$; denominator $0.0625+0.0064-0.02=0.0489$; $w^\star=$ **−7.4%** (a short sale of the risky asset). With this position, the volatility is 7.83%, against 8% for 100% in the second asset (the solution without short sales). Short selling gains 0.17 points of volatility here.

```python
s1, s2 = 0.25, 0.08
for rho in (0.3, 0.32, 0.5):
    w = (s2**2 - rho * s1 * s2) / (s1**2 + s2**2 - 2 * rho * s1 * s2)
    v = np.sqrt(w**2 * s1**2 + (1 - w)**2 * s2**2 + 2 * w * (1 - w) * rho * s1 * s2)
    print(rho, round(w, 4), round(100 * v, 3))
```
<!--output-->
```text
0.3 0.007 7.998
0.32 0.0 8.0
0.5 -0.0736 7.833
```

### Solution 7.8

Covariances: $\sigma_{12}=0.5\times0.1\times0.2=0.01$; $\sigma_{13}=0.2\times0.1\times0.3=0.006$; $\sigma_{23}=0.1\times0.2\times0.3=0.006$; variances 0.01, 0.04, 0.09. Hence $\Sigma w=(0.0092,\ 0.0182,\ 0.0228)$. Variance:
$$0.5\times0.0092+0.3\times0.0182+0.2\times0.0228=0.01462,$$
a standard deviation of **12.09%**. Contributions $w_i(\Sigma w)_i/\sigma$: 0.0046/0.1209 = **3.80 points**, 0.00546/0.1209 = **4.52 points**, 0.00456/0.1209 = **3.77 points**; they add up to 12.09 points. Shares: 31.5%, 37.3%, 31.2%. The contributions are almost equal although the weights are not (50, 30, 20%): this portfolio is close to risk parity.

```python
sg = np.array([0.1, 0.2, 0.3]); R = np.array([[1, .5, .2], [.5, 1, .1], [.2, .1, 1]])
Sg = R * np.outer(sg, sg); w = np.array([0.5, 0.3, 0.2])
vol = np.sqrt(w @ Sg @ w); rcs = w * (Sg @ w) / vol
print(round(100 * vol, 3), (100 * rcs).round(3), round(100 * rcs.sum(), 3), (100 * rcs / rcs.sum()).round(1))
```
<!--output-->
```text
12.091 [3.804 4.516 3.771] 12.091 [31.5 37.3 31.2]
```

### Solution 7.9

(a) We maximize $f(w)=(w^\top m)/\sqrt{w^\top\Sigma w}$ with $m=\mu-r_f\mathbf 1$ (the ratio does not change when $w$ is multiplied by a positive number: the constraint that the weights add up to 1 is imposed again afterward). The gradient vanishes when
$$\frac{m}{w^\top m}=\frac{\Sigma w}{w^\top\Sigma w},$$
that is, $\Sigma w=\lambda m$ with $\lambda=(w^\top\Sigma w)/(w^\top m)$. Hence $w\propto\Sigma^{-1}m$, normalized to add up to 1. (b) The code compares the two calculations; the unconstrained optimizer recovers the weights of the formula (to numerical tolerance).

```python
mu, S = T.annual_stats(rets)
w_f = np.linalg.solve(S, mu - 0.015); w_f /= w_f.sum()
w_o = T.tangency(mu, S, 0.015, long_only=False)
print(w_f.round(3)); print(w_o.round(3)); print("largest gap:", float(np.abs(w_f - w_o).max()))
```
<!--output-->
```text
[ 0.069 -0.001  0.88   0.151 -0.099]
[ 0.069 -0.001  0.88   0.151 -0.099]
largest gap: 1.0728843480301009e-08
```

### Solution 7.10

The standard deviation of the difference between the two annual returns is $\sigma_d=\sigma\sqrt{2(1-\rho)}=0.15\times\sqrt{2\times0.5}=$ **15%**. The standard error of the mean difference over $T$ years is $\sigma_d/\sqrt T$. The 3 point difference exceeds two standard errors when $3\%\ge2\times15\%/\sqrt T$, that is, $\sqrt T\ge10$ and **$T\ge100$ years**. With 16 years, the standard error is 15/4 = 3.75 points: the 3 point difference is **smaller than one standard error**. The estimated difference follows a normal distribution with mean 3 and standard deviation 3.75, so the probability of estimating the right sign is $\Phi(3/3.75)=\Phi(0.8)\approx$ **79%**: we are wrong one time in five.

```python
rng = np.random.default_rng(0)
sim = rng.normal(0.03, 0.15 / np.sqrt(16), 200000)
print(round((sim > 0).mean(), 3), round(0.15 / 4, 4))
```
<!--output-->
```text
0.787 0.0375
```

### Solution 7.11

The 99.5% VaR rests on the tail of the sample (0.5% of the scenarios: 2.5 observations for $N=500$, 40 for $N=8{,}000$). The standard deviation of the estimates decreases roughly like $1/\sqrt N$, that is, **slowly**: multiplying $N$ by 16 (from 500 to 8,000) divides the standard deviation by about 4 (eight repetitions do not let us say it more precisely). The code below measures it (the exact values depend on the seeds).

```python
w_mix = T.weight_vector({k: 0.8 * v for k, v in w_match.items()} | {"eq": 0.14, "re": 0.06})
rows = {}
for N in (500, 2000, 8000):
    v = []
    for seed in range(8):
        dY_, ann_ = T.annual_draws(b, N, 100 + seed)
        X_, dl_ = T.instrument_pnl(b, dY_, ann_)
        v.append(T.var_es(X_ @ w_mix - dl_)[0] / 1e6)
    rows[N] = [np.mean(v), np.std(v)]
print(pd.DataFrame(rows, index=["mean VaR ($M)", "std. dev. ($M)"]).T.round(2).to_string())
```
<!--output-->
```text
      mean VaR ($M)  std. dev. ($M)
500           38.87            3.65
2000          39.81            1.74
8000          40.33            0.59
```

```python hide
NUM("c11_sd500", rows[500][1]); NUM("c11_sd8000", rows[8000][1]); NUM("c11_mean", rows[8000][0])
```
<!--output-->
```text
NUM c11_sd500 3.648015907662526
NUM c11_sd8000 0.5910276766725339
NUM c11_mean 40.32813856170351
```

Result: the standard deviation of the estimate goes from \$3.65M ($N=500$) to \$0.59M ($N=8{,}000$), for a VaR of about \$40M.

### Solution 7.12

(a) $\Delta\text{NII}=\sum_i\text{gap}_i\times\text{share}_i\times\Delta y$. For +1 point, $(-230\times0.875-100\times0.375)\times0.01=-2.39$: a loss of **\$2.39M**; for −1 point, a gain of **\$2.39M**.

(b) A variable-rate asset of amount $x$ in the band "under 3 months" adds $x\times0.875\times0.01$: to cancel −2.39, we need $x=2.3875/(0.875\times0.01)=272.9$, or **\$272.9M**. (In practice, an interest rate swap is used rather than an asset on the balance sheet.)

(c) Shocks by band: +0.5 points (under 3 months), +1 point (3 to 12 months):
$$\Delta\text{NII}=-230\times0.875\times0.005-100\times0.375\times0.01=-1.006-0.375=-1.38,$$
a loss of **\$1.38M**. Long rates (+1.5 points) do not affect the year's income (they concern bands that do not reprice within the year), but they would affect the economic value.

```python
gap = np.array([200 - 430, 150 - 250, 400 - 170, 250 - 100]); share = np.array([0.875, 0.375, 0, 0])
print(round((gap * share).sum() * 0.01, 4), round(-(gap * share).sum() * 0.01 / (0.875 * 0.01), 1))
shock = np.array([0.005, 0.01, 0.015, 0.015])
print(round((gap * share * shock).sum(), 4))
```
<!--output-->
```text
-2.3875 272.9
-1.3812
```
