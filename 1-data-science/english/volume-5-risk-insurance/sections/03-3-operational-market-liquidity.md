## 3.3 ➕ Going further: operational, market, and liquidity risk

> 🧭 **Optional section.** Sections 3.1 and 3.2 are enough for the rest of the volume. This one applies the same ideas to three other families of risks: **operational incidents** (where heavy tails dominate everything), the **risk contributions** of a market portfolio, and **liquidity** (where what we lack is not value, but time).

### 3.3.1 Operational risk and the loss distribution

**Operational risk** is the risk of loss resulting from inadequate or failed processes, people or systems, or from external events: a fraud, an execution error, an IT failure, a faulty sales practice. Regulatory frameworks traditionally divide it into seven event categories; our dataset keeps five of them. One feature sets it apart from market and credit risk: we do not **take** it to earn a return. We suffer it.

The reference method for measuring it is the **loss distribution approach** (LDA). The annual loss is the sum of a random number of incidents, each with a random amount:
$$S=\sum_{i=1}^{N}X_i ,\qquad N\sim\text{Poisson}(\lambda),\quad X_i\ \text{independent, identically distributed}.$$
So we model the **frequency** $N$ and the **severity** $X$ separately, as in insurance (chapter 2), then combine the two by simulation. From it we get the **expected loss** $\mathbb E[S]$ and the **unexpected loss** $\mathrm{VaR}_\alpha(S)-\mathbb E[S]$, the one that capital is supposed to cover.

### 3.3.2 Fitting the frequency and the severity

Our file contains 1,802 incidents over ten years. Their annual number ranges from 158 to 214, with a mean of 180.2. For a Poisson distribution, the variance equals the mean; here the variance-to-mean ratio is 2.4. The gap comes mostly from a **trend**: the number of incidents grows by 3.1% a year on average. In what follows we keep a constant frequency of 180.2 incidents a year so as not to overload the example, knowing that a serious estimate would let it grow.

The **severity** is the real issue. The median net loss is \$2,358 and the mean is \$14,238: the mean is several times the median, the sign of a heavy tail. The largest incident cost \$1.8M. A single model does not fit the whole well: we cut it in two. The **body** (losses below \$100,000) is fitted with a lognormal distribution. The **tail** (the 53 incidents above \$100,000, 2.9% of the cases) is fitted with a **generalized Pareto distribution** (GPD), which extreme value theory (Volume II, section 6.5) singles out as the limit distribution of the excesses over a high threshold. Its parameter $\xi$ decides everything: it measures how heavy the tail is. If $\xi<1$, the mean loss is finite; if $\xi\ge1$, the mean **does not exist** (it is infinite), and the more data we collect, the larger the observed mean becomes.

```python
from scipy import stats
net = pd.read_csv("data/operational_losses.csv")["net_loss"].values
excess = net[net > 100000] - 100000
xi, _, scale = stats.genpareto.fit(excess, floc=0)
print(len(excess), round(xi, 2), round(scale))
```
<!--output-->
```text
53 0.99 57811
```

```python hide
op = pd.read_csv("data/operational_losses.csv")
op["year"] = op["event_date"].str[:4].astype(int)
cnt = op.groupby("year").size()
T3.num("op_n", len(op), "d")
T3.num("op_lam", cnt.mean(), ".1f")
T3.num("op_nmin", cnt.min(), "d")
T3.num("op_nmax", cnt.max(), "d")
T3.num("op_disp", cnt.var() / cnt.mean(), ".1f")
T3.num("op_growth", 100 * (np.exp(np.polyfit(cnt.index - 2015, np.log(cnt.values), 1)[0]) - 1), ".1f")
T3.num("op_med", np.median(net), ",.0f")
T3.num("op_mean", net.mean(), ",.0f")
T3.num("op_max", net.max() / 1e6, ".1f")
T3.num("op_exc", len(excess), "d")
T3.num("op_pexc", 100 * len(excess) / len(net), ".1f")
T3.num("xi_hat", xi, ".2f")
T3.num("sc_hat", scale / 1000, ".0f")
T3.num("op_gross", op["gross_loss"].sum() / 10 / 1e6, ".2f")
T3.num("op_net", op["net_loss"].sum() / 10 / 1e6, ".2f")
T3.num("recov_pct", 100 * (1 - op["net_loss"].sum() / op["gross_loss"].sum()), ".1f")
```
<!--output-->
```text
NUM op_n 1802
NUM op_lam 180.2
NUM op_nmin 158
NUM op_nmax 214
NUM op_disp 2.4
NUM op_growth 3.1
NUM op_med 2,358
NUM op_mean 14,238
NUM op_max 1.8
NUM op_exc 53
NUM op_pexc 2.9
NUM xi_hat 0.99
NUM sc_hat 58
NUM op_gross 2.72
NUM op_net 2.57
NUM recov_pct 5.7
```

