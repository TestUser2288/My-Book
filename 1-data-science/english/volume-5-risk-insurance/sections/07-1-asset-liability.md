## 7.1 Asset-liability management

A life insurer collects premiums today and pays out sums in ten, twenty or forty years; a retail bank takes deposits that can leave tomorrow and lends for years. In both cases, **time** is the product, and the **interest rate** is the price of time. This section teaches you to measure, with a single number (duration), how much the value of a promise and the value of an investment change when rates move, then to build the liability of a whole portfolio from life tables.

### 7.1.1 The balance sheet as two schedules

A simplified balance sheet sets three lines against each other: the **asset** $A$ (what we own: bonds, real estate, equities, loans), the **liability** $L$ (what we owe: reserves for future benefits, deposits) and the **own funds**, or **surplus** $S=A-L$. The surplus is the cushion that absorbs bad surprises; it is what the regulator watches (chapter 4).

What makes the job delicate is that $A$ and $L$ are not amounts but **schedules**: payments at dates $t=1,2,3,\dots$ Their value today is their **present value**, calculated with the yield curve. When the curve shifts, $A$ and $L$ change in value, **by different amounts** if their schedules differ. Two complementary readings coexist:

- the **economic value**: $S=A-L$, the present value of the assets minus the present value of the liabilities, which answers "what would the company be worth if it were wound up under today's conditions?";
- **current earnings**: a bank's interest margin, or an insurer's investment income, which answers "how much are we earning this year?".

The two can tell opposite stories: a rise in rates reduces the market value of a bond portfolio (economic value falls) and later increases its reinvestment income (earnings rise).

| | Life insurance | Retail bank |
|---|---|---|
| **Liability** | death and annuity benefits, **long** | demand and term deposits, **short** |
| **Asset** | bonds, real estate, equities | loans, **longer** than the liability |
| **Main interest rate risk** | a **fall** in rates: the liability (longer) gains more value than the asset | a **rise** in rates: the cost of deposits goes up faster than the yield on loans |

> 💡 **Intuition.** Picture two buckets of water hanging from ropes of different lengths. If the wind (the interest rate) sets them swinging, the longer one swings more. Asset-liability management means adjusting the ropes so that **the two buckets swing together**.

### 7.1.2 Present value, duration, and convexity

A security that pays the cash flows $F_1, F_2, \dots, F_n$ at dates $1, 2, \dots, n$ (in years) is worth, at a single rate $y$ (annual compounding):

$$P(y)=\sum_{t=1}^{n}\frac{F_t}{(1+y)^t}.$$

**An example worked by hand.** A three-year bond with a face value of \$100 and a coupon of \$4 a year, when the rate is 3%:

| Date $t$ | Cash flow $F_t$ | Factor $1.03^{-t}$ | Present value | $t$ × present value |
|---|---|---|---|---|
| 1 | 4 | 0.9709 | 3.883 | 3.883 |
| 2 | 4 | 0.9426 | 3.770 | 7.541 |
| 3 | 104 | 0.9151 | 95.175 | 285.524 |
| **Total** | | | **102.829** | **296.948** |

The price is \$102.829. The **Macaulay duration** is the average date of the cash flows, weighted by their present value: $D_{\text{Mac}}=296.948/102.829\approx2.888$ years. The intermediate coupons pull it below the three years of the maturity.

> 📐 **Proof: what duration measures.** We differentiate the price with respect to the rate:
> $$\frac{dP}{dy}=-\sum_{t}\frac{t\,F_t}{(1+y)^{t+1}}=-\frac{1}{1+y}\sum_t t\,\mathrm{PV}_t=-\frac{D_{\text{Mac}}}{1+y}\,P .$$
> We call $D_{\text{mod}}=D_{\text{Mac}}/(1+y)$ the **modified duration**. Hence $dP/P=-D_{\text{mod}}\,dy$: the modified duration is the **relative change in the price for a 1 point rise in the rate, up to the sign** (in percent per point). A second derivative gives
> $$\frac{d^2P}{dy^2}=\sum_t\frac{t(t+1)F_t}{(1+y)^{t+2}},$$
> and the **convexity** $C$ is this second derivative divided by the price:
> $$C=\frac{1}{P}\frac{d^2P}{dy^2}=\frac{1}{P(1+y)^2}\sum_t t(t+1)\,\mathrm{PV}_t .$$
> The second-order Taylor expansion reads
> $$\frac{\Delta P}{P}\;\approx\;-D_{\text{mod}}\,\Delta y+\tfrac12\,C\,\Delta y^2 .$$

