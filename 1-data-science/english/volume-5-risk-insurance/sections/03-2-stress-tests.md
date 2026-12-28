## 3.2 Stress tests and scenarios

The previous section measured risk **from the observed distribution** of losses. A stress test asks another question: *what happens if… ?* If unemployment rises by two points, if rates gain two points, if markets behave as they did during the worst episode on record. A stress test gives **no probability**: it describes a plausible but severe situation and puts numbers on its consequences. The VaR answers "what is the loss on an ordinary bad day?"; the stress test answers "what would be the loss on a day that is not ordinary?".

### 3.2.1 Why stress, when we have a VaR?

There are three reasons, all of which we have already glimpsed. First, the historical VaR **only knows what has happened**: an event that is absent from the window does not exist for it. Second, the VaR is a quantile: it measures nothing beyond, whereas the survival of an institution is decided precisely beyond. Third, the relations estimated in calm periods (volatilities, correlations) **change** in a crisis, as the volatility chart of the previous section shows. Supervisors and risk departments therefore ask for both: a statistical measure for day-to-day monitoring, scenarios for resistance to shocks.

A good scenario meets four criteria: it is **plausible** (we can tell the story of how it would happen), **severe** (it hurts), **coherent** (its variables move together in a realistic way: a stock market crash with no effect on credit is suspicious), and **relevant** for the portfolio being tested (a shock to a commodity that we do not hold tells us nothing).

### 3.2.2 Sensitivities: one shock, one factor

The simplest form of stress is **sensitivity analysis**: we move **a single** risk factor and measure the loss. For our \$100M portfolio, the loss for a 10% fall in each asset taken alone is proportional to its weight: \$3.5M for equities A, \$1.5M for equities B, \$3M for bonds, \$1M for real estate and \$1M for commodities. The result can be read in a second, which is its appeal, but it is **not coherent**: in reality, assets do not move one by one.

A *hypothetical* scenario built by hand moves all the factors together. Let us take an "equity crash": equities A −30%, equities B −35%, listed real estate −20%, commodities −25%, and bonds that **rise** by 3% (flight to quality). The loss is the weighted sum of the shocks:

| Asset | Amount | Shock | Loss (\$ million) |
|---|---|---|---|
| Equities A | \$35M | −30% | 10.50 |
| Equities B | \$15M | −35% | 5.25 |
| Bonds | \$30M | +3% | −0.90 |
| Listed real estate | \$10M | −20% | 2.00 |
| Commodities | \$10M | −25% | 2.50 |
| **Total** | **\$100M** | | **19.35** |

The total loss is \$19.35M, or 19.4% of the portfolio: about 9 times the one-day historical VaR at 99% (\$2.04M). This ratio is neither alarming nor reassuring in itself: it reminds us that the VaR and the scenario do not measure the same thing, one being a severe but ordinary day, the other a crisis.

```python hide
amounts = np.array([35, 15, 30, 10, 10])
shocks = np.array([-0.30, -0.35, 0.03, -0.20, -0.25])
scen_losses = -amounts * shocks
T3.num("crash_total", scen_losses.sum(), ".2f")
T3.num("crash_pct", scen_losses.sum(), ".1f")
T3.num("crash_vs_var", scen_losses.sum() / T3.hist_var(L, 0.99), ".0f")
```
<!--output-->
```text
NUM crash_total 19.35
NUM crash_pct 19.4
NUM crash_vs_var 9
```

### 3.2.3 Historical scenarios

A **historical scenario** replays a real episode on the current portfolio. It has the immense advantage of coherence (the shocks really did happen together) and of credibility ("this has happened"). In our data, the worst episode is the window of **ten consecutive days** with the largest cumulative loss: \$17.8M, reached in the window that ends on June 30, 2020. For comparison, the ten-day VaR at 99% obtained with the square-root rule (section 3.1.6) is \$6.46M: the worst episode observed costs **2.8 times** more. There is nothing abnormal here: this episode falls in the stress regime, which the VaR calibrated on the whole history dilutes.

