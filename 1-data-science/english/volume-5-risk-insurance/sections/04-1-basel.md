## 4.1 The Basel framework

This section presents the international framework for supervising **banks**, known as "Basel" after the city that is home to the committee that writes it. We keep the essentials: the purpose of regulatory capital, the three-pillar structure, the way exposures are weighted, and above all **the internal ratings-based formula**, which we prove instead of taking it on trust. By the end, you will be able to compute the capital required for a loan portfolio from the **probabilities of default** (PD) of chapter 1 and the **losses given default** (LGD), and to say what that number guarantees... and what it does not.

### 4.1.1 Why regulatory capital

A bank lends money that it has borrowed, largely from its depositors. When a loan is not repaid, the loss is first absorbed by the bank's **capital** (the shareholders' money); once the capital is used up, it is the depositors and the creditors who lose. The shareholders, for their part, risk only their stake: they therefore have an interest in lending more, and with less capital, than is prudent for everyone else. **Regulatory capital corrects this incentive**: it imposes a minimum cushion, in proportion to the risks taken.

To set this cushion, we need to distinguish **two kinds of losses**.

> 💡 **Expected loss, unexpected loss.** On a loan portfolio, part of the loss is **predictable**: if 2% of the loans default each year on average, this cost is a **normal cost of doing business**, which the bank charges in the interest rate and sets aside in **provisions**. This is the **expected loss** (EL). An exceptional year does much worse than average: the gap between that year's loss and the expected loss is the **unexpected loss** (UL). Provisions cover the EL; **capital covers the UL**, up to a chosen confidence level.

An example worked by hand. A bank holds 1,000 loans of \$1,000 each. Each loan has a 2% probability of default over the year, and when a loan defaults, 50% of the exposure is lost on average. The expected loss is $1{,}000 \times 1{,}000 \times 0.02 \times 0.5 = 10{,}000$ dollars. But if the economy turns and 4% of the loans default, the loss is $1{,}000 \times 1{,}000 \times 0.04 \times 0.5 = 20{,}000$ dollars. The extra \$10,000 cannot be charged to customers after the fact: the bank must **already have it in reserve**. The regulator says how much: "the capital that is enough in 999 years out of 1,000", which is a quantile of the loss distribution, exactly the subject of section 3.1. The regulatory capital of banks is thus a **value at risk at 99.9% over one year, minus the expected loss**.

### 4.1.2 The three pillars and the ratios

The framework rests on three pillars.

- **Pillar 1: minimum capital requirements** for three risks: **credit** (borrowers do not repay), **market** (asset prices move), and **operational** (errors, fraud, outages; section 3.3). It sets formulas.
- **Pillar 2: supervisory review.** The bank assesses its own total capital need, **including the risks that Pillar 1 does not see** (concentration, interest rate risk in the banking book, model risk); the supervisor reviews this assessment and can ask for more.
- **Pillar 3: market discipline.** The bank **publishes** its exposures, its ratios, and its methods, so that creditors and analysts can judge.

The requirement is measured by a **ratio**: capital divided by **risk-weighted assets** (RWA). The table gives the orders of magnitude of the international framework; each country can make them stricter when it writes them into law.

| Item | Standard value | How to read it |
|----------------|----------------|--------------------------------|
| Common Equity Tier 1 (CET1) / RWA | at least 4.5% | shares and reserves: the best quality |
| Tier 1 capital / RWA | at least 6% | CET1 plus certain hybrid instruments |
| Total capital / RWA | at least 8% | plus lower-ranking instruments |
| Capital conservation buffer | 2.5% of RWA in CET1 | above the minimum; otherwise, restrictions on distributions |
| Countercyclical buffer | 0 to 2.5% of RWA, set by each country | built up when credit is booming |
| Leverage ratio | at least 3% (Tier 1 / total **unweighted** exposures) | a guardrail against overly optimistic models |
| Liquidity coverage ratio, 30 days (LCR) | at least 100% (liquid assets / net cash outflows over 30 days of stress) | survive a month of panic |
| Net stable funding ratio (NSFR) | at least 100% (available / required stable funding) | do not fund long with short |