For our bond: $D_{\text{mod}}=2.888/1.03\approx2.804$ and $C\approx10.75$. If the rate rises by 1 point (from 3% to 4%), duration alone predicts a change of −2.804%, and convexity adds $\frac12\times10.75\times0.01^2\approx+0.054\%$, for a total of −2.750%. The **exact** price at 4% is \$100.000 (the coupon equals the rate: the bond is worth its face value), hence a fall of \$2.829, or −2.751%. The two-term approximation is good; the one-term approximation **overstates** the fall by about 0.05 points (convexity, being positive, cushions it).

```python hide
f = np.array([4.0, 4.0, 104.0]); y = np.full(3, 0.03)
P = T.present_value(f, y); NUM("price_ex", P)
assert abs(P - 102.829) < 0.001
assert abs(T.macaulay_duration(f, y) - 2.888) < 0.001 and abs(T.modified_duration(f, y) - 2.804) < 0.001
NUM("conv_ex", T.convexity(f, y))
P4 = T.present_value(f, np.full(3, 0.04)); NUM("price_4", P4)
NUM("exact_change_pct", 100 * (1 - P4 / P))
NUM("approx1_pct", 100 * T.modified_duration(f, y) * 0.01)
NUM("approx2_pct", 100 * (T.modified_duration(f, y) * 0.01 - 0.5 * T.convexity(f, y) * 0.01**2))
# figure: price as a function of the rate, tangent (duration) and parabola (duration + convexity)
ys = np.linspace(0.0, 0.08, 161)
exact = np.array([T.present_value(f, np.full(3, v)) for v in ys])
dm, cv = T.modified_duration(f, y), T.convexity(f, y)
tang = P * (1 - dm * (ys - 0.03))
para = P * (1 - dm * (ys - 0.03) + 0.5 * cv * (ys - 0.03) ** 2)
fig, ax = plt.subplots(figsize=(6.4, 3.6))
ax.plot(100 * ys, exact, color=BLUE, label="exact price")
ax.plot(100 * ys, tang, color=ORANGE, lw=1.4, ls="--", label="tangent (duration)")
ax.plot(100 * ys, para, color=AQUA, lw=1.4, ls=":", label="with convexity")
ax.scatter([3], [P], color=INK2, zorder=3)
ax.set_xlabel("rate (%)"); ax.set_ylabel("price ($)")
ax.legend(loc="upper right")
style.save(fig, "ch07-price-rate.png")
```
<!--output-->
```text
NUM price_ex 102.82861135489468
NUM conv_ex 10.74779257226283
NUM price_4 99.99999999999999
NUM exact_change_pct 2.7508018611009377
NUM approx1_pct 2.803689285135251
NUM approx2_pct 2.749950322273937
figure: ch07-price-rate.png
```

![Price of a three-year bond (4% coupon) as a function of the rate. The curve is **convex**: the tangent at 3% (duration) underestimates the price whether the rate falls or rises, and the parabola (duration plus convexity) follows the curve closely.](figures/ch07-price-rate.png)

Three things to remember. **The modified duration of a zero-coupon bond of maturity $m$ is $m/(1+y)$**: there is a single cash flow, so the average date is $m$. **The longer the schedule, the larger the duration.** **Convexity is always positive** when the cash flows are positive: for the same duration, a more spread-out schedule is more convex, and therefore does better when rates move a lot in either direction.

> ⚠️ **Pitfall: duration is a slope, not a guarantee.** It describes a **small**, **parallel** shift of the curve. For a 3 point shock, or a curve that changes shape, the cash flows must be **revalued** on the new curve (full revaluation), which is what the rest of the chapter does.

> 📒 **Practice.** Workbook, chapter 7: application 7.1 (price, duration, and convexity of a bond), exercises 7.1 to 7.3.

### 7.1.3 The liability of a life insurance portfolio

A **death benefit** contract promises to pay a sum if the insured dies during the term of the contract (**term insurance**) or at any time (**whole life insurance**). The insurer's liability is therefore a **random** schedule, whose **expected value** we calculate: at date $t$, the expected cash flow of a contract is the sum insured multiplied by the probability of dying between $t-1$ and $t$.

