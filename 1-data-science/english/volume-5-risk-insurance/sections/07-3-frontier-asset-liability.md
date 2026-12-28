## 7.3 From the efficient frontier to asset-liability management

The two previous sections ignored each other: the first treated the asset as a way to **match** a liability, the second chose assets **without a liability**. An insurance manager has to do both at once: the criterion is not the risk of the asset, it is the risk of the **surplus**. This section goes back to portfolio theory with the right object, then measures the risk of the surplus with a VaR and an expected shortfall, and finally simulates it over ten years.

```python hide
b = T.BalanceSheet(surplus=0.10)
w_match = b.zero_weights()
dY, ann = T.annual_draws(b, 5000, 21)
X, dliab = T.instrument_pnl(b, dY, ann)
S0 = b.A0 - b.L0
NUM("S0_M", S0 / 1e6); NUM("n_scen", len(dY))
strat = {"Market": {5: 0.40, "eq": 0.45, "re": 0.15},
         "Matched": w_match,
         "Mixed": {k: 0.8 * v for k, v in w_match.items()} | {"eq": 0.14, "re": 0.06}}
```
<!--output-->
```text
NUM S0_M 46.02259525825697
NUM n_scen 5000
```

### 7.3.1 The surplus as the object to optimize

Over one year, the change in the surplus of an allocation $w$ is
$$\Delta S=\underbrace{A_0\,w^\top r}_{\text{gain on the asset}}-\underbrace{\Delta L}_{\text{change in the liability (and benefits)}},$$
where $r$ is the vector of the returns of the instruments. Its variance splits into three terms:
$$\operatorname{Var}(\Delta S)=A_0^2\,w^\top\Sigma_r\,w\;-\;2A_0\,w^\top\operatorname{Cov}(r,\Delta L)\;+\;\operatorname{Var}(\Delta L).$$
The first term is the risk of the asset alone (Markowitz's). The second is the **hedging term**: it rewards assets that move **like the liability**. The third does not depend on $w$. Minimizing the risk of the surplus therefore means **regressing the liability on the assets**: the best portfolio is the one that **replicates** the liability, not the one that minimizes the variance of the asset.

> 💡 **Intuition.** For a family that has to pay a fixed rent in five years, the least risky investment is not the one that is most stable from year to year: it is the one that will be worth exactly the rent in five years. Risk is measured **relative to the debt**, not in absolute terms.

To check this, we draw 5,000 one-year scenarios (yield curve and markets drawn from the history, see below), and for each scenario we calculate the dollar gain of six instruments (zero-coupon bonds of maturities 5, 10, 20, and 30 years, equities, real estate) and the change in the liability, **with full revaluation**. Let us compare two criteria:

- **Markowitz without a liability**: the minimum-variance portfolio of the **assets**;
- **replication**: the minimum-variance portfolio of the **surplus**.

```python hide-code
from scipy.optimize import minimize
Cx = np.cov(X.T) / 1e12
res_mk = minimize(lambda w: w @ Cx @ w, np.full(6, 1 / 6), constraints=[{"type": "eq", "fun": lambda w: w.sum() - 1}],
                  bounds=[(0, 1)] * 6, method="SLSQP", options={"ftol": 1e-16})
w_mk = res_mk.x
w_rep = T.surplus_min_variance(X, dliab)
tab = {}
for name, w in (("min. variance of the asset", w_mk), ("replication of the liability", w_rep)):
    dS = X @ w - dliab
    tab[name] = list((100 * w).round(0).astype(int)) + [round(dS.std() / 1e6, 1)]
print("weights (%), then standard deviation of the annual change in the surplus ($ million)")
print(pd.DataFrame(tab, index=T.INSTR_NAMES + ["std. dev. of the surplus"]).to_string(float_format=lambda x: f"{x:g}"))
```
<!--output-->
```text
weights (%), then standard deviation of the annual change in the surplus ($ million)
                          min. variance of the asset  replication of the liability
5-year zero                                       99                            48
10-year zero                                       0                            14
20-year zero                                       0                             0
30-year zero                                       0                            38
equities                                           1                             0
real estate                                        1                             0
std. dev. of the surplus                        22.2                           0.4
```

```python hide
NUM("sd_mk", (X @ w_mk - dliab).std() / 1e6); NUM("sd_rep", (X @ w_rep - dliab).std() / 1e6)
NUM("sd_liab", dliab.std() / 1e6)
NUM("w_mk_z5", 100 * w_mk[0]); NUM("w_rep_z5", 100 * w_rep[0]); NUM("w_rep_z10", 100 * w_rep[1]); NUM("w_rep_z30", 100 * w_rep[3])
NUM("w_rep_risky", 100 * (w_rep[4] + w_rep[5]))
```
<!--output-->
```text
NUM sd_mk 22.24321548367511
NUM sd_rep 0.4200616799472272
NUM sd_liab 30.94542997774432
NUM w_mk_z5 98.6125162111943
NUM w_rep_z5 47.827796486785346
NUM w_rep_z10 14.330419319574442
NUM w_rep_z30 37.818072975317506
NUM w_rep_risky 0.02371121832234738
```

The minimum-variance portfolio **of the asset** is almost entirely in the 5-year zero-coupon bond (99%), the least volatile asset; it leaves a surplus whose annual standard deviation is **\$22.2M**, or 72% of the risk of the liability itself (\$30.9M): it barely hedges it. The **replication** portfolio uses maturities of 5, 10, and 30 years (48%, 14%, and 38%) and no risky asset (0%); the standard deviation of the surplus falls to **\$0.4M**, about 53 times less. The best asset for this liability is not the least risky asset: it is the one that **looks like it**.

```python hide
NUM("sd_ratio", (X @ w_mk - dliab).std() / (X @ w_rep - dliab).std())
NUM("ratio_mk_liab", 100 * (X @ w_mk - dliab).std() / dliab.std())
```
<!--output-->
```text
NUM sd_ratio 52.95226045486832
NUM ratio_mk_liab 71.8788380050697
```

### 7.3.2 Optimizing under a risk constraint

No manager settles for replication alone: a replication portfolio earns little, and there are good reasons to take some risk to increase the expected gain. The problem becomes that of section 7.2, with the surplus in place of the portfolio:
$$\max_{w}\;\mathbb{E}[\Delta S]\quad\text{subject to}\quad \sum_j w_j=1,\; w_j\ge0,\;\;\sigma(\Delta S)\le\sigma_{\text{budget}}.$$
We sweep through the **risk budget** $\sigma_{\text{budget}}$ (the annual standard deviation of the surplus that management accepts) and read off the allocation that earns the most.

```python hide-code
bud = np.array([2, 5, 10, 20, 40, 80]) * 1e6
Wfront = T.surplus_frontier(X, dliab, bud)
tab = {}
for sb, w in zip(bud, Wfront):
    dS = X @ w - dliab
    tab[f"${sb/1e6:.0f}M"] = list((100 * w).round(0).astype(int)) + [round(dS.mean() / 1e6, 1)]
print("allocation (%) and expected gain of the surplus by risk budget (annual standard deviation of the surplus)")
print(pd.DataFrame(tab, index=T.INSTR_NAMES + ["expected gain ($M)"]).to_string(float_format=lambda x: f"{x:g}"))
```
<!--output-->
```text
allocation (%) and expected gain of the surplus by risk budget (annual standard deviation of the surplus)
                    $2M  $5M  $10M  $20M  $40M  $80M
5-year zero          56   49    39    19     0     0
10-year zero          0    0     0     0     0     0
20-year zero          0    0     0     0     0     0
30-year zero         42   45    50    59    54    12
equities              1    2     4     9    16    24
real estate           1    3     6    13    31    65
expected gain ($M)  1.7  2.5   3.7   6.2  10.6    16
```

```python hide
gains = [(X @ w - dliab).mean() / 1e6 for w in Wfront]
NUM("gain_2", gains[0]); NUM("gain_10", gains[2]); NUM("gain_40", gains[4]); NUM("gain_80", gains[5])
NUM("risky_10_pct", 100 * (Wfront[2][4] + Wfront[2][5]))
NUM("risky_80_pct", 100 * (Wfront[5][4] + Wfront[5][5]))
```
<!--output-->
```text
NUM gain_2 1.7157182791349535
NUM gain_10 3.7236071707487657
NUM gain_40 10.560725460418782
NUM gain_80 16.02227501989792
NUM risky_10_pct 10.64231843368498
NUM risky_80_pct 88.18717031210659
```

Read from left to right, the table is a **risk dial**. At a standard deviation of \$2M, we are close to replication (expected gain of \$1.7M). At \$10M, the share of risky assets is 11%; at \$80M, it is 88%, for an expected gain of \$16M. **The expected gain grows much more slowly than the risk**: multiplying the risk by 40 (from \$2M to \$80M) multiplies the gain only by 9. And this gain is a **historical gain**: the expectations come from the same draws as the risk, with all the reservations of section 7.2.6.

```python hide
NUM("gain_ratio", gains[5] / gains[0])
sds = np.array([(X @ w - dliab).std() / 1e6 for w in Wfront]); mus = np.array(gains)
Cxr = np.cov(X.T) / 1e12
wm_s = {"Market": T.weight_vector(strat["Market"]), "Matched": T.weight_vector(strat["Matched"]), "Mixed": T.weight_vector(strat["Mixed"]),
        "Markowitz, no liability": w_mk}
fig, ax = plt.subplots(figsize=(6.8, 4.0))
bgrid = np.linspace(1, 90, 25) * 1e6
Wg = T.surplus_frontier(X, dliab, bgrid)
ax.plot([(X @ w - dliab).std() / 1e6 for w in Wg], [(X @ w - dliab).mean() / 1e6 for w in Wg], color=BLUE, label="surplus frontier")
for (name, w), col in zip(wm_s.items(), (ORANGE, AQUA, VIOLET, RED)):
    d_ = X @ w - dliab
    ax.scatter(d_.std() / 1e6, d_.mean() / 1e6, color=col, s=36, zorder=3)
    ax.annotate(name, (d_.std() / 1e6, d_.mean() / 1e6), xytext=(6, -3), textcoords="offset points", fontsize=8)
ax.set_xlabel("annual standard deviation of the change in the surplus ($ million)"); ax.set_ylabel("expected gain of the surplus ($ million)")
ax.set_xlim(0, 105)
style.save(fig, "ch07-surplus-frontier.png")
```
<!--output-->
```text
NUM gain_ratio 9.338523238195128
figure: ch07-surplus-frontier.png
```

![Surplus frontier: expected gain of the surplus (in millions of dollars) against its annual standard deviation, for the allocation with the largest gain at a given risk budget (curve), and for four reference allocations (dots). The four reference allocations are **below** the frontier: for the same risk, an optimized allocation earns more. "Markowitz, no liability" is the furthest away: it takes surplus risk for a negative expected gain.](figures/ch07-surplus-frontier.png)

> ⚠️ **Pitfall: a frontier that depends on the liability model.** Everything above assumes that the liability is known: fixed benefits, frozen mortality. If the benefits depend on interest rates (minimum rate guarantee, lapses), the liability contains **options** and the best asset changes. The result of an asset-liability optimization is never better than the liability model it rests on.

### 7.3.3 VaR and expected shortfall of the surplus

Management does not look at the standard deviation; it looks at **extreme losses**: how far would the surplus fall in a "1 in 200" year? The answers are the one-year 99.5% VaR (the quantile of the loss, which is the idea behind the capital requirement of the Solvency II regime, section 4.2) and the expected shortfall (the average loss in the tail, section 3.1). We calculate them on the one-year scenarios:

```python hide-code
KEY = {"Market": "mar", "Matched": "mat", "Mixed": "mix", "Optimized ($10M)": "opt", "Markowitz, no liability": "mk"}
pf = {"Market": wm_s["Market"], "Matched": wm_s["Matched"], "Mixed": wm_s["Mixed"], "Optimized ($10M)": Wfront[2],
      "Markowitz, no liability": w_mk}
rows = {}
for name, w in pf.items():
    dS = X @ w - dliab
    v, e = T.var_es(dS)
    rows[name] = [round(dS.mean() / 1e6, 1), round(dS.std() / 1e6, 1), round(v / 1e6, 1), round(e / 1e6, 1),
                  round(S0 / v, 2)]
print("change in the surplus over one year ($ million)")
print(pd.DataFrame(rows, index=["expected gain", "std. dev.", "VaR 99.5%", "ES 99%",
                                "initial surplus / VaR"]).T.to_string(float_format=lambda x: f"{x:g}"))
```
<!--output-->
```text
change in the surplus over one year ($ million)
                         expected gain  std. dev.  VaR 99.5%  ES 99%  initial surplus / VaR
Market                             9.5       58.2      134.1   138.6                   0.34
Matched                            0.4          2        5.1     5.9                   8.94
Mixed                              3.7       18.2       40.8    42.1                   1.13
Optimized ($10M)                   3.7         10       18.5    19.1                   2.49
Markowitz, no liability           -0.8       22.2       62.6    66.6                   0.74
```

```python hide
for name, w in pf.items():
    dS = X @ w - dliab; v, e = T.var_es(dS); k = KEY[name]
    NUM("var_" + k, v / 1e6); NUM("es_" + k, e / 1e6); NUM("cov_" + k, S0 / v); NUM("p_neg_" + k, 100 * ((dS + S0) < 0).mean())
```
<!--output-->
```text
NUM var_mar 134.1491567818308
NUM es_mar 138.57008182863942
NUM cov_mar 0.3430703282995982
NUM p_neg_mar 17.36
NUM var_mat 5.149561246166238
NUM es_mat 5.858566366294979
NUM cov_mat 8.937187666720154
NUM p_neg_mat 0.0
NUM var_mix 40.809950530820274
NUM es_mix 42.072182975024475
NUM cov_mix 1.1277297487410585
NUM p_neg_mix 0.13999999999999999
NUM var_opt 18.499473855705833
NUM es_opt 19.137203432171088
NUM cov_opt 2.4877786047986503
NUM p_neg_opt 0.0
NUM var_mk 62.57615094648593
NUM es_mk 66.58164103694848
NUM cov_mk 0.7354654219243162
NUM p_neg_mk 3.0
```

The same balance sheet, with the same initial surplus of \$46M, gives opposite diagnoses:

- with the "Market" allocation (45% equities, 15% real estate, 40% 5-year bonds), the 99.5% loss is **\$134M**, or 2.9 times the surplus: such an insurer **does not cover** its capital requirement in the sense of Solvency II, on this toy model (surplus / VaR = 0.34);
- with the "Matched" allocation, it is **\$5.1M** (surplus / VaR = 8.9);
- with the "Mixed" allocation (80% matched, 20% risky assets), it is \$41M (covered 1.1 times);
- the "Markowitz, no liability" portfolio, which minimizes the risk of the asset, has a 99.5% loss of \$63M for a **negative** expected gain (−\$0.8M): it is 12 times riskier than the "Matched" allocation, even though it is the least risky **of the assets**.

```python hide
NUM("cov_inv_mar", 1 / (S0 / T.var_es(X @ pf["Market"] - dliab)[0]))
NUM("gain_mk", (X @ pf["Markowitz, no liability"] - dliab).mean() / 1e6)
NUM("var_ratio_mk", T.var_es(X @ pf["Markowitz, no liability"] - dliab)[0] / T.var_es(X @ pf["Matched"] - dliab)[0])
```
<!--output-->
```text
NUM cov_inv_mar 2.9148542369036208
NUM gain_mk -0.8348007625472512
NUM var_ratio_mk 12.151744188511755
```

At 99.5%, a VaR estimated on 5,000 draws rests on a **tail of 25 observations**: it is uncertain. There are two distinct sources of uncertainty: the **sampling error** (we could have drawn other scenarios from the same history), which shrinks when we draw more; and the **history error** (we have observed only 119 monthly changes in rates), which does not. We measure them by **resampling** (the *bootstrap*).

```python hide-code
import copy
rng_b = np.random.default_rng(5)
wmix = pf["Mixed"]
dS_mix = X @ wmix - dliab
bs = [T.var_es(dS_mix[rng_b.integers(0, len(dS_mix), len(dS_mix))])[0] / 1e6 for _ in range(300)]
lo, hi = np.percentile(bs, [2.5, 97.5])
bs2 = []
for r_ in range(200):
    b2 = copy.copy(b); b2.dC = b.dC[rng_b.integers(0, len(b.dC), len(b.dC))]
    dY2, ann2 = T.annual_draws(b2, 2000, 1000 + r_)
    X2, dl2 = T.instrument_pnl(b2, dY2, ann2)
    bs2.append(T.var_es(X2 @ wmix - dl2)[0] / 1e6)
lo2, hi2 = np.percentile(bs2, [2.5, 97.5])
print(f"99.5% VaR of the Mixed allocation: ${T.var_es(dS_mix)[0]/1e6:.1f}M")
print(f"95% interval, sampling error alone       : [{lo:.1f}, {hi:.1f}]")
print(f"95% interval, history of rates resampled : [{lo2:.1f}, {hi2:.1f}]")
```
<!--output-->
```text
99.5% VaR of the Mixed allocation: $40.8M
95% interval, sampling error alone       : [39.0, 42.3]
95% interval, history of rates resampled : [34.8, 46.8]
```

```python hide
NUM("var_mix_lo", lo); NUM("var_mix_hi", hi); NUM("var_mix_lo2", lo2); NUM("var_mix_hi2", hi2)
```
<!--output-->
```text
NUM var_mix_lo 39.014770999564675
NUM var_mix_hi 42.32436470195427
NUM var_mix_lo2 34.78396059254116
NUM var_mix_hi2 46.79178291894242
```

The sampling error alone gives a narrow interval (from \$39M to \$42M for an estimate of \$41M). But if we also resample the **history of rates**, the interval widens to between \$35M and \$47M: the second source of uncertainty dominates. And neither of these intervals measures the **model error** (rates and equities independent, fixed liability). At 99.5%, **never present a VaR without its uncertainty**.

```python hide
fig, axs = plt.subplots(1, 3, figsize=(9.6, 3.3), sharex=True)
for ax, name, col in zip(axs, ("Market", "Mixed", "Matched"), (ORANGE, VIOLET, AQUA)):
    d_ = (X @ pf[name] - dliab) / 1e6
    ax.hist(d_, bins=60, color=col, alpha=0.8)
    v, e = T.var_es(X @ pf[name] - dliab)
    ax.axvline(-v / 1e6, color=INK2, lw=1.2, ls="--"); ax.axvline(-S0 / 1e6, color=RED, lw=1.2)
    ax.set_title(name, fontsize=10); ax.set_xlabel("change in the surplus ($ million)")
axs[0].set_ylabel("scenarios")
axs[2].text(-S0 / 1e6, axs[2].get_ylim()[1] * 0.92, "− initial surplus ", color=RED, fontsize=7, ha="right")
style.save(fig, "ch07-surplus-var.png")
```
<!--output-->
```text
figure: ch07-surplus-var.png
```

![Distribution of the annual change in the surplus (5,000 scenarios) for three allocations. Dashed line: minus the 99.5% VaR; red line: minus the initial surplus, which any larger loss wipes out. Left ("Market"), the tail goes beyond the surplus; right ("Matched"), the distribution is narrow around zero.](figures/ch07-surplus-var.png)

> 📐 **Why the VaR of the surplus is not the VaR of the asset.** The VaR of the asset says how much we can lose on the investments. That of the surplus says how much we can lose **of our room for maneuver**: a rise in rates that costs the bond portfolio \$20M is not a risk if it lightens the liability by \$20M. Regulatory frameworks (chapter 4) reason on the surplus, not on the asset.

### 7.3.4 A ten-year simulation

One-year risk does not say what happens in the long run: the liability gets paid, rates drift, markets have cycles. So we simulate ten years: each year, the yield curve evolves (twelve monthly changes drawn from the history, with rates kept from going negative), the assets earn an annual return drawn from the history, the benefit of the year is paid out of the assets, and the remaining liability is **revalued** on the new curve. We follow the **funding ratio** $A_k/L_k$: it falls below 1 when the asset is no longer enough to cover the liability.

```python hide-code
alm = {}
for name, w in {"Market": strat["Market"], "Matched": strat["Matched"], "Mixed": strat["Mixed"]}.items():
    alm[name] = T.simulate_alm(b, w, N=2000, years=10, seed=11)
rows = {}
for name, FR in alm.items():
    rows[name] = [round(np.median(FR[:, 10]), 2), round(np.quantile(FR[:, 10], 0.05), 2),
                  round(100 * (FR[:, 10] < 1).mean(), 1), round(100 * (FR.min(axis=1) < 1).mean(), 1)]
print(pd.DataFrame(rows, index=["median A/L at 10 years", "5th percentile", "P(A/L < 1 at 10 years) %", "P(A/L < 1 ever) %"]).T.to_string(float_format=lambda x: f"{x:g}"))
```
<!--output-->
```text
         median A/L at 10 years  5th percentile  P(A/L < 1 at 10 years) %  P(A/L < 1 ever) %
Market                     1.38            0.65                      21.8               48.4
Matched                    1.14            1.07                       0.2                0.2
Mixed                      1.24            0.98                       6.6                 14
```

```python hide
for name, FR in alm.items():
    K_ = KEY[name]
    NUM("med_" + K_, np.median(FR[:, 10])); NUM("q05_" + K_, np.quantile(FR[:, 10], 0.05))
    NUM("pend_" + K_, 100 * (FR[:, 10] < 1).mean()); NUM("pever_" + K_, 100 * (FR.min(axis=1) < 1).mean())
```
<!--output-->
```text
NUM med_mar 1.3818214774806274
NUM q05_mar 0.6501620710381487
NUM pend_mar 21.8
NUM pever_mar 48.449999999999996
NUM med_mat 1.1428602620319577
NUM q05_mat 1.0706587331224326
NUM pend_mat 0.25
NUM pever_mat 0.25
NUM med_mix 1.243340036494016
NUM q05_mix 0.9766938092546391
NUM pend_mix 6.65
NUM pever_mix 14.000000000000002
```

Results for an initial funding ratio of 1.10 ("ever" means at the end of at least one of the ten years):

- the "Market" allocation has the **best median** (1.38) and the worst tail: in 48% of the paths, the funding ratio falls below 1 at least once, and in 22% it is below 1 at ten years;
- the "Matched" allocation has a lower median (1.14) but **almost no risk** (P(A/L < 1 ever) = 0.2%);
- the "Mixed" allocation lies in between: median 1.24, a 14% probability of ever falling below 1.

```python hide
NUM("fund_init", b.A0 / b.L0)
fig, axs = plt.subplots(1, 3, figsize=(9.8, 3.4), sharey=True)
for ax, (name, FR), col in zip(axs, alm.items(), (ORANGE, AQUA, VIOLET)):
    yr = np.arange(11)
    q = np.quantile(FR, [0.05, 0.25, 0.5, 0.75, 0.95], axis=0)
    ax.fill_between(yr, q[0], q[4], color=col, alpha=0.18); ax.fill_between(yr, q[1], q[3], color=col, alpha=0.30)
    ax.plot(yr, q[2], color=col); ax.axhline(1, color=RED, lw=1.0)
    ax.set_title(name, fontsize=10); ax.set_xlabel("year")
axs[0].set_ylabel("funding ratio A / L"); axs[0].set_ylim(0.4, 2.6)
for ax in axs:
    ax.set_xticks(range(0, 11, 2))
style.save(fig, "ch07-alm-ten-years.png")
```
<!--output-->
```text
NUM fund_init 1.1
figure: ch07-alm-ten-years.png
```

![Funding ratio (asset / liability) over ten years, 2,000 simulated paths, for three allocations: median (line), interquartile range (dark band), and 5–95% interval (light band). The red line is the funding threshold of 1.](figures/ch07-alm-ten-years.png)

Finally, **the initial surplus is an insurance policy**. We rerun the simulation of the "Mixed" allocation with an initial surplus of 5%, 10%, and 20% of the liability:

```python hide-code
rows, pever = {}, {}
for s_ in (0.05, 0.10, 0.20):
    bb = T.BalanceSheet(surplus=s_)
    wmix = {k: 0.8 * v for k, v in bb.zero_weights().items()} | {"eq": 0.14, "re": 0.06}
    FR = T.simulate_alm(bb, wmix, N=2000, years=10, seed=11)
    rows[f"{100*s_:.0f}%"] = [round(100 * (FR.min(axis=1) < 1).mean(), 1), round(np.median(FR[:, 10]), 2)]
    pever[s_] = 100 * (FR.min(axis=1) < 1).mean()
print(pd.DataFrame(rows, index=["P(A/L < 1 ever) %", "median A/L at 10 years"]).T.to_string(float_format=lambda x: f"{x:g}"))
```
<!--output-->
```text
     P(A/L < 1 ever) %  median A/L at 10 years
5%                  34                    1.16
10%                 14                    1.24
20%                1.8                    1.41
```

```python hide
for s_, p_ in pever.items():
    NUM(f"pever_s{int(100*s_)}", p_)
```
<!--output-->
```text
NUM pever_s5 33.95
NUM pever_s10 14.000000000000002
NUM pever_s20 1.8499999999999999
```

The probability of ever falling below 1 drops from 34% (initial surplus of 5%) to 1.8% (20%): **capital is the last line of defense when asset-liability management has not covered everything**, which is the spirit of the capital requirements of chapter 4.

### 7.3.5 What the model cannot do

We must be as precise about the limits as about the results. The numbers in this section depend on assumptions that are **all open to challenge**:

- **Rates and equities are independent** in the data (they were simulated separately). In reality they are correlated, and this correlation can change sign from one period to another: it changes the VaR of the surplus, in one direction or the other.
- **The scenarios are drawn from a history of 10 years for rates and 16 years for markets.** Resampling creates no event that is not already in the history. The cycle of months 60 to 120 (a rise in rates, then a fall, of about 2 points each) is the largest movement in the dataset; a larger one surely exists (section 3.2).
- **The liability is fixed.** No lapses (which depend on rates), no rate guarantees, no improvement in longevity, no expenses. These ingredients put **options** into the liability, and make durations calculated on fixed cash flows wrong.
- **No credit risk and no credit spread**: the bonds are default-free zero-coupon bonds.
- **No transaction costs and no dynamic rebalancing**: the portfolios are rebalanced once a year, free of charge.
- **Expected returns are historical** and therefore noisy (section 7.2.6).
- **VaR is a convention**: a threshold at 99.5% over one year, with wide uncertainty intervals (section 7.3.3).

A real ALM model is calibrated on generated economic scenarios (correlated models of rates, equities, and inflation), validated independently (section 3.4) and reviewed every year. The aim of this chapter was not to provide one, but to make clear **why** they are built the way they are.

> ✅ **Key takeaways.** (1) The criterion is the risk of the **surplus**, not that of the asset: the minimum-variance portfolio of the asset can be a very bad one for the surplus. (2) The best asset for a liability is the one that **replicates** it; risk is then added like a dial, and the expected gain grows much more slowly than the risk. (3) The VaR and ES of the surplus measure the loss of room for maneuver; their estimate at 99.5% is uncertain. (4) Over ten years, the initial surplus and matching protect; the "Market" allocation has the best median and the worst tail. (5) All these conclusions depend on model assumptions (independence, fixed liability, short history) that must be written down and challenged.

> 📒 **Practice.** Workbook, chapter 7: application 7.8 and exercise 7.11.