We read $\hat\xi$ = 0.99 with a scale of about \$58,000, from only 53 observations. A $\hat\xi$ close to 1 means an extremely heavy tail; but **53 points are not enough to decide**: we will measure the uncertainty of this estimate below. Notice also a subtlety of method: the **net** losses (after recoveries and insurance) are 5.7% lower than the **gross** losses (per year: \$2.57M net against \$2.72M gross). Depending on the approach, we model gross or net losses; the difference reflects what insurance and legal recourse cover, which is never guaranteed in advance.

### 3.3.3 The aggregate loss and the instability of the 99.9% level

We simulate 20,000 years: for each one, we draw the number of incidents (Poisson distribution with mean 180.2), then the loss of each incident in the fitted model (truncated lognormal body, GPD tail), and we add them up. Here is what the same simulation gives with three different seeds.

| Seed | Mean annual loss | VaR 99% | VaR 99.9% |
|---|---|---|---|
| 1 | \$10.6M | \$32M | \$264M |
| 2 | \$4.8M | \$29M | \$206M |
| 3 | \$6.6M | \$33M | \$365M |
| *Observed over ten years* | *\$2.57M* | *worst year \$6.7M* | |

There are three lessons, from the mildest to the most serious. **The VaR at 99%** is fairly stable from one seed to another (\$29M to \$33M) but stays far above the worst year observed in ten years (\$6.7M): a model fitted on ten years cannot be contradicted by ten years of data at the 99% level. **The simulated mean loss** is on the order of \$5M to \$11M depending on the seed, against \$2.57M observed: with $\hat\xi$ close to 1, the mean is unstable because a single colossal loss tips the whole year. **The VaR at 99.9%** ranges from \$206M to \$365M depending on the seed: a factor of 1.8 between the smallest and the largest, although nothing has changed except the random generator. This is not a flaw of the simulation (we already have 20,000 years): it is the signature of a tail with infinite variance.

There remains the uncertainty about the **parameter** itself. Let us resample the 1,802 incidents with replacement, refit the GPD and recompute the VaR at 99.9% (100 resamples, 5,000 simulated years each). The parameter $\hat\xi$ ranges from 0.49 to 1.55 (95% interval) and exceeds 1 in 31% of the cases; the median VaR at 99.9% is \$179M, and its lower bound \$10M. **The upper bound makes no economic sense** (several billion dollars): when $\hat\xi$ exceeds 1, the model predicts losses that no institution could suffer without disappearing.

![Left: probability that an incident exceeds an amount (logarithmic scales), observed (dots) and fitted by the GPD above \$100,000 (line). Right: VaR at 99.9% (logarithmic scale) for 100 resamples of the data; the vertical line marks the worst annual total observed in ten years.](figures/ch03-operational.png)