For an insured aged $x$ today, let $q_x$ be the probability of dying within the year at age $x$, and ${}_tp_x=\prod_{j=0}^{t-1}(1-q_{x+j})$ the probability of surviving $t$ years. The expected cash flow at the end of year $t$ is
$$F_t=\text{sum insured}\times {}_{t-1}p_x\times q_{x+t-1},$$
as long as the contract is in force. (Life tables, survival probabilities and calculations on the length of life are the subject of chapter 5.)

The table of $q_x$ is calculated from the deaths and exposures of the population, by sex and age, added up over 2015–2019 (mortality depends on age and year, and a single year would be too noisy at the oldest ages). The insured do not die like the population: we **measure** the gap with the ratio of observed deaths to expected deaths (*actual to expected*, A/E) on the portfolio's history. Here it is 0.783: the insured die about 78% as often as the population (insured people are selected, and so in better health). This ratio is applied to the table to project the benefits (the programmed truth is 0.75; the measurement in this chapter is approximate, see section 5.1 for a finer version).

We keep the contracts in force on January 1, 2020: those whose insured did not die in 2015–2019 and whose term has not expired, that is, 16,908 contracts out of 20,000.

```python hide
c_, R_, regimes_, portfolio, mo_ = T.load()
table, last_curve = b.qtab, b.c0
```

```python
flows, n = T.liability_flows(portfolio, table, b.ae)   # expected benefits per year, t = 1 … 45
rates = T.annual_rates(last_curve)                     # zero-coupon rates at maturities 1 … 45
L0 = T.present_value(flows, rates)                     # present value of the liability
print(f"{n} contracts; ${L0 / 1e6:.1f}M")
```
<!--output-->
```text
16908 contracts; $460.2M
```

The first line builds the schedule from the contracts and the table, the second interpolates the yield curve of the last month (flat beyond 30 years), the third discounts. The total nominal benefits come to \$716M; their present value is **\$460.2M**. In value, then, the liability is **much smaller** than the sum of the payments: money paid in twenty years is worth less than money paid tomorrow.

```python hide
NUM("ae", b.ae); NUM("ae_pc", 100 * b.ae)
NUM("total_flow_M", b.flows.sum() / 1e6)
NUM("L0_M", b.L0 / 1e6)
NUM("D_mac", T.macaulay_duration(b.flows, b.y0)); NUM("D_mod", b.DL)
NUM("conv_L", T.convexity(b.flows, b.y0))
NUM("t_max_flow", int(np.argmax(b.flows)) + 1)
NUM("flow1_M", b.flows[0] / 1e6); NUM("flow20_M", b.flows[19] / 1e6); NUM("flow45_M", b.flows[44] / 1e6)
fig, ax = plt.subplots(figsize=(6.6, 3.5))
t = np.arange(1, len(b.flows) + 1)
ax.bar(t, b.flows / 1e6, color=BLUE, alpha=0.35, width=0.8, label="expected benefits")
ax.bar(t, b.flows * T.discount_factors(b.y0) / 1e6, color=BLUE, width=0.8, label="their present value")
ax.set_xlabel("year t"); ax.set_ylabel("$ million")
ax.legend(loc="upper right")
style.save(fig, "ch07-liability-flows.png")
```
<!--output-->
```text
NUM ae 0.7834922632458028
NUM ae_pc 78.34922632458029
NUM total_flow_M 716.4335313800798
NUM L0_M 460.2259525825695
NUM D_mac 16.571561446201635
NUM D_mod 16.17581223089837
NUM conv_L 408.0790725874187
NUM t_max_flow 5
NUM flow1_M 18.186631014024492
NUM flow20_M 15.72371255830962
NUM flow45_M 8.624199803247565
figure: ch07-liability-flows.png
```

![Expected death benefits of the portfolio by year (light bars) and their present value on the yield curve of the last month (dark bars). The schedule stretches over 45 years, with a tail of whole life contracts.](figures/ch07-liability-flows.png)

For this schedule, the Macaulay duration is **16.6 years**, the modified duration 16.2 and the convexity 408. For this insurer, a 1 point fall in all rates therefore inflates the liability by about 16% (plus a little convexity), on the order of \$85M: this is **the** risk of this portfolio.

```python hide
NUM("dL_m1_M", (T.present_value(b.flows, b.y0 - 0.01) - b.L0) / 1e6)
NUM("dL_p1_M", (T.present_value(b.flows, b.y0 + 0.01) - b.L0) / 1e6)
```
<!--output-->
```text
NUM dL_m1_M 84.90014532206321
NUM dL_p1_M -65.94775662024956
```