```python hide
S10 = pd.Series(L, index=r.index).rolling(10).sum()
T3.num("worst10", S10.max(), ".1f")
T3.num("date_worst10", S10.idxmax().strftime("%Y-%m-%d"), "s")
T3.num("ratio_worst10", S10.max() / (np.sqrt(10) * T3.hist_var(L, 0.99)), ".1f")
```
<!--output-->
```text
NUM worst10 17.8
NUM date_worst10 2020-06-30
NUM ratio_worst10 2.8
```

A historical scenario has two limits. It assumes that **today's portfolio** reacts like yesterday's (although its composition has changed), and it is a **prisoner of the past**: the next crisis will not look like the last one. Hence the need to combine it with hypothetical scenarios, which explore situations never observed.

### 3.2.4 From macroeconomic variables to credit defaults

For the bank, the most important stress test links the **economy** to the **defaults** in its loan portfolio. The standard approach has three steps: estimate a statistical model between the macroeconomic variables and the default rate, build macroeconomic paths (baseline, adverse, severe), then deduce the losses.

Our data give 80 quarters of GDP growth, unemployment, change in house prices and the annualized default rate of the portfolio, with a recession between quarters 49 and 55. A default rate is a proportion, between 0 and 1: so we model its **logit transform**, $\ln\dfrac{p}{1-p}$, with a linear regression on the three variables (as in logistic regression, Volume II, section 2.2). One call is enough.

```python
import statsmodels.api as sm
t = pd.read_csv("data/macro_default_rates.csv")
y = np.log(t["default_rate"] / (1 - t["default_rate"]))
X = sm.add_constant(t[["gdp_growth", "unemployment", "housing_change"]])
macro = sm.OLS(y, X).fit()
print(macro.params.round(3).to_dict(), round(macro.rsquared, 3))
```
<!--output-->
```text
{'const': -5.03, 'gdp_growth': -0.401, 'unemployment': 0.245, 'housing_change': -0.063} 0.989
```

```python hide
T3.num("b_gdp", macro.params["gdp_growth"], ".3f")
T3.num("b_unemp", macro.params["unemployment"], ".3f")
T3.num("b_housing", macro.params["housing_change"], ".3f")
T3.num("r2_macro", macro.rsquared, ".3f")
T3.num("odds_unemp", np.exp(macro.params["unemployment"]), ".2f")
T3.num("odds_gdp", np.exp(macro.params["gdp_growth"]), ".2f")
```
<!--output-->
```text
NUM b_gdp -0.401
NUM b_unemp 0.245
NUM b_housing -0.063
NUM r2_macro 0.989
NUM odds_unemp 1.28
NUM odds_gdp 0.67
```

Each extra point of growth **multiplies** the odds of default by 0.67 (so it reduces them), each extra point of unemployment multiplies them by 1.28, and the model explains a share of 0.989 of the variance of the logit. The fit is spectacular, too good to be true: it comes from the fact that the data are simulated with a relation of this type. So we must put the model through the test that reality would impose: **did it predict the crisis before seeing it?** Let us estimate the model again on the first 44 quarters only (calm ones) and compare its prediction with the rate actually observed during the recession.

![Default rate observed (solid curve) and predicted by the model estimated on the first 44 quarters only (dashed). The shaded area is the recession.](figures/ch03-macro-model.png)

```python hide
tr = t["quarter"] <= 44
m_tr = sm.OLS(y[tr], X[tr]).fit()
pred = 1 / (1 + np.exp(-m_tr.predict(X)))
rec_ = (t["quarter"] >= 48) & (t["quarter"] <= 55)
T3.num("peak_actual", 100 * t.loc[rec_, "default_rate"].max(), ".1f")
T3.num("peak_pred", 100 * pred[rec_].max(), ".1f")
T3.num("rmse_oot", 100 * np.sqrt(((pred[~tr] - t.loc[~tr, "default_rate"]) ** 2).mean()), ".2f")
fig, ax = plt.subplots(figsize=(8.4, 3.4))
ax.axvspan(48, 55, color=MUTED, alpha=0.2, lw=0)
ax.plot(t["quarter"], 100 * t["default_rate"], color=BLUE, label="observed")
ax.plot(t["quarter"], 100 * pred, color=ORANGE, ls="--", label="predicted (estimated on quarters 1 to 44)")
ax.axvline(44, color=INK2, lw=0.8)
ax.text(43.4, 8.6, "end of estimation", fontsize=8.5, color=INK2, ha="right")
ax.set_xlabel("quarter")
ax.set_ylabel("default rate (%)")
ax.legend(loc="upper left")
style.save(fig, "ch03-macro-model.png")
```
<!--output-->
```text
NUM peak_actual 12.8
NUM peak_pred 12.0
NUM rmse_oot 0.23
figure: ch03-macro-model.png
```