```python hide
par = T3.fit_lda(net)
lam = cnt.mean()
res_mc = []
for g in (1, 2, 3):
    tot = T3.aggregate_loss_mc(lam, lambda rng, k: T3.draw_lda(rng, k, par), n_sim=20000, seed=g)
    res_mc.append((tot.mean() / 1e6, np.quantile(tot, 0.99) / 1e6, np.quantile(tot, 0.999) / 1e6))
    T3.num(f"mc{g}_mean", res_mc[-1][0], ".1f")
    T3.num(f"mc{g}_99", res_mc[-1][1], ".0f")
    T3.num(f"mc{g}_999", res_mc[-1][2], ".0f")
res_mc = np.array(res_mc)
T3.num("mc99_lo", res_mc[:, 1].min(), ".0f")
T3.num("mc99_hi", res_mc[:, 1].max(), ".0f")
T3.num("mc_mean_lo", res_mc[:, 0].min(), ".0f")
T3.num("mc_mean_hi", res_mc[:, 0].max(), ".0f")
T3.num("mc999_lo", res_mc[:, 2].min(), ".0f")
T3.num("mc999_hi", res_mc[:, 2].max(), ".0f")
T3.num("mc999_ratio", res_mc[:, 2].max() / res_mc[:, 2].min(), ".1f")
emp_max = op.groupby("year")["net_loss"].sum().max() / 1e6
T3.num("emp_max", emp_max, ".1f")
rng = np.random.default_rng(0)
bx, bv = [], []
for b in range(100):
    xb = rng.choice(net, len(net))
    pb = T3.fit_lda(xb)
    tot = T3.aggregate_loss_mc(lam, lambda rg_, k: T3.draw_lda(rg_, k, pb), n_sim=5000, seed=b)
    bx.append(pb[2])
    bv.append(np.quantile(tot, 0.999) / 1e6)
bx, bv = np.array(bx), np.array(bv)
T3.num("boot_xi_lo", np.quantile(bx, 0.025), ".2f")
T3.num("boot_xi_hi", np.quantile(bx, 0.975), ".2f")
T3.num("boot_over", 100 * (bx > 1).mean(), ".0f")
T3.num("boot_med", np.median(bv), ".0f")
T3.num("boot_lo", np.quantile(bv, 0.025), ".0f")
fig, axes = plt.subplots(1, 2, figsize=(9.2, 3.5))
xs = np.sort(net)[::-1]
pe = np.arange(1, len(xs) + 1) / len(xs)
axes[0].loglog(xs, pe, ".", color=BLUE, ms=3, label="observed")
u = 100000
grid = np.logspace(np.log10(u), np.log10(xs.max() * 2), 100)
surv = par[4] * (1 + par[2] * (grid - u) / par[3]) ** (-1 / par[2])
axes[0].loglog(grid, surv, color=ORANGE, label=f"GPD ($\\xi$ = {par[2]:.2f})")
axes[0].set_xlabel("net loss of an incident ($)")
axes[0].set_ylabel("probability of exceeding this amount")
axes[0].legend()
axes[1].hist(np.log10(bv), bins=22, color=BLUE, alpha=0.85)
axes[1].axvline(np.log10(emp_max), color=RED, lw=1.5)
axes[1].set_xticks([1, 2, 3, 4], ["10", "100", "1,000", "10,000"])
axes[1].set_xlabel("VaR at 99.9% ($ million, logarithmic scale)")
axes[1].set_ylabel("number of resamples")
axes[1].text(np.log10(emp_max) + 0.05, axes[1].get_ylim()[1] * 0.9, "worst year\nobserved", color=RED, fontsize=8.5)
style.save(fig, "ch03-operational.png")
```
<!--output-->
```text
NUM mc1_mean 10.6
NUM mc1_99 32
NUM mc1_999 264
NUM mc2_mean 4.8
NUM mc2_99 29
NUM mc2_999 206
NUM mc3_mean 6.6
NUM mc3_99 33
NUM mc3_999 365
NUM mc99_lo 29
NUM mc99_hi 33
NUM mc_mean_lo 5
NUM mc_mean_hi 11
NUM mc999_lo 206
NUM mc999_hi 365
NUM mc999_ratio 1.8
NUM emp_max 6.7
NUM boot_xi_lo 0.49
NUM boot_xi_hi 1.55
NUM boot_over 31
NUM boot_med 179
NUM boot_lo 10
figure: ch03-operational.png
```