> ⚠️ **What this liability leaves out.** No future improvement in mortality (the 2015–2019 table is frozen, whereas progress in longevity would delay or reduce actual deaths), no **lapses** (a policyholder who cancels makes the cash flow disappear), no management expenses, no profit sharing, no options hidden in the contracts (interest rate guarantees). Each of these simplifications **changes the duration**. The full calculations belong to life actuarial science (chapter 5) and, on the regulatory side, to the *best estimate* (section 4.2).

> 📒 **Practice.** Workbook, chapter 7: application 7.2 (building the liability of a life portfolio), exercise 7.3.

### 7.1.4 The duration gap and immunization

Suppose the mutual insurer invests its assets in bonds. How long must the bond portfolio be for the surplus not to move when rates move?

For a parallel shift $\Delta y$ of the curve, $\Delta A\approx-D_A\,A\,\Delta y$ and $\Delta L\approx-D_L\,L\,\Delta y$, so
$$\Delta S=\Delta A-\Delta L\approx-\big(D_A\,A-D_L\,L\big)\,\Delta y .$$
The quantity $D_A\,A-D_L\,L$ is the **dollar duration gap** (the sensitivity of the surplus to the level of rates). To cancel it, we need
$$D_A=D_L\times\frac{L}{A}.$$

> ⚠️ **The trap of naive matching.** Many beginners make **the durations** equal ($D_A=D_L$) and believe the risk is gone. It is gone only if $A=L$. When the asset is worth 10% more than the liability, the same duration gives the asset a **dollar** sensitivity that is 10% larger. We need $D_A=D_L\times L/A$, here 14.71 years instead of 16.18.

To see this, let us compare four portfolios of zero-coupon bonds, all of value $A_0$: (a) a portfolio of maturity 5 years; (b) a portfolio of maturities 10 and 20 years with the same duration as the liability (**naive** matching); (c) the same one, with duration $D_L\times L/A$ (**dollar** matching); and (d) a **barbell** of maturities 5 and 30 years, with the same duration as (c). The table gives the change in the surplus, in millions of dollars, after a parallel shift $\Delta y$ of the rates, with **full revaluation** (every cash flow is discounted again).

```python hide-code
y0 = b.y0
w_naive = b.zero_weights(target_duration=b.DL)
w_match = b.zero_weights()
d5, d30 = T.duration_zero(5, y0[4]), T.duration_zero(30, y0[29])
w30 = (b.matched_duration() - d5) / (d30 - d5)
w_barb = {5: 1 - w30, 30: w30}
def asset_value(w, ys):
    return sum(b.A0 * wk * (1 + ys[m - 1]) ** (-m) / (1 + y0[m - 1]) ** (-m) for m, wk in w.items())
def dS(w, dy):
    ys = y0 + dy
    return (asset_value(w, ys) - b.A0 - (T.present_value(b.flows, ys) - b.L0)) / 1e6
strat_z = {"(a) 5 years": {5: 1.0}, "(b) naive": w_naive, "(c) dollar": w_match, "(d) barbell": w_barb}
rows = {}
for dy in (-0.03, -0.01, 0.01, 0.03):
    rows[f"{100*dy:+.0f} pt"] = [round(dS(w, dy), 1) for w in strat_z.values()]
print(pd.DataFrame(rows, index=strat_z.keys()).T.to_string())
```
<!--output-->
```text
       (a) 5 years  (b) naive  (c) dollar  (d) barbell
-3 pt       -261.9      -12.8       -48.3         -1.2
-1 pt        -59.5        5.1        -3.6          0.0
+1 pt         41.9       -8.9        -2.5          0.1
+3 pt         91.4      -29.9       -15.6          0.8
```