The model learned **before** the crisis announces a peak of 12.0% against 12.8% observed, with a root mean squared error of 0.23 points over the following 36 quarters. This is a very good result, and it must be read with suspicion: in our data, the macro-default relation is **stable** by construction. In reality, three obstacles stand in the way: the sample is short (a few dozen quarters, one or two recessions), the macroeconomic variables are correlated with each other (the individual coefficients are unstable), and above all the relation **changes** when the behavior of borrowers or the lending policy changes. A model that "predicted" a past crisis well has not proved that it will predict the next one.

> ⚠️ **Pitfall.** An excellent $R^2$ on 80 points and three explanatory variables that sound economic is proof of neither causality nor stability. Stress test models are often estimated on very few crises: we test their **robustness** (change the period, remove a variable) more than we celebrate their fit.

### 3.2.5 From the scenario to credit losses

It remains to define the scenarios and to turn default rates into losses. We take a loan portfolio with **\$500M** outstanding (EAD) and a loss given default (LGD) equal to the mean of the losses observed on our past defaults, 45.9% (file `recoveries.csv`, chapter 1). The expected annual loss is the mean default rate of the year multiplied by the exposure and by the LGD. We compare three paths of four quarters. The **baseline scenario** extends the mean of the last four quarters (growth of 1.3%, unemployment of 8.2%). The **adverse scenario** reproduces a recession comparable to the worst one observed (growth of −1.5%, unemployment rising to 9.5%, house prices −3% per quarter). The **severe scenario** goes beyond anything our 80 quarters have known (growth of −3%, unemployment at 11%, house prices −6%).

| Scenario | Growth | Unemployment (end) | House prices | Mean default rate | Annual loss | As % of exposure |
|---|---|---|---|---|---|---|
| Baseline | 1.3% | 8.2% | −0.2% | 2.8% | \$6.5M | 1.3% |
| Adverse | −1.5% | 9.5% | −3.0% | 11.7% | \$26.8M | 5.4% |
| Severe | −3.0% | 11.0% | −6.0% | 27.0% | \$61.8M | 12.4% |

```python hide
rec = pd.read_csv("data/recoveries.csv")
lgd = rec["realized_lgd"].mean()
EAD = 500.0
T3.num("mean_lgd", 100 * lgd, ".1f")
base = t.iloc[-4:][["gdp_growth", "unemployment", "housing_change"]].mean().values

def path(gdp, unemp_end, housing):
    unemp = np.linspace(base[1], unemp_end, 5)[1:]
    Xs = np.column_stack([np.ones(4), np.full(4, gdp), unemp, np.full(4, housing)])
    return 1 / (1 + np.exp(-(Xs @ macro.params.values)))

scen = {"base": (base[0], base[1], base[2]), "adv": (-1.5, 9.5, -3.0), "sev": (-3.0, 11.0, -6.0)}
for k, (a, b, c) in scen.items():
    p = path(a, b, c)
    T3.num(f"sc_{k}_rate", 100 * p.mean(), ".1f")
    T3.num(f"sc_{k}_loss", p.mean() * EAD * lgd, ".1f")
    T3.num(f"sc_{k}_pct", 100 * p.mean() * lgd, ".1f")
T3.num("sc_base_gdp", base[0], ".1f")
T3.num("sc_base_unemp", base[1], ".1f")
T3.num("sc_base_housing", base[2], ".1f")
T3.num("max_hist", 100 * t["default_rate"].max(), ".1f")
T3.num("ratio_adv_base", path(*scen["adv"]).mean() / path(*scen["base"]).mean(), ".1f")
```
<!--output-->
```text
NUM mean_lgd 45.9
NUM sc_base_rate 2.8
NUM sc_base_loss 6.5
NUM sc_base_pct 1.3
NUM sc_adv_rate 11.7
NUM sc_adv_loss 26.8
NUM sc_adv_pct 5.4
NUM sc_sev_rate 27.0
NUM sc_sev_loss 61.8
NUM sc_sev_pct 12.4
NUM sc_base_gdp 1.3
NUM sc_base_unemp 8.2
NUM sc_base_housing -0.2
NUM max_hist 12.8
NUM ratio_adv_base 4.1
```