> ⚠️ **Pitfall.** A VaR at 99.9% computed on ten years of operational data is an extrapolation to *a thousand* years. It requires a modeled tail, a chosen threshold, a parameter estimated on a few dozen points: each of these choices can multiply the result by ten. Practitioners therefore bound the losses (a maximum plausible loss per event), combine internal data with external data and **expert scenarios**, and present the figure with its range of uncertainty. With a cap of \$50M per incident, the VaR at 99.9% of the same model falls to \$55M: the cap *is* the assumption that decides.

```python hide
tot_c = T3.aggregate_loss_mc(lam, lambda rng, k: T3.draw_lda(rng, k, par, cap=50e6), n_sim=20000, seed=1)
T3.num("cap_999", np.quantile(tot_c, 0.999) / 1e6, ".0f")
```
<!--output-->
```text
NUM cap_999 55
```

> 📒 **Practice.** Workbook, chapter 3: application 3.7, exercise 3.10.

### 3.3.4 Market risk: sensitivities and contributions

Market risk is the one we dealt with in 3.1 and 3.2: the loss comes from changes in asset prices, interest rates, exchange rates. Two notions and one tool complete the VaR for day-to-day management.

The **sensitivity** to a factor is the loss for a given change in that factor (1 basis point of rates, 1% of an index). For a linear position, it is the amount multiplied by the change; for an option, we need the "Greeks" (*delta*, *gamma*, *vega*), which are outside the scope of this volume.

The **holding period** is the time needed to unwind or hedge a position; it sets the horizon of the measure (section 3.1.6). Illiquid assets (unlisted real estate, bonds from thinly traded issuers) have a longer period, hence a higher risk *for the same measure*.

The **risk contribution** answers the question "who, in my portfolio, makes the risk?". The answer is not the weight: the standard deviation of the portfolio $\sigma_p=\sqrt{w^\top\Sigma w}$ is a homogeneous function of degree 1 of the weights, so, by Euler's theorem,
$$\sigma_p=\sum_i w_i\,\frac{\partial\sigma_p}{\partial w_i},\qquad \frac{\partial\sigma_p}{\partial w_i}=\frac{(\Sigma w)_i}{\sigma_p},$$
and the **contribution** of asset $i$ is $w_i(\Sigma w)_i/\sigma_p$, whose sum over the assets gives back $\sigma_p$. The share of each asset in the total risk is then its weight multiplied by its covariance with the portfolio, divided by the variance of the portfolio.

| Asset | Weight | Share of risk (calm days) | Share of risk (stress days) |
|---|---|---|---|
| Equities A | 35% | 57.2% | 51.8% |
| Equities B | 15% | 25.7% | 25.6% |
| Bonds | 30% | 0.5% | 1.0% |
| Listed real estate | 10% | 7.5% | 8.6% |
| Commodities | 10% | 9.0% | 12.9% |

Bonds make up 30% of the portfolio and contribute almost nothing to the risk (0.5% on calm days): they are not very volatile and hardly correlated with the rest. Conversely, equities A (35% of the capital) supply more than half of the risk. In the stress regime, the share of commodities goes from 9.0% to 12.9%, because their correlation with equities increases: **the structure of the risk, not only its level, depends on the regime**. A manager who cuts a position to "reduce the risk" must look at its contribution, not its weight.