```python hide
NUM("DA_target", b.matched_duration())
NUM("w20_match", w_match[20]); NUM("w30_barb", w30)
for k, w in strat_z.items():
    for dy in (-0.01, 0.01):
        NUM(f"dS_{k[1]}_{'m' if dy < 0 else 'p'}1", dS(w, dy))
NUM("dS_a_p3", dS(strat_z["(a) 5 years"], 0.03)); NUM("dS_a_m3", dS(strat_z["(a) 5 years"], -0.03))
NUM("dS_d_m3", dS(w_barb, -0.03)); NUM("dS_d_p3", dS(w_barb, 0.03))
NUM("dS_c_m3", dS(w_match, -0.03)); NUM("dS_c_p3", dS(w_match, 0.03))
conv = lambda w: sum(wk * m * (m + 1) / (1 + y0[m - 1]) ** 2 for m, wk in w.items())
NUM("conv_c", conv(w_match)); NUM("conv_d", conv(w_barb))
NUM("conv_c_adj", conv(w_match) * b.A0 / b.L0); NUM("conv_d_adj", conv(w_barb) * b.A0 / b.L0)
```
<!--output-->
```text
NUM DA_target 14.705283846271243
NUM w20_match 0.5065750782328956
NUM w30_barb 0.40258952096062023
NUM dS_a_m1 -59.45274921597612
NUM dS_a_p1 41.94797934972614
NUM dS_b_m1 5.09714882227844
NUM dS_b_p1 -8.861178755150915
NUM dS_c_m1 -3.5732211960722804
NUM dS_c_p1 -2.4546971838560103
NUM dS_d_m1 0.039298157275259496
NUM dS_d_p1 0.08627521427822113
NUM dS_a_p3 91.43940057928997
NUM dS_a_m3 -261.87698781017764
NUM dS_d_m3 -1.2112423181503416
NUM dS_d_p3 0.7530510789011121
NUM dS_c_m3 -48.31053162424678
NUM dS_c_p3 -15.62115986602658
NUM conv_c 254.41886644709993
NUM conv_d 373.8392190312863
NUM conv_c_adj 279.86075309180995
NUM conv_d_adj 411.2231409344149
```

Reading the table. Portfolio (a), too short, **loses** \$262M of surplus if rates fall by 3 points: it is not sensitive enough to keep up with the liability, which swells. **Naive** matching (b) does better, but it leaves a first-order exposure: the same duration on an asset larger than the liability creates a sensitivity **to rising rates** (−\$8.9M for +1 point, +\$5.1M for −1 point). **Dollar** matching (c) reduces this residue, but what is left is **negative in both directions** (−\$48.3M at −3 points, −\$15.6M at +3 points): this is a lack of **convexity**. Only the **barbell** (d) is almost insensitive in both directions (−\$1.2M at −3 points, +\$0.8M at +3 points).

```python hide
NUM("dS_a_m3_abs", abs(dS(strat_z["(a) 5 years"], -0.03)))
NUM("dS_b_p1_abs", abs(dS(w_naive, 0.01)))
NUM("dS_b_m1", dS(w_naive, -0.01))
NUM("dS_c_m3_abs", abs(dS(w_match, -0.03)))
NUM("dS_c_p3_abs", abs(dS(w_match, 0.03)))
shocks = np.linspace(-0.03, 0.03, 61)
fig, ax = plt.subplots(figsize=(6.6, 3.7))
for (k, w), col in zip(strat_z.items(), (MUTED, ORANGE, BLUE, AQUA)):
    ax.plot(100 * shocks, [dS(w, d) for d in shocks], color=col, label=k)
ax.axhline(0, color=INK2, lw=0.8)
ax.set_xlabel("parallel shift of the curve (percentage points)"); ax.set_ylabel("change in the surplus ($ million)")
ax.legend(loc="lower right", ncol=2)
style.save(fig, "ch07-surplus-shocks.png")
```
<!--output-->
```text
NUM dS_a_m3_abs 261.87698781017764
NUM dS_b_p1_abs 8.861178755150915
NUM dS_b_m1 5.09714882227844
NUM dS_c_m3_abs 48.31053162424678
NUM dS_c_p3_abs 15.62115986602658
figure: ch07-surplus-shocks.png
```

![Change in the surplus (in millions of dollars) after a parallel shift of the yield curve, for four ways of investing the asset. The 5-year portfolio follows badly; naive matching is not enough; dollar matching leaves a lack of convexity (negative in both directions); the barbell, more convex than the liability, stays close to zero.](figures/ch07-surplus-shocks.png)