With the conservation buffer, the bank must therefore aim for a CET1 of at least $4.5 + 2.5 = 7\%$ of its RWA, and a total of at least $8 + 2.5 = 10.5\%$. For \$100M of RWA, that makes \$10.5M of capital. The modeler's whole job is therefore to **compute the denominator**, the RWA, and to show that this calculation is right.

### 4.1.3 Risk-weighted assets

A claim of \$100 does not carry the same risk with every borrower. The framework multiplies the exposure by a **risk weight** to obtain the RWA. Two families of methods coexist.

**The standardized approach.** The weights are set by the text, by exposure class: for example a weight of **75%** for retail customers (an order of magnitude from the historical standardized approach), 100% for an unrated company, a lower weight for well-secured residential property. It is simple, and comparable from one bank to another, but **blind to the actual profile of the portfolio**: a very low-risk loan and a high-risk loan in the same class weigh the same.

**The internal ratings-based approach** (IRB). The bank estimates the risk parameters itself with its own models, after approval by the supervisor, and **the text supplies the formula** that turns them into capital. There are two levels: in the **foundation** approach, the bank estimates only the PD; in the **advanced** approach, it also estimates the LGD and the exposure at default (EAD; section 1.5). Here we meet again the three parameters of chapter 1, which become the inputs of a regulatory formula:

$$\text{RWA}=12.5\times K\times \text{EAD}, \qquad \text{minimum capital} = 8\%\times \text{RWA} = K\times\text{EAD}.$$

The factor 12.5 is simply the inverse of 8%. A risk weight of 100% therefore corresponds to $K=8\%$. It remains to find $K$.

### 4.1.4 The IRB formula, proved

The formula for $K$ is not arbitrary: it follows from a **one-factor model** due to Vasicek, which we now derive. Take a large portfolio of similar loans, with the same PD, the same LGD, and the same exposure.

> 📐 **Proof: from Vasicek to the IRB formula.**
> 1. Each borrower $i$ has a standardized "asset value" $X_i = \sqrt{\rho}\,Z + \sqrt{1-\rho}\,\varepsilon_i$, where $Z\sim\mathcal N(0,1)$ is a **systematic factor** common to all (the state of the economy) and the $\varepsilon_i\sim\mathcal N(0,1)$ are shocks **specific** to each borrower, all independent. The parameter $\rho$ is the **asset correlation**: the larger it is, the more defaults happen together.
> 2. Borrower $i$ defaults if $X_i \le c$, with $c=\Phi^{-1}(\mathrm{PD})$: this does give $P(X_i\le c)=\mathrm{PD}$.
> 3. **Conditionally** on $Z=z$, defaults are independent, with probability
> $$p(z)=P(X_i\le c\mid Z=z)=\Phi\!\left(\frac{\Phi^{-1}(\mathrm{PD})-\sqrt{\rho}\,z}{\sqrt{1-\rho}}\right).$$
> 4. For a **very granular** portfolio (many small loans), the law of large numbers, conditional on $Z$, says that the **proportion of defaults equals $p(Z)$**: only the systematic risk is left. The loss rate is $\text{LGD}\times p(Z)$.
> 5. The function $p$ is **decreasing** in $z$: the loss is large when $Z$ is small. The quantile of level $q$ of the loss therefore corresponds to $z=\Phi^{-1}(1-q)=-\Phi^{-1}(q)$:
> $$\text{loss}_q=\text{LGD}\;\Phi\!\left(\frac{\Phi^{-1}(\mathrm{PD})+\sqrt{\rho}\,\Phi^{-1}(q)}{\sqrt{1-\rho}}\right).$$
> 6. We subtract the expected loss $\text{LGD}\times\text{PD}$ (since $E[p(Z)]=\mathrm{PD}$), and with $q=99.9\%$ we obtain
> $$\boxed{K=\text{LGD}\left[\Phi\!\left(\frac{\Phi^{-1}(\mathrm{PD})+\sqrt{\rho}\,\Phi^{-1}(0.999)}{\sqrt{1-\rho}}\right)-\mathrm{PD}\right]}$$