The annual loss goes from \$6.5M in the baseline to \$26.8M in the adverse scenario (a factor of 4.1), then to \$61.8M in the severe one. Two remarks. First, the **nonlinearity**: a recession on the scale of the worst one observed multiplies the loss by 4.1, because the logit turns a sum of small effects into an explosion of the rate. Second, the severe scenario leads to a default rate of 27.0%, more than twice the maximum ever observed in the sample (12.8%): the model **extrapolates** far from its data, and its result is no longer as reliable as that of the adverse scenario. The more extreme a stress figure is, the less certain it is. Supervisors know this, and it is why results are always presented with their assumptions.

Finally, the credit loss is only part of the picture. A real stress test also moves the **interest margins**, the **collateral values** (hence the LGD, which increases when house prices fall), the **provisions** and the **cost of risk**, then consolidates everything into a path for the **capital ratio** (chapter 4). Let us keep the principle in mind: we chain *macro scenario → risk variables → losses → capital*.

> 📒 **Practice.** Workbook, chapter 3: application 3.5, exercise 3.6.

### 3.2.6 The interest rate shock

A bank, and even more so a mutual insurer, holds many bonds: their value depends on the yield curve. A bond with coupon $c$, face value 100 and maturity $T$ has the price $P=\sum_{t=1}^{T}\dfrac{\text{flow}_t}{(1+y_t)^t}$, where $y_t$ is the discount rate for maturity $t$ read on the curve. When rates rise, the price falls, and the longer the maturity, the more it falls.

> 📐 **Duration and convexity.** By a Taylor expansion of the price as a function of a parallel shift $\Delta y$ of the curve,
> $$\dfrac{\Delta P}{P}\approx-D\,\Delta y+\dfrac12\,C\,(\Delta y)^2,$$
> where $D=-\dfrac{1}{P}\dfrac{dP}{dy}$ is the **modified duration** and $C=\dfrac1P\dfrac{d^2P}{dy^2}$ the **convexity**. Duration is the first-order sensitivity; convexity corrects for the curvature (the price falls less than the straight line predicts when rates rise, and rises more when they fall).

Let us take three bonds (2 years at 2%, 5 years at 3%, 10 years at 3.5%) discounted on the curve of the last month of our data, and measure the effect of a parallel shock of +100, +200 and +300 basis points (bp) on the 10-year bond, whose duration is 8.5 and convexity 86.

| Shock | Exact price | Duration only | Duration + convexity |
|---|---|---|---|
| +100 bp | −8.1% | −8.5% | −8.0% |
| +200 bp | −15.3% | −16.9% | −15.2% |
| +300 bp | −21.9% | −25.4% | −21.5% |

Duration alone overestimates the fall (it does not see that the price curve flattens out) and the error grows with the shock; adding convexity brings the gap down to 0.4 points at +300 bp. For a small shock, the approximation is excellent; for a stress, we **fully revalue** the portfolio (this is what the "exact price" column does).

![Change in the price of the 10-year bond with the parallel rate shock: exact revaluation (solid line), approximation by duration (dashed) and by duration and convexity (dotted).](figures/ch03-rates-duration.png)