> 📐 **Redington's conditions (1952).** A balance sheet is **immunized** against small parallel shifts of the rates if: (i) the present value of the asset equals that of the liability (or exceeds it), (ii) the **dollar sensitivities** are equal ($D_A\,A=D_L\,L$), and (iii) the **dollar convexity of the asset exceeds that of the liability** ($C_A\,A\ge C_L\,L$). Indeed, to second order,
> $$\Delta S\approx-\big(D_AA-D_LL\big)\Delta y+\tfrac12\big(C_AA-C_LL\big)\Delta y^2 ,$$
> and under (ii) the first term vanishes; under (iii), the second is positive: the surplus **can only increase**, whatever the direction of the (small) shock. Here, the convexity of the liability is 408, relative to $L$. On the same base, that of the asset is $C_A\,A/L$: 280 for portfolio (c), concentrated on maturities 10 and 20 years, which violates (iii); 411 for the barbell (d), at maturities 5 and 30 years, which satisfies it. **The maturities of the asset must bracket those of the liability.**

This condition is **local** and **parallel**: Redington's immunization is the seat belt, not the parachute.

> ✅ **Key takeaways.** (1) The sensitivity of the surplus is $D_A\,A-D_L\,L$: making the durations equal is not enough if $A\neq L$. (2) To avoid the risk of losses in both directions, the asset must be **more convex** than the liability (barbell). (3) This protects only against **parallel** shifts of the curve, which the next subsections put to the test.

> 📒 **Practice.** Workbook, chapter 7: application 7.3 (matching the asset to the liability), exercises 7.4 and 7.5.

### 7.1.5 When the curve does not shift in parallel

A real curve **shifts** (level), **tilts** (gap between short and long rates) and **bends** (curvature). To measure the exposure to each part of the curve, we calculate **key rate durations**: we move a single node of the curve by 1 basis point (0.01%), interpolate, and read the change in value. For our liability, a rise of 1 basis point at each node gives:

```python hide-code
nodes = [1, 2, 3, 5, 7, 10, 20, 30]
links = {}
for k, m in enumerate(nodes, start=1):
    cc = b.c0.copy(); cc[k] += 0.0001
    links[m] = (T.present_value(b.flows, T.annual_rates(cc)) - b.L0) / 1e3
print("Change in the liability for +1 basis point at that node alone ($ thousand):")
print(pd.Series(links, name="$ thousand").round(0).astype(int).to_string())
```
<!--output-->
```text
Change in the liability for +1 basis point at that node alone ($ thousand):
1      -2
2      -4
3      -9
5     -19
7     -32
10   -111
20   -196
30   -373
```

```python hide
NUM("kr_10", -links[10]); NUM("kr_20", -links[20]); NUM("kr_30", -links[30])
NUM("kr_total", -sum(links.values()))
NUM("dv01_L", -(T.present_value(b.flows, b.y0 + 0.0001) - b.L0) / 1e3)
```
<!--output-->
```text
NUM kr_10 110.6460590569973
NUM kr_20 195.70756137984992
NUM kr_30 372.71548620176316
NUM kr_total 743.657776958406
NUM dv01_L 743.5147876511812
```

The liability is exposed above all to the **30-year** node (\$373,000 for one basis point): since the curve is extended flat beyond 30 years, this node alone carries all the cash flows beyond 30 years, and a share of those that fall between 20 and 30 years. Next come the 20-year node (\$196,000) and the 10-year node (\$111,000). The sum of the nodes (\$744,000) gives back the sensitivity to a parallel shift of the whole curve (\$744,000 for one basis point), because the interpolation is linear. An asset that is "dollar matched" on overall duration can therefore be **badly matched node by node**.

Let us test this on portfolio (c), with three shocks of comparable size: parallel (+1 point), **steepening** (short rates −0.5 points, long rates +1 point from ten years on) and **flattening** (short rates +1 point, long rates −0.5 points). We revalue everything.

```python hide-code
def shock_dS(w, ys):
    return (asset_value(w, ys) - b.A0 - (T.present_value(b.flows, ys) - b.L0)) / 1e6
named_shocks = {"parallel +1 pt": y0 + 0.01,
                "steepening (-0.5 / +1)": T.slope_shock(y0, -0.005, 0.01),
                "flattening (+1 / -0.5)": T.slope_shock(y0, 0.01, -0.005)}
tab = pd.DataFrame({k: [round((T.present_value(b.flows, ys) - b.L0) / 1e6, 1), round((asset_value(w_match, ys) - b.A0) / 1e6, 1),
                        round(shock_dS(w_match, ys), 1)] for k, ys in named_shocks.items()},
                   index=["liability", "asset", "surplus"]).T
print("change in value ($ million)")
print(tab.to_string())
```
<!--output-->
```text
change in value ($ million)
                        liability  asset  surplus
parallel +1 pt              -65.9  -68.4     -2.5
steepening (-0.5 / +1)      -61.2  -68.4     -7.2
flattening (+1 / -0.5)       34.7   38.9      4.2
```