The regulatory text imposes the value of $\rho$, which depends on the exposure class. For **other retail exposures**, the correlation goes from 16% (very low PD) to 3% (high PD) according to the formula $\rho=0.03\,w+0.16\,(1-w)$, with $w=(1-e^{-35\,\mathrm{PD}})/(1-e^{-35})$: very good borrowers are assumed to be more sensitive to the economy than borrowers who are already fragile, whose default is mostly due to individual causes. Residential mortgages have a fixed correlation of 15%, and revolving retail exposures 4%. For **corporates**, $\rho$ varies from 12% to 24% (with a constant of 50 instead of 35) and the formula adds a **maturity adjustment**: $K$ is multiplied by $\frac{1+(M-2.5)\,b}{1-1.5\,b}$ with $b=(0.11852-0.05478\ln \mathrm{PD})^2$, because a long claim is more exposed to a rating downgrade. There is no maturity adjustment for retail, and it is the **"other retail exposures"** formula that we will use for our consumer loans.

Let us check the proof instead of believing it. For a PD of 6%, the retail correlation is $\rho\approx 4.6\%$. We simulate 500,000 "years": in each one, a factor $Z$ is drawn, then the number of defaults among 50,000 loans. The loss rate (with an LGD of 100%, to isolate the mechanism) is then a random variable whose 99.9% quantile we can read.

```python hide-code
p_example = 0.06
rho_example = float(rho_other_retail(p_example))
sim_losses = vasicek_portfolio_loss(p_example, rho_example, 50000, 500000, seed=1)
q_sim = float(np.quantile(sim_losses, 0.999))
q_formula = float(k_vasicek(p_example, 1.0, rho_example)) + p_example
print("asset correlation rho       :", round(rho_example, 4))
print("simulated mean loss         :", round(float(sim_losses.mean()), 4), "(PD =", p_example, ")")
print("simulated 99.9% quantile    :", round(q_sim, 4))
print("99.9% quantile, by formula  :", round(q_formula, 4))
print("capital K, simulated/formula:", round(q_sim - float(sim_losses.mean()), 4), "/", round(q_formula - p_example, 4))
gran = {n_: round(float(np.quantile(vasicek_portfolio_loss(p_example, rho_example, n_, 500000, seed=2), 0.999)), 3) for n_ in (100, 1000, 10000)}
print("99.9% quantile by number of loans:", gran)
```
<!--output-->
```text
asset correlation rho       : 0.0459
simulated mean loss         : 0.06 (PD = 0.06 )
simulated 99.9% quantile    : 0.1823
99.9% quantile, by formula  : 0.1804
capital K, simulated/formula: 0.1223 / 0.1204
99.9% quantile by number of loans: {100: 0.22, 1000: 0.184, 10000: 0.181}
```

The simulation gives a quantile of 0.182 against 0.180 from the formula: the 1% gap comes from the **finite** size of the portfolio (50,000 loans, not infinitely many) and from simulation noise. The IRB formula is therefore exactly the quantile of an infinitely granular portfolio. This assumption has a cost: on a portfolio of 100 loans, the same quantile is about 0.220; it is 0.184 for 1,000 loans and 0.181 for 10,000. **The formula ignores concentration**: it assumes that the risk specific to each borrower is perfectly diluted. This is one of the reasons Pillar 2 exists.

![Simulated distribution of the loss rate of a homogeneous portfolio (PD 6%, asset correlation 4.6%). The expected loss is the mean of the distribution; the capital K covers the gap up to the 99.9% quantile.](figures/ch04-vasicek-loss.png)