```python hide
rc_ = r[T3.ASSETS][rg == "calm"]
rs_ = r[T3.ASSETS][rg == "stress"]
ec = T3.euler_contributions(rc_)
es_ = T3.euler_contributions(rs_)
for i in range(5):
    T3.num(f"eu_c_{i}", 100 * ec[i], ".1f")
    T3.num(f"eu_s_{i}", 100 * es_[i], ".1f")
assert abs(ec.sum() - 1) < 1e-9 and abs(es_.sum() - 1) < 1e-9
```
<!--output-->
```text
NUM eu_c_0 57.2
NUM eu_s_0 51.8
NUM eu_c_1 25.7
NUM eu_s_1 25.6
NUM eu_c_2 0.5
NUM eu_s_2 1.0
NUM eu_c_3 7.5
NUM eu_s_3 8.6
NUM eu_c_4 9.0
NUM eu_s_4 12.9
```

> 📒 **Practice.** Workbook, chapter 3: exercise 3.9.

### 3.3.5 Liquidity risk: the cushion and the clock

**Liquidity risk** is the risk of not being able to meet one's commitments on time, even when solvent. A bank funds long-term loans with demand deposits: **maturity transformation** is its business and its fragility. We distinguish **funding liquidity** risk (lenders no longer roll over) from **market liquidity** risk (an asset can only be sold at a steep discount).

Here is an example with numbers. A fictional bank has the following balance sheet (in \$ million). Assets: 60 of reserves at the central bank, 90 of government securities, 700 of loans, 50 of other assets. Liabilities: 540 of retail deposits, 220 of short-term market funding, 80 of long-term debt, 60 of equity. A **simplified liquidity ratio** compares the cushion of liquid assets with the cash outflows over thirty days in a stress scenario:
$$\text{ratio}=\dfrac{\text{high-quality liquid assets}}{\text{net outflows over 30 days}}.$$
(Regulatory ratios exist in this form, with withdrawal rates and haircuts set by the texts; the values below are **illustrative**.)

- **Cushion**: 60 of reserves plus 90 of government securities with a 10% haircut if sold, that is, \$141M.
- **Moderate scenario**: 8% of retail deposits and 40% of market funding leave. The outflows are $540\times8\%+220\times40\%=131.2$ million dollars and the ratio is 107%: the cushion only just covers them.
- **Severe scenario**: 15% and 70%. The outflows reach \$235M and the ratio falls to 60%: the bank would have to sell loans (which cannot be sold in thirty days) or turn to the central bank.

Reverse reasoning applies here too: if the same fraction $f$ of all the unstable funding ($540+220=760$ million dollars) ran away, the cushion would be used up at $f=141/760$, that is, 18.6%. This figure says **how fast confidence can vanish** before the bank can no longer pay: a perfectly solvent bank can thus fail for lack of liquidity, which the market VaR does not see.

```python hide
reserves, securities, haircut = 60.0, 90.0, 0.10
dep, market_ = 540.0, 220.0
hqla = reserves + securities * (1 - haircut)
T3.num("liq_hqla", hqla, ".0f")
outflow_b = dep * 0.08 + market_ * 0.40
outflow_s = dep * 0.15 + market_ * 0.70
T3.num("liq_out_base", outflow_b, ".1f")
T3.num("liq_ratio_base", 100 * hqla / outflow_b, ".0f")
T3.num("liq_out_sev", outflow_s, ".0f")
T3.num("liq_ratio_sev", 100 * hqla / outflow_s, ".0f")
T3.num("liq_fstar", 100 * hqla / (dep + market_), ".1f")
```
<!--output-->
```text
NUM liq_hqla 141
NUM liq_out_base 131.2
NUM liq_ratio_base 107
NUM liq_out_sev 235
NUM liq_ratio_sev 60
NUM liq_fstar 18.6
```

> ✅ **Key takeaways.**
> - **Operational** risk is measured by frequency × severity (LDA); its tail is heavy, and a parameter $\xi$ close to or above 1 makes the mean and the extreme quantiles **unstable**.
> - A quantile at 99.9% on ten years of data is an extrapolation: we bound it, complete it with expert scenarios, and publish it with its range of uncertainty.
> - The **contribution** of an asset to the risk (Euler) is not its weight; it changes with the regime.
> - A solvent bank can run out of **liquidity**: we compare a cushion with stressed outflows, and look for the withdrawal rate that uses it up.