```python hide
cb = pd.read_csv("data/yield_curve.csv")
f120 = T3.curve_at(120, cb)
bonds = [(2, 0.02), (5, 0.03), (10, 0.035)]
P0 = [T3.bond_price(cp, mt, f120) for mt, cp in bonds]

def duration_convexity(cp, mt):
    h = 1e-4
    p0 = T3.bond_price(cp, mt, f120)
    pu = T3.bond_price(cp, mt, f120, shock=lambda tt: h)
    pdn = T3.bond_price(cp, mt, f120, shock=lambda tt: -h)
    return -(pu - pdn) / (2 * h * p0), (pu + pdn - 2 * p0) / (h * h * p0)

D10, C10 = duration_convexity(0.035, 10)
T3.num("dur10", D10, ".1f")
T3.num("conv10", C10, ".0f")
T3.num("gap_dc", 100 * abs(-D10 * 0.03 + 0.5 * C10 * 0.03 ** 2 - (T3.bond_price(0.035, 10, f120, shock=lambda tt: 0.03) / P0[2] - 1)), ".1f")
shocks_bp = [0.01, 0.02, 0.03]
ex = [T3.bond_price(0.035, 10, f120, shock=lambda tt, d=d: d) / P0[2] - 1 for d in shocks_bp]
for i, d in enumerate(shocks_bp, 1):
    T3.num(f"ex10_{i}", 100 * ex[i - 1], ".1f")
    T3.num(f"d10_{i}", -100 * D10 * d, ".1f")
    T3.num(f"dc10_{i}", 100 * (-D10 * d + 0.5 * C10 * d * d), ".1f")
grid = np.linspace(-0.01, 0.04, 41)
exact = [T3.bond_price(0.035, 10, f120, shock=lambda tt, d=d: d) / P0[2] - 1 for d in grid]
fig, ax = plt.subplots(figsize=(7.6, 3.6))
ax.plot(100 * grid, 100 * np.array(exact), color=BLUE, label="exact revaluation")
ax.plot(100 * grid, 100 * (-D10 * grid), color=ORANGE, ls="--", label="duration only")
ax.plot(100 * grid, 100 * (-D10 * grid + 0.5 * C10 * grid ** 2), color=AQUA, ls=":", lw=2.4, label="duration and convexity")
ax.set_xlabel("parallel rate shock (percentage points)")
ax.set_ylabel("change in price (%)")
ax.legend()
style.save(fig, "ch03-rates-duration.png")
```
<!--output-->
```text
NUM dur10 8.5
NUM conv10 86
NUM gap_dc 0.4
NUM ex10_1 -8.1
NUM d10_1 -8.5
NUM dc10_1 -8.0
NUM ex10_2 -15.3
NUM d10_2 -16.9
NUM dc10_2 -15.2
NUM ex10_3 -21.9
NUM d10_3 -25.4
NUM dc10_3 -21.5
figure: ch03-rates-duration.png
```

A parallel shock is too simple: real curves **change shape** (steepening, flattening). A *historical rate scenario* applies to the current curve the deformation observed between two dates. Between months 60 and 90 of our data (the cycle of rising rates), rates rose by 120 bp at 3 months, by 127 bp at 1 year and by as much as 177 bp at 30 years. Applied to three bonds of \$10M each, this deformation costs \$2.19M (7.3% of the bond portfolio), against \$1.44M for a parallel shock of +100 bp: the shock is larger, and it is largest at the long maturities, the most sensitive ones. The shape of the shock counts, not only its size.

```python hide
chg = cb[cb["month"] == 90].iloc[0, 1:].values.astype(float) - cb[cb["month"] == 60].iloc[0, 1:].values.astype(float)
fh = lambda tt: np.interp(tt, T3.MATS, chg)
losses_h = [10 * (1 - T3.bond_price(cp, mt, f120, shock=fh) / p0) for (mt, cp), p0 in zip(bonds, P0)]
losses_p = [10 * (1 - T3.bond_price(cp, mt, f120, shock=lambda tt: 0.01) / p0) for (mt, cp), p0 in zip(bonds, P0)]
T3.num("hist_3m", 1e4 * chg[0], ".0f")
T3.num("hist_1y", 1e4 * chg[1], ".0f")
T3.num("hist_30y", 1e4 * chg[-1], ".0f")
T3.num("bond_loss_hist", sum(losses_h), ".2f")
T3.num("bond_pct_hist", 100 * sum(losses_h) / 30, ".1f")
T3.num("bond_loss_par", sum(losses_p), ".2f")
```
<!--output-->
```text
NUM hist_3m 120
NUM hist_1y 127
NUM hist_30y 177
NUM bond_loss_hist 2.19
NUM bond_pct_hist 7.3
NUM bond_loss_par 1.44
```