```python hide
fig, ax = plt.subplots(figsize=(7.4, 3.6))
ax.hist(sim_losses, bins=np.linspace(0, 0.30, 90), color=style.BLUE, alpha=0.85, density=True)
avg = float(sim_losses.mean())
ax.axvline(avg, color=style.ORANGE, lw=1.4)
ax.axvline(q_sim, color=style.RED, lw=1.4)
ymax = ax.get_ylim()[1]
ax.annotate("expected loss\n%.1f%%" % (100 * avg), xy=(avg, ymax * 0.85), xytext=(avg + 0.012, ymax * 0.88), color=style.ORANGE, fontsize=9, va="center")
ax.annotate("99.9%% quantile\n%.1f%%" % (100 * q_sim), xy=(q_sim, ymax * 0.55), xytext=(q_sim - 0.075, ymax * 0.55), color=style.RED, fontsize=9, va="center", ha="left")
ax.annotate("", xy=(avg, ymax * 0.30), xytext=(q_sim, ymax * 0.30), arrowprops=dict(arrowstyle="<->", color=style.VIOLET, lw=1.2))
ax.text(0.138, ymax * 0.40, "capital K: unexpected loss", color=style.VIOLET, ha="center", fontsize=8)
ax.set_xlabel("loss rate of the portfolio over one year (LGD = 100%)")
ax.set_ylabel("density")
ax.set_xlim(0, 0.30)
fig.savefig("figures/ch04-vasicek-loss.png", dpi=200, bbox_inches="tight")
plt.close(fig)
```

> 📒 **Practice.** Workbook, chapter 4: application 4.2 (simulate the 99.9% quantile and play with granularity) and exercises 4.1 to 4.3 (the formula by hand).

### 4.1.5 Applying the formula to a loan portfolio

Let us go back to the 20,000 consumer loans of chapter 1 (one half of the sample, on which a logistic regression estimated on the other half predicted one PD per loan). The exposure at default is taken as 70% of the initial amount (an average balance), and the LGD is the average of the realized losses in `recoveries.csv`, that is 46%. A single call computes the capital of each loan:

```python
pf["k"] = k_retail(pf["pd"], LGD)             # capital per dollar of exposure, "other retail exposures" formula
pf["rwa"] = 12.5 * pf["k"] * pf["ead"]        # risk-weighted assets
```

The portfolio holds \$135.5M of exposure, with an average PD of 5.8%. Here is what the three measures say.

```python hide-code
EL = (pf["pd"] * LGD * pf["ead"]).sum()
cap = (pf["k"] * pf["ead"]).sum()
rwa_irb = pf["rwa"].sum()
rwa_std = 0.75 * EAD
obs_loss = (pf["default"] * LGD * pf["ead"]).sum()
print("exposure at default ($ million)               :", round(EAD / 1e6, 1))
print("expected loss EL ($ million | % of EAD)       :", round(EL / 1e6, 2), "|", round(100 * EL / EAD, 2))
print("loss actually suffered ($ million)            :", round(obs_loss / 1e6, 2))
print("IRB capital K x EAD ($ million | % of EAD)    :", round(cap / 1e6, 2), "|", round(100 * cap / EAD, 2))
print("IRB RWA ($ million | average weight)          :", round(rwa_irb / 1e6, 1), "|", round(100 * rwa_irb / EAD, 1), "%")
print("standardized RWA at 75% ($ million)           :", round(rwa_std / 1e6, 1))
print("capital at 8%: IRB / standardized ($ million) :", round(0.08 * rwa_irb / 1e6, 2), "/", round(0.08 * rwa_std / 1e6, 2))
```
<!--output-->
```text
exposure at default ($ million)               : 135.5
expected loss EL ($ million | % of EAD)       : 4.47 | 3.3
loss actually suffered ($ million)            : 4.3
IRB capital K x EAD ($ million | % of EAD)    : 7.44 | 5.49
IRB RWA ($ million | average weight)          : 93.0 | 68.6 %
standardized RWA at 75% ($ million)           : 101.6
capital at 8%: IRB / standardized ($ million) : 7.44 / 8.13
```