```python hide
NUM("steep_dS", shock_dS(w_match, named_shocks["steepening (-0.5 / +1)"]))
NUM("flat_dS", shock_dS(w_match, named_shocks["flattening (+1 / -0.5)"]))
NUM("para_dS", shock_dS(w_match, named_shocks["parallel +1 pt"]))
NUM("steep_dL", (T.present_value(b.flows, named_shocks["steepening (-0.5 / +1)"]) - b.L0) / 1e6)
```
<!--output-->
```text
NUM steep_dS -7.202248812294125
NUM flat_dS 4.15834712656635
NUM para_dS -2.4546971838560103
NUM steep_dL -61.200204991811454
```

The parallel shock costs \$2.5M (the lack of convexity seen above). The steepening costs \$7.2M, about three times more: the asset, invested at 10 and 20 years, loses as much as under the parallel shock, but the liability falls less, because its near cash flows gain value when short rates fall. The flattening brings in \$4.2M. **Overall duration says nothing about the way the curve changes shape**: this is why regulators and managers test several curve scenarios (section 3.2).

> 📒 **Practice.** Workbook, chapter 7: application 7.4 (curve shocks and key rate durations), exercise 7.12.

### 7.1.6 The bank: the repricing schedule

A retail bank cares first about its **net interest income** (NII) over the coming year. The tool for this is a **repricing gap** table: we sort the rate-sensitive assets and liabilities by the date on which their rate will be reset, then calculate the gap (asset − liability) in each time band.

**An example by hand** (amounts in millions of dollars):

| Repricing band | Assets | Liabilities | Gap | Share of the year left after repricing |
|---|---|---|---|---|
| under 3 months | 200 | 430 | −230 | 0.875 |
| 3 to 12 months | 150 | 250 | −100 | 0.375 |
| 1 to 5 years | 400 | 170 | +230 | 0 |
| over 5 years | 250 | 100 | +150 | 0 |
| **Total rate-sensitive** | 1,000 | 950 | +50 | |