> 📒 **Practice.** Workbook, chapter 3: application 3.6, exercise 3.7.

### 3.2.7 The reverse stress test

An ordinary stress test starts from a scenario and computes the loss. The **reverse stress test** goes the other way: it starts from an **unacceptable outcome** (the capital is used up, the ratio falls below the threshold) and looks for *the scenario that leads there*, then asks whether it is plausible. The exercise is healthy because it forces us to look at the vulnerabilities that "reasonable" scenarios never touch.

Suppose that the capital available to absorb credit losses is **\$25M** (5% of the exposure). Let us parametrize a family of scenarios that goes continuously from the baseline scenario ($s=0$) to the severe scenario ($s=1$), and look for the intensity $s$ at which the annual loss reaches \$25M. We find $s$ = 56% of the distance between baseline and severe, which corresponds to a growth of −1.1% and an unemployment rate of 9.8% at the end of the year. Neither of these two values goes beyond **the extremes already observed** in the sample (minimum growth of −1.6%, maximum unemployment of 10.2%). What makes the scenario harsher than the past recession is its length: growth stays negative for four quarters in a row. The four worst consecutive quarters of the sample have a mean default rate of 10.0%, which is a loss of \$23.0M: the \$25M cushion would have withstood them, but only just, and a recession barely longer would use it up. Neither the VaR nor a "reasonable" scenario would have brought out this conclusion.

```python hide
from scipy import optimize
sev = scen["sev"]

def loss_s(s):
    a = base[0] + s * (sev[0] - base[0]); b = base[1] + s * (sev[1] - base[1]); c = base[2] + s * (sev[2] - base[2])
    return path(a, b, c).mean() * EAD * lgd

s_star = optimize.brentq(lambda s: loss_s(s) - 25.0, 0.0, 1.5)
T3.num("rv_s", 100 * s_star, ".0f")
T3.num("rv_gdp", base[0] + s_star * (sev[0] - base[0]), ".1f")
T3.num("rv_unemp", base[1] + s_star * (sev[1] - base[1]), ".1f")
T3.num("hist_gdp_min", t["gdp_growth"].min(), ".1f")
T3.num("hist_unemp_max", t["unemployment"].max(), ".1f")
worst4 = t["default_rate"].rolling(4).mean().max()
T3.num("worst4_rate", 100 * worst4, ".1f")
T3.num("worst4_loss", worst4 * EAD * lgd, ".1f")
```
<!--output-->
```text
NUM rv_s 56
NUM rv_gdp -1.1
NUM rv_unemp 9.8
NUM hist_gdp_min -1.6
NUM hist_unemp_max 10.2
NUM worst4_rate 10.0
NUM worst4_loss 23.0
```

Reverse reasoning is valuable precisely because it avoids the trap of the "comfortable" scenario: it does not say whether the bank is sound, it says **what it would take for it not to be**, and lets management judge whether that is credible.

### 3.2.8 When correlations rise

One last point, and an essential one: diversification **disappears when we need it most**. The chart compares the correlations estimated on the calm days and on the stress days of our data.

![Correlations of daily returns between assets, estimated on calm days (left) and on stress days (right). Equities, real estate and commodities move closer together; bonds stay almost independent.](figures/ch03-correlations-regimes.png)