The expected loss is \$4.47M (3.3% of the exposure); on this portfolio, the loss actually suffered is \$4.30M, very close to the forecast (the model's PD is well calibrated, a point from chapter 1). **The IRB capital** is \$7.44M, or 5.5% of the exposure: this is the unexpected loss that the bank must be able to absorb on top. The average risk weight is 68.6%, **below** the 75% of the standardized approach: the RWA are \$93.0M instead of \$101.6M, and the capital at 8% is \$7.44M instead of \$8.13M. This 8.5% advantage is the **benefit of the internal model**: the bank has invested in measuring its risk, and the regulator rewards it, provided that it proves its PDs hold up (sections 1.3 and 3.4).

Three lessons stand out from the numbers.

1. **Expected loss and capital are not the same thing.** The expected loss (3.3%) is smaller than the capital (5.5%), but of the same order. Both have to be paid for: the first in the price of credit and the provisions, the second in the cost of capital.
2. **Capital rises with the PD, but much more slowly.** Multiplying all the PDs by 1.5 takes the expected loss from 3.3% to 4.95% (+50%) but the capital from 5.5% to 6.0% (+9%); with a factor of 2, the expected loss doubles (6.5%) while the capital gains only 15% (6.3%). This is the consequence of the correlation, which **decreases** with the PD: a riskier borrower is less correlated with the others. The sum "expected loss + capital" rises by 24%, then by 46%, and most of this increase comes from the expected loss: a deterioration of the portfolio is paid for mainly in provisions.
3. **The effect of the LGD is proportional.** Capital is 3.6% of the exposure with an LGD of 30%, 5.5% with 46%, and 7.2% with 60%: an error on the LGD is passed on in full. Hence the importance of recovery models and of the **requirement for a downturn LGD**: recovery losses are heavier **when** defaults are numerous, which the formula does not say.

```python hide
sens = {}
for f in (1.0, 1.5, 2.0):
    p2 = np.clip(pf["pd"] * f, 0.0003, 0.9)
    sens[f] = (float(100 * (p2 * LGD * pf["ead"]).sum() / EAD), float(100 * (k_retail(p2, LGD) * pf["ead"]).sum() / EAD))
lgd_sens = {l: float(100 * (k_retail(pf["pd"], l) * pf["ead"]).sum() / EAD) for l in (0.30, 0.46, 0.60)}
homog = float(k_retail(pf["pd"].mean(), LGD))
print("PD sensitivity (EL%, K%):", {f: (round(a, 2), round(b, 2)) for f, (a, b) in sens.items()})
print("LGD sensitivity (K%)    :", {l: round(v, 2) for l, v in lgd_sens.items()})
print("homogeneous K (mean PD) :", round(100 * homog, 2), "| rho:", round(float(rho_other_retail(pf['pd'].mean())), 4))
```
<!--output-->
```text
PD sensitivity (EL%, K%): {1.0: (3.3, 5.49), 1.5: (4.95, 5.97), 2.0: (6.48, 6.31)}
LGD sensitivity (K%)    : {0.3: 3.58, 0.46: 5.49, 0.6: 7.16}
homogeneous K (mean PD) : 5.52 | rho: 0.047
```

Our heterogeneous portfolio (5.49% of capital) is very close to a "homogeneous" portfolio in which every loan has the average PD (5.52%). The shape of $K$, which rises quickly at very low PDs and then flattens, could have suggested a larger gap; here, the two effects (very safe loans with a high correlation, risky loans with a low correlation) almost cancel out.

![Risk weight (capital × 12.5) as a function of the PD, for an LGD of 45%. The corporate curve lies above the retail curve: a higher correlation, plus the maturity adjustment (M = 2.5 years).](figures/ch04-risk-weights.png)

```python hide
ps = np.logspace(-3.3, np.log10(0.30), 120)
fig, ax = plt.subplots(figsize=(7.4, 3.8))
ax.plot(ps * 100, 12.5 * k_retail(ps, 0.45) * 100, color=style.BLUE, lw=1.8)
ax.plot(ps * 100, 12.5 * k_corporate(ps, 0.45) * 100, color=style.ORANGE, lw=1.8)
ax.plot(ps * 100, 12.5 * k_vasicek(ps, 0.45, 0.15) * 100, color=style.AQUA, lw=1.8)
ax.axhline(75, color=style.MUTED, lw=1.0, ls="--")
ax.text(0.052, 79, "standardized: 75% (retail)", color=style.MUTED, fontsize=8.5)
ax.text(2.4, 36, "retail, other exposures", color=style.BLUE, fontsize=9)
ax.text(0.06, 108, "corporates (M = 2.5 years)", color=style.ORANGE, fontsize=9)
ax.text(3.2, 255, "residential mortgages\n(correlation 15%)", color=style.AQUA, fontsize=9)
ax.set_xscale("log")
ax.set_xlabel("probability of default PD (%, log scale)")
ax.set_ylabel("risk weight (%)")
ax.set_ylim(0, 300)
fig.savefig("figures/ch04-risk-weights.png", dpi=200, bbox_inches="tight")
plt.close(fig)
```

> 📒 **Practice.** Workbook, chapter 4: application 4.1 (the IRB capital of a portfolio, from PD to risk weight) and exercises 4.4 to 4.5.

### 4.1.6 What the formula assumes, and where it goes wrong

IRB capital is a **very precise number resting on very strong assumptions**. Here they are, with the chapter that puts them to the test.

- **A single factor.** All correlations go through one factor $Z$. A real economy has different sectors, regions, and cycles; a portfolio concentrated in one sector is riskier than the formula says (Pillar 2).
- **An imposed correlation.** The text sets $\rho$; the true correlation of your portfolio is unknown, and it typically rises in a crisis (which is what the stress regime of the volume's simulated returns, `market_returns.csv`, does). A correlation of 4.6% instead of 8% does not give the same loss at the 99.9% quantile.
- **A "through-the-cycle" PD.** The formula assumes an average PD over the economic cycle; if your model predicts an **instantaneous** PD (*point in time*) that climbs in a recession, the capital required **rises just when capital is scarce**: this is **procyclicality**. The countercyclical buffer and smoothed PDs are responses to it. Application 4.3 of the workbook measures it on the 80 quarters of `macro_default_rates.csv`.
- **An infinitely granular portfolio.** We have seen that 100 loans change the quantile a lot.
- **A single horizon and a single level.** 99.9% over one year is a convention. A quantile says nothing about the loss **beyond** it: this is the limitation of value at risk that the expected shortfall of section 3.1 corrects.
- **Estimated parameters.** PD, LGD, and EAD are estimates with their own uncertainty; capital inherits it (a 20% error on the LGD is a 20% error on the capital). Their **validation** (PD calibration, backtesting) is a requirement of the framework: section 1.3 and section 3.4.

> 📒 **Practice.** Workbook, chapter 4: application 4.3 (the procyclicality of capital, measured over 80 quarters).

> ⚠️ **Pitfall.** Saying "our capital is \$7.4M, so we are 99.9% safe" is wrong. What it means is that **if the one-factor model is exact, with these PDs, these LGDs, and these correlations**, the loss will exceed the sum "expected loss + capital" in only one year out of a thousand. Each "if" is a source of model risk. The regulator knows this; that is why the framework adds **floors** (section 4.4), a **leverage ratio** that depends on no model, and Pillar 2.

> ✅ **Key takeaways.**
> - Capital covers the **unexpected loss** (99.9% quantile minus expected loss); provisions cover the expected loss.
> - $\text{RWA}=12.5\,K\,\text{EAD}$ and the minimum capital is 8% of the RWA (plus the buffers).
> - The IRB formula is the quantile of an infinitely granular portfolio in a **one-factor model**: $K=\text{LGD}\,[\Phi((\Phi^{-1}(\mathrm{PD})+\sqrt\rho\,\Phi^{-1}(0.999))/\sqrt{1-\rho}) - \mathrm{PD}]$; it can be proved, and checked by simulation.
> - On our loan portfolio: expected loss 3.3%, capital 5.5%, risk weight 68.6% against 75% in the standardized approach.
> - Capital rises more slowly than the PD, is proportional to the LGD, and depends on the imposed correlation: a precise number, strong assumptions.