(The remaining \$50M is the bank's own capital, which bears no interest rate.) A **parallel** rise of 1 point in rates changes the year's income by
$$\Delta\text{NII}\approx\sum_i \text{gap}_i\times\text{share}_i\times\Delta y=\big(-230\times0.875-100\times0.375\big)\times0.01=-2.39$$
million dollars, since only the bands that reprice **before the end of the year** benefit (or suffer) from the new rate, and only for the part of the year that is left. This bank, which funds long fixed-rate loans with deposits that reprice quickly, **loses** when rates rise and gains when they fall: exactly the opposite of the insurer in the previous section.

```python hide
gap = np.array([200 - 430, 150 - 250, 400 - 170, 250 - 100]); share = np.array([0.875, 0.375, 0, 0])
dnii = float((gap * share).sum() * 0.01)
assert abs(dnii + 2.3875) < 1e-9
NUM("dnii", dnii)
```
<!--output-->
```text
NUM dnii -2.3875
```

> ⚠️ **What the repricing table does not see.** Demand deposits have no contractual maturity: their behavior (stability, rate paid) is a **model**; customers repay their loans early when rates fall; a rise in rates is not always passed on in full to lending rates. Banks complete the table with a simulation of net interest income and with the economic value of equity, calculated as in 7.1.4 with the durations of the asset and the liability.

> 📒 **Practice.** Workbook, chapter 7: exercise 7.12 (a bank's repricing schedule).

### 7.1.7 Replaying the history of interest rates

One concrete way to feel the risk is to **replay** the 120 months of curves in `yield_curve.csv` on the toy balance sheet: each month, we revalue the same liability schedule and the same zero-coupon portfolios on that month's curve (we ignore the passing of time and any purchases or sales: this is a test of **static sensitivity** to past curves).

```python hide
Ls, As = [], {k: [] for k in strat_z}
for t_ in range(len(b.curve)):
    yt = T.annual_rates(b.curve[t_])
    Ls.append(T.present_value(b.flows, yt))
    for k, w in strat_z.items():
        As[k].append(sum(b.A0 * wk * (1 + yt[m - 1]) ** (-m) / (1 + b.y0[m - 1]) ** (-m) for m, wk in w.items()))
Ls = np.array(Ls)
surp = {k: (np.array(v) - Ls) / b.L0 for k, v in As.items()}
NUM("s90_a", 100 * surp["(a) 5 years"][89]); NUM("s120_a", 100 * surp["(a) 5 years"][-1])
NUM("L_min_M", Ls.min() / 1e6); NUM("L_max_M", Ls.max() / 1e6)
NUM("t_Lmin", int(Ls.argmin()) + 1); NUM("t_Lmax", int(Ls.argmax()) + 1)
for k in surp:
    NUM(f"sd_{k[1]}", 100 * surp[k].std()); NUM(f"min_{k[1]}", 100 * surp[k].min()); NUM(f"max_{k[1]}", 100 * surp[k].max())
fig, axs = plt.subplots(1, 2, figsize=(9.2, 3.5))
axs[0].plot(np.arange(1, 121), b.curve[:, 4] * 100, color=BLUE, label="5-year rate")
axs[0].plot(np.arange(1, 121), b.curve[:, 7] * 100, color=VIOLET, lw=1.4, label="20-year rate")
axs[0].set_xlabel("month"); axs[0].set_ylabel("%"); axs[0].legend(loc="upper left")
axs[0].axvspan(60, 90, color=ORANGE, alpha=0.12)
for (k, v), col in zip(surp.items(), (MUTED, ORANGE, BLUE, AQUA)):
    axs[1].plot(np.arange(1, 121), 100 * v, color=col, label=k)
axs[1].set_xlabel("month"); axs[1].set_ylabel("surplus (% of L₀)"); axs[1].legend(loc="upper left", ncol=2, fontsize=8)
axs[1].axvspan(60, 90, color=ORANGE, alpha=0.12)
style.save(fig, "ch07-rate-replay.png")
```
<!--output-->
```text
NUM s90_a 26.874138849383773
NUM s120_a 10.000000000000005
NUM L_min_M 325.32886990490664
NUM L_max_M 483.8892338242115
NUM t_Lmin 85
NUM t_Lmax 27
NUM sd_a 6.077838445816829
NUM min_a 7.014619906232166
NUM max_a 28.191654745876576
NUM sd_b 1.4796439844790963
NUM min_b 4.832883119448407
NUM max_b 10.548529270579024
NUM sd_c 0.594690861731166
NUM min_c 7.675620082524189
NUM max_c 10.408246564155471
NUM sd_d 0.07312827755193482
NUM min_d 9.899453610486578
NUM max_d 10.255356289567047
figure: ch07-rate-replay.png
```

![Left: 5-year and 20-year rates over the 120 simulated months; the orange zone is the rate-hike cycle (months 60 to 90). Right: surplus, as a percentage of the initial liability, of four asset portfolios revalued on each curve. The short portfolio gains during the rise (the liability loses more than the asset); the matched portfolios stay much closer to 10%.](figures/ch07-rate-replay.png)

The value of the liability ranges from **\$325M** (month 85, the peak of the rate-hike cycle) to **\$484M** (month 27): a swing of more than 30% for a portfolio whose benefits do not change by a single dollar. The surplus of the 5-year portfolio fluctuates with a standard deviation of 6.1 points of liability, from 7% to 28%; naive matching brings the standard deviation down to 1.5 points, dollar matching to 0.6 points.

One lesson, which section 7.3 will put into numbers: **the risk of this portfolio is a fall in rates, not a rise**. Just read the chart: the short portfolio gets richer when rates go up, but sees its surplus drop from 27% of the liability in month 90 to 10% in month 120, when rates come back down. An insurer whose liability is longer than its asset is never protected: it is making a **bet** on the direction of rates.

> ✅ **Key takeaways.** (1) A schedule is summed up by its present value, its duration (slope) and its convexity (curvature). (2) The surplus moves with $D_A\,A-D_L\,L$: the duration gap is measured **in dollars**. (3) The dollar convexity of the asset must exceed that of the liability. (4) A curve that changes shape (slope, curvature) calls for key rate durations and **full revaluations**. (5) The risk of a long liability is a **fall** in rates.

> 📒 **Practice.** Workbook, chapter 7: applications 7.1 to 7.4 and exercises 7.1 to 7.5 and 7.12.