```python hide
rc = r[T3.ASSETS][rg == "calm"]
rs = r[T3.ASSETS][rg == "stress"]
cc, cs = rc.corr().values, rs.corr().values
fig, axes = plt.subplots(1, 2, figsize=(8.6, 3.8))
names = ["eq. A", "eq. B", "bonds", "real est.", "commod."]
for ax, c, title in zip(axes, (cc, cs), ("calm days", "stress days")):
    im = ax.imshow(c, cmap=style.DIV, vmin=-1, vmax=1)
    ax.set_xticks(range(5), names, rotation=45, ha="right", fontsize=8.5)
    ax.set_yticks(range(5), names if ax is axes[0] else [], fontsize=8.5)
    ax.set_title(title)
    ax.grid(False)
    for i in range(5):
        for j in range(5):
            ax.text(j, i, f"{c[i, j]:.2f}", ha="center", va="center", fontsize=7.5, color=INK2)
fig.colorbar(im, ax=axes, shrink=0.8)
style.save(fig, "ch03-correlations-regimes.png")
T3.num("corr_AB_c", cc[0, 1], ".2f")
T3.num("corr_AB_s", cs[0, 1], ".2f")
T3.num("corr_Are_c", cc[0, 3], ".2f")
T3.num("corr_Are_s", cs[0, 3], ".2f")
T3.num("corr_Abo_c", cc[0, 2], ".2f")
T3.num("corr_Abo_s", cs[0, 2], ".2f")
def div_ratio(sub):
    sdv = sub.std().values * T3.WEIGHTS
    return T3.portfolio_losses(sub).std() / (sdv * T3.VALUE).sum()
T3.num("div_c", div_ratio(rc), ".2f")
T3.num("div_s", div_ratio(rs), ".2f")
T3.num("var_normal_c", T3.normal_var(0, T3.portfolio_losses(rc).std(), 0.99), ".2f")
T3.num("var_normal_s", T3.normal_var(0, T3.portfolio_losses(rs).std(), 0.99), ".2f")
```
<!--output-->
```text
figure: ch03-correlations-regimes.png
NUM corr_AB_c 0.57
NUM corr_AB_s 0.89
NUM corr_Are_c 0.43
NUM corr_Are_s 0.87
NUM corr_Abo_c -0.08
NUM corr_Abo_s 0.01
NUM div_c 0.70
NUM div_s 0.83
NUM var_normal_c 1.33
NUM var_normal_s 3.63
```

The correlation between equities A and equities B goes from 0.57 to 0.89, the one between equities A and real estate from 0.43 to 0.87, while the one with bonds stays close to zero (−0.08, then 0.01). Let us measure the diversification effect by the ratio between the standard deviation of the portfolio and the weighted sum of the standard deviations of the assets (1 = no diversification, 0 = total diversification): it is 0.70 on calm days, but 0.83 on stress days. **Diversification lost a large part of its effect at the very moment it was needed.** The normal VaR at 99% is \$1.33M with the characteristics of calm days and \$3.63M with those of stress days: the change of regime alone multiplies the risk by 2.7.

```python hide
T3.num("ratio_regime", T3.normal_var(0, T3.portfolio_losses(rs).std(), 0.99) / T3.normal_var(0, T3.portfolio_losses(rc).std(), 0.99), ".1f")
```
<!--output-->
```text
NUM ratio_regime 2.7
```

This is why stress scenarios **do not use average correlations**: they apply crisis correlations (often close to 1 for risky assets) or, as in our "crash" scenario of 3.2.2, simultaneous shocks.

> 📒 **Practice.** Workbook, chapter 3: exercise 3.8 (on the reverse stress test).

### 3.2.9 Governance and limits of stress tests

A stress test is only useful if it leads to a decision. Three precautions sum up the practice. **Governance**: the scenarios are proposed by the risk management function, **discussed** by management, **revised** regularly, and the results are linked to **actions** (reduce an exposure, raise capital, prepare a funding plan). **Limits**: a scenario is one story among others; there is a risk of focusing on the past crisis (the "last war"), of ignoring second-round effects (a forced sale pushes prices down, which triggers other sales), and of believing in the precision of the figures (see the macro model, which extrapolates). **Complementarity**: the stress test does not replace the VaR, it completes it. The VaR says how day-to-day risk is spread, the stress says where we break.

> ✅ **Key takeaways.**
> - A stress test answers "what if?"; it gives **no probability**, but a loss conditional on a plausible and severe scenario.
> - We distinguish sensitivities (one factor), historical scenarios (coherent, but prisoners of the past) and hypothetical scenarios (constructed, freer).
> - A macroeconomic scenario links the economy to defaults through a statistical model: *macro → default rate → loss → capital*. Relations extrapolated beyond the data are less reliable.
> - A rate shock is measured with duration and convexity for small shocks, by full revaluation for large ones; the **shape** of the shock counts.
> - The **reverse** stress test starts from an unacceptable outcome and looks for the scenario that leads to it.
> - Correlations rise in a crisis: the diversification measured in a calm period is a mirage at the moment we need it.
