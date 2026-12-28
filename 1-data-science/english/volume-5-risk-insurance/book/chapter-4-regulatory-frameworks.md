# Chapter 4: Regulatory Frameworks

> "Capital is not a rainy-day reserve: it is the price of survival on the days when everything goes wrong."

The first three chapters taught you to **put a number on a risk**: a probability of default (chapter 1), an insurance price and an insurance reserve (chapter 2), an extreme loss at a given level (chapter 3). This chapter answers a question that every modeler in this field asks sooner or later: **who imposes these numbers, who checks them, and why?** A bank and a mutual insurer are not companies like any other. They hold other people's money, they promise to give it back or to pay a claim **years later**, and their failure costs a great deal to people who have no way of seeing it coming. The authorities therefore set rules: how much **capital** to hold against the risks taken, **how to measure** those risks, and **what to publish**.

The bank and the mutual insurer in this book are fictional: no entity, no regulator, and no particular country appears here. We study **international frameworks**, through their logic and their formulas: the Basel framework for banks, a Solvency II-type regime for insurers, the accounting standards IFRS 9 and IFRS 17, the principles of Takaful (insurance based on mutual sharing, compliant with Islamic finance), and the fight against money laundering. For each one the goal is the same: that you know **what the text measures, which assumptions it hides, how to compute it on an example, and what it deliberately leaves out**.

> ⚠️ **This chapter is not advice.** Nothing in this chapter is legal, accounting, or financial advice. Regulatory texts change, the way they are written into law varies from one country to another, and the numerical values we use (coefficients, thresholds, correlation matrices) are **illustrative values** or orders of magnitude, based on the state of the texts as we know it at the time of writing (2026). For any real decision, **read the text in force in your jurisdiction** and have your calculations validated by the people responsible. The same caution applies to the optional chapters.

## The path through this chapter

- **4.1 The Basel framework**: why there is regulatory capital, the three pillars, risk-weighted assets, and the **internal ratings-based formula**, proved from a one-factor model, checked by simulation, then applied to the loan portfolio of chapter 1.
- **4.2 The Solvency framework**: an insurer's "economic" balance sheet, the best estimate and the risk margin, the **solvency capital requirement** aggregated with a correlation matrix, and what this aggregation is worth.
- **4.3 Principles of Takaful**: insurance through mutual risk sharing, its two funds, its governance, and what changes (and does not change) for the modeler.
- ➕ **4.4 IFRS 17, finalized Basel III, and the national landscape**: how an insurance contract enters the accounts, a capital floor that limits internal models, and how to approach a national framework **without naming it**.
- ➕ **4.5 Takaful and Islamic finance**: the underwriting surplus, the wakala and mudaraba models compared on data, the deficit and the interest-free loan, and the usual contracts of Islamic finance.
- ➕ **4.6 Anti-money laundering and fraud analytics**: rules, graphs, anomaly detection, and supervised learning on simulated transactions, with the alert workload each one creates.

Each section can be read on its own for its main idea; the calculations reuse the models of the previous chapters without depending on them: **everything is recomputed here**.

> 📦 **Data for this chapter.** Three **simulated** sets of data, with a known truth (see the introduction to the volume): `consumer_loans.csv` (40,000 loans, 12-month default) and `recoveries.csv` (realized losses on 6,000 defaults) for bank capital; `takaful_funds.csv` (three funds followed over fifteen years: contributions, claims, management fees, investment return) for the Takaful section; `aml_transactions.csv` (110,000 transactions on 3,000 accounts), `aml_accounts.csv`, and `aml_truth.csv` for money laundering. The suspicious schemes in this last set are **programmed**, and so sharper than in reality: the performance we measure is **optimistic**, and the text says so each time.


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


> 📒 **Practice.** Workbook, chapter 4: application 4.2 (simulate the 99.9% quantile and play with granularity) and exercises 4.1 to 4.3 (the formula by hand).

### 4.1.5 Applying the formula to a loan portfolio

Let us go back to the 20,000 consumer loans of chapter 1 (one half of the sample, on which a logistic regression estimated on the other half predicted one PD per loan). The exposure at default is taken as 70% of the initial amount (an average balance), and the LGD is the average of the realized losses in `recoveries.csv`, that is 46%. A single call computes the capital of each loan:

```python
pf["k"] = k_retail(pf["pd"], LGD)             # capital per dollar of exposure, "other retail exposures" formula
pf["rwa"] = 12.5 * pf["k"] * pf["ead"]        # risk-weighted assets
```

The portfolio holds \$135.5M of exposure, with an average PD of 5.8%. Here is what the three measures say.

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


Our heterogeneous portfolio (5.49% of capital) is very close to a "homogeneous" portfolio in which every loan has the average PD (5.52%). The shape of $K$, which rises quickly at very low PDs and then flattens, could have suggested a larger gap; here, the two effects (very safe loans with a high correlation, risky loans with a low correlation) almost cancel out.

![Risk weight (capital × 12.5) as a function of the PD, for an LGD of 45%. The corporate curve lies above the retail curve: a higher correlation, plus the maturity adjustment (M = 2.5 years).](figures/ch04-risk-weights.png)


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


## 4.2 The Solvency framework

An insurer is not a bank. It collects premiums **before** it knows the cost of what it has promised, and it pays some claims **ten years** later. Its debts are not deposits but **commitments to policyholders**, whose value depends on probability distributions (chapter 2). The regimes that supervise insurers take this difference into account. We take as our reference the so-called "Solvency II-type" regimes, originally designed for a large regional group of countries and used as a model elsewhere: they are **risk-based**, and it is their logic that we want to understand. By the end of this section, you will be able to build an **economic balance sheet**, compute a **risk margin** and a **solvency capital requirement** (SCR) by aggregating modules, and discuss what that aggregation is worth.

### 4.2.1 Three pillars, as for banks

The structure recalls that of the Basel framework (section 4.1), but the content is that of insurance.

- **Pillar 1: quantitative requirements.** How to value the **technical provisions**, which **own funds** are admissible, and how much is needed: a **solvency capital requirement** (SCR) and a lower threshold, the **minimum capital requirement** (MCR).
- **Pillar 2: governance and supervision.** A risk management system, four **key functions** (risk management, compliance, internal audit, actuarial function), and an internal assessment of risks and solvency, the **ORSA** (*own risk and solvency assessment*), which looks forward and includes stress scenarios (section 3.2).
- **Pillar 3: transparency.** **Reports** to the supervisor (periodic quantitative statements) and a public report on solvency and financial condition.

The founding principle is that of **economic valuation**: everything is valued **at market value or at a value consistent with the market**, commitments included, and risk is measured by the loss of **own funds** that is possible over one year.

### 4.2.2 The economic balance sheet

In the traditional accounting balance sheet, assets and reserves are recorded at prudent, often historical, values. In the **economic balance sheet**, assets are at market value and commitments at the **present value of expected future cash flows**, plus a margin for risk. Own funds are what is left:

$$\text{own funds} = \text{assets} - \text{technical provisions} - \text{other liabilities},$$

$$\text{technical provisions} = \text{best estimate} + \text{risk margin}.$$

For our fictional mutual insurer, suppose \$1,270M of assets, a best estimate of \$900M, and a risk margin that we compute below (\$36.5M); with no other liabilities, own funds amount to $1{,}270 - 900 - 36.5 = 333.5$ million dollars. The question of Pillar 1 is whether \$333.5M is **enough**.

Not all own funds are equal. The regime sorts them into three **tiers** according to their ability to absorb a loss, including in a winding-up: tier 1 (share capital, reserves: the best quality), tier 2 (long-term subordinated debt), tier 3 (for example deferred tax assets). **Quantitative limits** prevent the SCR from being covered with lower-quality items; we ignore them, and speak of "eligible own funds" without distinguishing the tiers.

### 4.2.3 Best estimate and risk margin

The **best estimate** is the **probability-weighted average** of future cash flows, discounted with a risk-free yield curve. Neither the central scenario nor a prudent scenario: the **expected value**. An example worked by hand, on a line of business in run-off. Three scenarios of claim payments over three years (in \$ million):

| Scenario | Probability | Year 1 | Year 2 | Year 3 |
|---|---|---|---|---|
| Favorable | 50% | 60 | 30 | 10 |
| Central | 30% | 70 | 40 | 15 |
| Adverse | 20% | 90 | 60 | 30 |
| **Expected cash flow** | | $0.5\cdot60+0.3\cdot70+0.2\cdot90=69$ | $39$ | $15.5$ |

With a discount rate of 2%, the best estimate is $69/1.02+39/1.02^2+15.5/1.02^3\approx 119.7$ million dollars, whereas the favorable scenario alone would give \$97.1M. This reserve is exactly what the methods of chapter 2 look for (chain ladder, Mack, bootstrap: section 2.5): chain ladder provides an **expected value** of future payments, the bootstrap their **dispersion**.

The **risk margin** pays a hypothetical buyer who would have to **carry the portfolio until it has run off**: the buyer must tie up capital while the commitments run off, and this capital has a cost. It is computed with the **cost of capital** method:

$$\text{RM}=c\sum_{t\ge0}\frac{\text{SCR}_t}{(1+r_{t+1})^{t+1}},$$

where $\text{SCR}_t$ is the capital required for the portfolio remaining at date $t$ and $c$ is the cost-of-capital rate, set by the text (6% in the regime's original calibration, a value that later revisions have lowered; to be checked in the text in force). Suppose the capital required for the mutual insurer's portfolio declines over five years as 100%, 70%, 45%, 25%, and 10% of its initial level (\$253.8M, computed just below), with discounting at 2%. The discounted sum is $253.8\times2.399\approx 608.9$, and the risk margin is $0.06\times608.9\approx 36.5$ million dollars. The more slowly the portfolio runs off, the larger the margin: **long-tail lines cost more in risk margin**.

### 4.2.4 The solvency capital requirement

The SCR is calibrated so that the insurer **survives, with a probability of 99.5%, a one-year shock**: it is the value at risk at 99.5% over one year of the own funds (section 3.1). Computing a quantile of the overall result would require a full internal model; the **standard formula** proceeds **module by module** and then aggregates.

Each module measures the loss of own funds that a calibrated shock would cause: **market** (equities, interest rates, property, credit spreads, currencies), **counterparty default** (reinsurers, banks), **life underwriting**, **health underwriting**, **non-life underwriting** (premiums and reserves, catastrophes). In our example, the charges are, in \$ million: market 110, default 20, life 30, health 45, non-life 140. Their sum is \$345M, but the modules are not **perfectly correlated**: a storm has nothing to do with a bad year on the stock market. We therefore aggregate them with a **correlation matrix** $R$:

$$\text{BSCR}=\sqrt{\sum_{i,j} R_{ij}\,\text{SCR}_i\,\text{SCR}_j}=\sqrt{c^\top R\,c}.$$

Here is the example matrix (values of the order of those in the standard formula, **given as an illustration**; for example, the original standard formula uses 0, not 0.5, between health and non-life, to be checked in the text in force):

| | market | default | life | health | non-life |
|---|---|---|---|---|---|
| market | 1 | 0.25 | 0.25 | 0.25 | 0.25 |
| default | 0.25 | 1 | 0.25 | 0.25 | 0.5 |
| life | 0.25 | 0.25 | 1 | 0.25 | 0 |
| health | 0.25 | 0.25 | 0.25 | 1 | 0.5 |
| non-life | 0.25 | 0.5 | 0 | 0.5 | 1 |

A calculation by hand on **two** modules makes the formula concrete: market (110) and non-life (140), correlation 0.25. We obtain

$$\sqrt{110^2+140^2+2\times0.25\times110\times140}=\sqrt{12{,}100+19{,}600+7{,}700}=\sqrt{39{,}400}\approx198.5$$

million dollars, against a sum of \$250M: **diversification** removes \$51.5M. With the five modules, the calculation takes one line.


```python
charges = np.array([110, 20, 30, 45, 140.])         # $ million: market, default, life, health, non-life
bscr = aggregate(charges, corr)                      # square root of c' R c
```

The result is a basic SCR of \$241.8M for a sum of \$345M: diversification removes **\$103.2M**, almost 30%. We add the capital for **operational risk** (\$12M here); the full text would also include an adjustment for the loss-absorbing capacity of technical provisions and deferred taxes, which we leave out: the **SCR is \$253.8M**. The **solvency ratio** is the ratio of eligible own funds to the SCR: $333.5/253.8 \approx 131.4\%$. Above 100%, the requirement is met; below, the supervisor asks for a recovery plan.

![From the total of the modules to the solvency capital requirement: diversification between modules removes about 30% of the sum of the charges; operational risk is added on top. The line marks the eligible own funds of the fictional mutual insurer.](figures/ch04-scr-waterfall.png)


> 📒 **Practice.** Workbook, chapter 4: application 4.4 (aggregate the modules and measure diversification) and exercise 4.6 (an SCR with three modules, by hand).

### 4.2.5 What is aggregation by correlations worth?

The square root of a quadratic form is not arbitrary: it is **exact** in one precise case.

> 📐 **When the aggregation formula is exact.** If the losses of the modules follow a **multivariate normal** distribution, with correlations $R$ and standard deviations $\sigma_i$, the total loss is normal, with standard deviation $\sqrt{\sigma^\top R\,\sigma}$. Its 99.5% quantile is $z\sqrt{\sigma^\top R\,\sigma}$ with $z=\Phi^{-1}(0.995)\approx2.576$. Now the charge of each module is its own 99.5% quantile: $\text{SCR}_i=z\,\sigma_i$. So the quantile of the total loss is $\sqrt{c^\top R\,c}$ with $c_i=z\sigma_i$, which is exactly the aggregation used in the standard formula.

But insurance risks are not normal. To measure the gap, we simulate the five modules under three assumptions, **forcing each one to have the same stand-alone charge** (the same 99.5% quantile, hence the same 110, 20, 30, 45, 140):

```text
standard formula (square root of c' R c)      : 241.8
normal margins, Gaussian copula               : 242.1
skewed margins, Gaussian copula               : 220.1
normal margins, Student t copula              : 260.9
```

Under the normal assumption, the simulation (\$242.1M) recovers the formula (\$241.8M), up to simulation error. With **skewed** margins (as claims are), the total loss at the 99.5% quantile is **smaller**: \$220.1M. The large losses of each module are rare and do not happen at the same time, and the formula would be **conservative**. But with **tail dependence** (a Student t copula with 4 degrees of freedom, which makes the modules **collapse together** in extreme situations), the loss rises to \$260.9M: the formula would be **too low**, by about 8%. The aggregation formula is **neither conservative nor imprudent by nature**; that depends on the tails and on tail dependence, which linear correlation does not measure (copulas: Volume II, section 6.6; subadditivity of value at risk: section 3.1).

> 📒 **Practice.** Workbook, chapter 4: exercise 4.8 (the total loss as a function of the copula's degrees of freedom).

This is precisely the reason for **internal models**: an insurer who believes that its portfolio has a profile very different from the one the standard formula was calibrated on can propose its own model, subject to the supervisor's approval and to validation requirements (section 3.4). An internal model is richer, but it carries additional **model risk**.

### 4.2.6 MCR, intervention levels, and ORSA

The **MCR** is a lower threshold: below it, the insurer's license is at stake. It is computed with a simpler linear formula, bounded by a corridor of **25% to 45% of the SCR** (and by an absolute floor), which here gives a range of \$63.5M to \$114.2M. The intervention levels are gradual:

| Situation | Typical consequence |
|----------------|----------------------------------------|
| Own funds ≥ SCR | normal situation, routine supervision |
| MCR ≤ own funds < SCR | recovery plan to be submitted to the supervisor within a short deadline |
| Own funds < MCR | the most severe measures: restrictions on business, withdrawal of the license if the situation does not recover |

Back to our mutual insurer. A market shock of \$100M on its assets brings own funds down to \$233.5M and the ratio to **92%**: the SCR is breached, the MCR is not. A shock of \$150M brings the ratio down to **72%** (own funds, \$183.5M, stay above the MCR corridor). The role of the **ORSA** is precisely **not to wait for the crisis**: the mutual insurer computes these shocks beforehand, with scenarios specific to its portfolio (section 3.2), tells the supervisor what it would do (reduce risk, raise capital, buy reinsurance: chapter 6), and checks that its actual risk profile is consistent with the assumptions of the standard formula.

> 📒 **Practice.** Workbook, chapter 4: application 4.5 (risk margin by run-off pattern, ratio after shocks) and exercise 4.7 (a risk margin by hand).

> ⚠️ **Pitfall: a ratio is a quotient.** A ratio of 131% can fall because own funds fall **or** because the SCR rises (the same market shock worsens both). Always track the two terms, and remember that own funds depend on a **best estimate** that chapter 2 showed to be uncertain: a reserve underestimated by 5% gives the ratio points it does not deserve.

> ✅ **Key takeaways.**
> - A Solvency II-type regime is based on an **economic balance sheet**: assets at market value, technical provisions = **best estimate** (discounted expected value) + **risk margin** (cost of capital on the future capital required).
> - The **SCR** is the loss of own funds at **99.5% over one year**; the standard formula computes modules and aggregates them with $\sqrt{c^\top R\,c}$ (here: \$345M in total, \$241.8M aggregated, \$253.8M with operational risk).
> - The aggregation is exact for **normal** losses; for skewed losses it can be conservative, for dependent tails it can fall short. An **internal model** or a margin of judgment answers this limitation, at the price of model risk.
> - The ratios have **intervention levels** (SCR, then MCR); the ORSA makes the insurer examine **before** the crisis what it would do.
> - Chapters 2 and 3 are the **inputs** of this framework: reserves (2.3, 2.5), risk measures (3.1), scenarios (3.2), validation (3.4).


## 4.3 Principles of Takaful

**Takaful** is a form of insurance designed to respect the principles of Islamic finance. The Arabic word means **mutual guarantee**: people commit to helping one another when a loss occurs, by means of a common fund. This section presents the principles, the two-fund structure, the governance, and what changes for the modeler. It requires no religious knowledge: we describe an **organization** and its financial consequences, as professional texts and operators describe them, while pointing out that **practices vary from one country, one school of law, and one supervisory board to another**.

### 4.3.1 Why a "different" insurance

Three prohibitions structure Islamic finance, and the first two bear directly on conventional insurance as specialists in this law understand it.

- ***Riba***: interest, that is, a gain drawn from the mere lending of money. A large part of a conventional insurer's investments (bonds, interest-bearing deposits) is therefore ruled out.
- ***Gharar***: excessive uncertainty about the object or the price of an exchange. In conventional insurance, the policyholder pays a certain premium against an uncertain compensation, which is analyzed as an exchange tainted by uncertainty.
- ***Maysir***: gambling, that is, a gain that depends only on luck.

Takaful responds by **changing the nature of the contract**. Participants do not **sell** a risk to a company; they **pay a contribution**, understood as a **donation** (*tabarru'*) to a common fund, meant to compensate those among them who suffer a loss. The uncertainty is no longer that of a commercial exchange but that of an **act of mutual help**; the company that manages the fund is not the insurer but an **operator** paid for its management. The money is invested in compliant assets (no interest, no prohibited activities).

### 4.3.2 Two funds, two logics

The whole mechanism rests on keeping two pools of assets separate.

![The two funds of Takaful. The participants' contributions feed the participants' fund, which pays the claims; the operator is paid for its management and, when there is a deficit, advances an interest-free loan.](figures/ch04-takaful-funds.png)


- The **participants' fund** receives the contributions, pays the claims, holds the technical reserve, and receives the income from its investments. **It belongs collectively to the participants**: the operator is neither its owner nor its debtor.
- The **operator's fund** (or shareholders' fund) holds the capital of the management company. The operator receives a **remuneration**: an agency fee (**wakala**, from the word for "mandate"), a share of the investment profit (**mudaraba**, a partnership in which one side brings the capital and the other the work), or a combination of the two (hybrid model). Section 4.5 details these models and computes them on data.

What happens when the participants' fund is no longer enough, that is, when claims exceed the contributions and the reserve? In the most common model, **participants are not called on to pay more** (other arrangements exist, depending on the operator): the operator advances the fund an **interest-free loan** (*qard hasan*), repaid out of future surpluses. And when the fund produces a surplus? It goes back **to the participants**, as a reduction in the contribution or as a distribution, or it is kept in reserve, according to the operator's rules as approved by its supervisory board; **never directly to the operator**, as it would to a commercial insurer that keeps the underwriting result.

A minimal calculation helps fix ideas. A fund receives 1,000 of contributions and pays 700 of claims. With a wakala model at 20%, the operator takes 200; the **underwriting surplus** is $1{,}000-700-200=100$ (before investments), shared between participants and reserve. If the claims had been 850, the deficit would be 50: the operator lends 50 to the fund, which will repay it out of its future surpluses.

### 4.3.3 Sharia governance and investments

For a product to be recognized as compliant, a **Sharia supervisory body** (a board of scholars in Islamic law) approves the **contracts**, the **marketing documents**, the **investment policy**, and the **rules for sharing the surplus**; an **audit** then checks that they are applied. Investments are **screened**: no interest-bearing debt, no excluded sectors (alcohol, gambling, weapons, depending on the standards adopted), with **thresholds** on the level of debt and the share of non-compliant income. These thresholds **vary with the standards** each operator follows: we quote none of them.

**Reinsurance** has its equivalent, **retakaful**: a Takaful operator protects itself with a retakaful operator, with the same sharing logic.

### 4.3.4 Comparing commercial insurance, mutual insurance, and Takaful

| | Commercial insurance | Mutual insurance | Takaful |
|---|---|---|---|
| Who bears the risk? | the company (shareholders) | all the members | all the participants (common fund) |
| Nature of the payment | premium (price of the risk transfer) | contribution (sometimes adjustable) | contribution (tabarru'), a donation to a fund |
| Underwriting result | goes to the shareholders | to the members (refunds, reserves) | to the participants (reduction, distribution, reserves) |
| Role of the management company | insurer | mutual insurer | operator paid for its management |
| Investments | all authorized types | all authorized types | compliant assets only |
| Specific governance | board, key functions | members' general meeting | + Sharia supervisory board and audit |
| Deficit | the insurer's capital | supplementary call or reserves | interest-free loan from the operator, repaid later |

> 💡 **What changes for the modeler, and what does not.** The **actuarial mathematics of chapter 2 applies unchanged**: we model frequency and severity, build a **pure premium**, set reserves with chain ladder, measure risk with a value at risk. What changes comes down to **three things**: *who owns the surplus* (and so who benefits from better pricing), *who bears the deficit* (and so how the operator's capital and the need for a loan are computed), and *which assets are allowed* (and so which yield curve feeds the discounting). Section 4.5 puts numbers on the first point and the second.

On the prudential side, Takaful operators are generally subject to a solvency regime, but **the way capital requirements are applied to the two funds** (does the participants' fund have its own capital? must the operator cover its deficit?) **depends on each jurisdiction**: we will say no more about it, and invite you to read the local text.

> ⚠️ **Pitfall: confusing the roles.** The operator does not own the contributions. In a simulation model, mixing the two funds (for example computing "the company's" result as contributions minus claims) amounts to describing commercial insurance. Keep **two separate accounts**, and never let the interest-free loan disappear: it is a debt of the fund to the operator.

> 📒 **Practice.** Workbook, chapter 4: exercise 4.10 (the fee level that balances the operator) and application 4.7 (compare the models on one fund).

> ✅ **Key takeaways.**
> - Takaful replaces the premium/compensation exchange with a **contribution to a common fund** (tabarru') managed by a **paid operator**; it rules out interest, excessive uncertainty, and gambling.
> - Two separate pools of assets: the **participants' fund** (contributions, claims, surplus) and the **operator's fund**; a deficit is filled by an **interest-free loan**, a surplus goes back to the participants or to the reserves.
> - A **Sharia body** approves contracts and investments; investments are screened.
> - For the modeler, the **actuarial technique is identical**; the difference lies in who owns the surplus, who covers the deficit, and which assets are allowed.
> - Actual practices vary: read the local text and the opinion of the local governance body.


## 4.4 ➕ Going further: IFRS 17, finalized Basel III, and the national landscape

> 🧭 **Optional section.** It extends sections 4.1 and 4.2 with three pieces of the landscape: how an insurance contract **enters the accounts** (IFRS 17, with its counterpart IFRS 9 for banks), the **capital floor** that bounds internal models (the finalization of Basel III, sometimes called "Basel IV"), and how to **find your way in a national framework** when nobody hands you the text. As everywhere in this chapter: orders of magnitude and logic, **to be checked in the texts in force**.

### 4.4.1 IFRS 17 on one page

For years, the international accounting standard on insurance contracts (IFRS 4) let each country keep its own practices: two insurers with identical contracts could publish results that could not be compared. **IFRS 17**, applied since 2023 in the countries that follow these standards, sets a single model. Its idea is simple to state:

> 💡 **The idea of IFRS 17.** An insurer does not earn its margin **on the day it sells** the contract, but **over the time during which it provides the coverage**. At the outset, we measure what the group of contracts should cost (discounted future cash flows, plus an adjustment for non-financial risk); if the premiums exceed this cost, the difference is not an immediate profit: it is stored in a **contractual service margin** (CSM), which is **released to profit as the service is provided**. If the cost exceeds the premiums, the contract is **onerous** and **the loss is recognized immediately**.

The ingredients, in order:

- The **fulfillment cash flows**: the present value of expected future cash flows (premiums, claims, expenses; this is the best estimate of section 4.2) plus a **risk adjustment**, which pays for non-financial uncertainty (it is not computed like the risk margin of section 4.2; each insurer chooses its method and must disclose the confidence level it implies).
- The **CSM**: premium received minus fulfillment cash flows at inception. It cannot be negative.
- The **release** of the CSM by **coverage units**: a share equal to the coverage provided over the period divided by the total coverage remaining.
- A **general model** (building blocks), a **simplified premium allocation approach** (allowed in particular for coverage of one year or less), and a **variable fee approach** for contracts with direct participation.
- A **presentation** of the income statement in two tiers: an **insurance service result** (insurance revenue minus service expenses) and a **financial result**.

**Worked by hand.** A group of contracts with three years of coverage collects 100 of premiums at the start. Expected claims have a present value of 70, and the risk adjustment is 8 (to keep the calculation readable, we take a zero discount rate, which the standard obviously does not allow). The fulfillment cash flows are therefore $70+8=78$ and the initial CSM is $100-78=22$. If coverage is constant, the CSM is released in thirds: $22/3\approx7.33$ per year. Each year, the **insurance revenue** is the sum of three items: the expected claims released ($70/3\approx23.33$), the risk adjustment released ($8/3\approx2.67$), and the CSM released ($7.33$), that is $33.33$: exactly one third of the premium, as in traditional accounting. If the year's claims are as expected (23.33), the service result is $33.33-23.33=10$ every year.

What changes is the treatment of **bad news**. Suppose that the claims of the first year are 28 instead of 23.33 (an experience variance of 4.67, which hits the result **immediately**), and that at the end of the year the present value of **future** claims is revised by 6. This second variance concerns **future** service: it **adjusts the CSM** (which goes from 14.67 to 8.67) instead of going through profit or loss, and will be released over the two remaining years. The table computed below traces it.

```text
initial CSM: 22.0 | release without surprises: 7.33 per year
insurance revenue per year (expected claims + adjustment + CSM): 33.33
 year  opening CSM (after adjustment)  CSM release
    1                           22.00         7.33
    2                            8.67         4.33
    3                            4.33         4.33
total CSM released: 16.0 = 22 - 6
onerous variant (expected claims 95): immediate loss of 3.0 ; CSM = 0
```

Year 1 takes the surprise of 4.67 straight to the result (revenue stays at 33.33 but claims expenses are 28), while the revision of 6 reduces the CSM and **spreads** its effect over years 2 and 3: the release is now only 4.33 per year instead of 7.33. Results are thus **smoothed** for future variances, but **never for past ones**. As for the onerous contract (expected claims of 95, hence fulfillment cash flows of 103 for a premium of 100), it produces a **loss of 3 on day one**, with no CSM.

> ⚠️ **Pitfall: the CSM is not a prudential reserve.** It is not there to absorb past bad news. It represents a **future**, unearned profit, and it shrinks or is used up when assumptions about the future change. A CSM that melts away is not an accounting incident: it is the signal that the pricing assumptions (chapter 2) were too optimistic.

For the modeler, IFRS 17 moves the work of projection to **groups of contracts** (by portfolio, by expected profitability, by year of issue), requires documented **discounted cash flows** and **risk adjustments**, and brings the actuarial and accounting teams closer together: the assumptions that section 2.2 uses for pricing, section 2.5 for reserving, and section 4.2 for the economic balance sheet **must now be consistent**.

### 4.4.2 IFRS 9 and how it relates to capital

**IFRS 9**, the standard that governs financial instruments (and therefore loans), requires provisions for **expected credit losses** (section 1.5): twelve months of losses for healthy loans, **lifetime losses** for those whose risk has deteriorated sharply. This "accounting expected loss" has a cousin, the **regulatory expected loss** of the IRB formula (PD × LGD × EAD). The two look alike but differ in their conventions: the first is **forward-looking and adjusted to current conditions** (*point in time*), the second is computed with **through-the-cycle** parameters, and the regulatory LGD is that of a downturn. The prudential framework **compares** the two: if accounting provisions are **lower** than the regulatory expected loss, the difference is deducted from capital; if they are higher, the excess can, within a certain limit, be added to it. Remember one rule of prudence: **do not mix the two expected losses in the same report** without saying which one you are using.

### 4.4.3 Finalized Basel III and the capital floor

After the financial crisis of 2007-2008, the framework was strengthened in stages (quality and quantity of capital, buffers, leverage ratio, liquidity ratios: section 4.1) and then **finalized** by a set of reforms sometimes nicknamed "Basel IV" in the press, whose main elements are, to our knowledge:

- a **revised standardized approach**, more risk-sensitive (weights that depend on credit quality and on the nature of the security);
- **restrictions on internal models**: some exposure classes can no longer be treated under IRB, and **floors** apply to certain parameters;
- the **removal of the 1.06 scaling factor** that Basel II applied to risk-weighted assets computed under IRB;
- an **output floor**: a bank's risk-weighted assets cannot fall below **72.5%** of what they would be under the standardized approach;
- revisions to market risk, counterparty credit risk, and operational risk, whose timetable **varies across jurisdictions**.

The floor is the easiest to illustrate. It applies to all of the bank's risk-weighted assets; to show how it works, imagine a bank specializing in the **very good borrowers** of our portfolio (those whose PD is below 2%).

```text
loans with PD < 2%: 5383 | exposure ($ million): 30.98
IRB RWA ($ million)          : 14.82 (average weight 47.8 %)
standardized RWA ($ million) : 23.23
72.5% floor ($ million)      : 16.84
RWA retained ($ million)     : 16.84 | increase due to the floor: 13.7 %
whole portfolio: IRB 93.0 | floor 73.7 -> floor not binding
```

For these 5,383 very good loans, the internal model gives an average weight of 47.8%, against 75% in the standardized approach; the 72.5% floor brings it up to $0.725\times 75\% = 54.4\%$. Risk-weighted assets go from \$14.8M to \$16.8M: the floor **raises risk-weighted assets by 13.7%** and cancels almost a quarter of the advantage of the internal model (\$2.0M out of \$8.4M). On the whole portfolio, by contrast, it plays no role (\$93.0M under IRB against a floor of \$73.7M): the portfolio mixes borrowers of very different quality, and the correlation that decreases with the PD (section 4.1) means that the internal model falls well below the standardized approach only for **good** borrowers. The floor is therefore **a policy choice**: it limits the gap between banks that use internal models and those that use the standardized approach, at the price of capital that is less sensitive to risk.

### 4.4.4 Finding your way in a national framework

Your real work will take place in a particular jurisdiction. This book deliberately names no country; it is better to give you **the questions to ask** than false certainties. In almost every country, three or four institutions share the field:

- a **banking supervisor** (often the **central bank** or a body attached to it): it licenses banks, receives their ratios, and reviews their internal models;
- an **insurance supervisor**: it licenses insurers, sets the reserving and solvency rules, and receives actuarial reports;
- a **markets authority** (financial disclosure, savings products);
- a **financial intelligence unit**, which receives suspicious activity reports (section 4.6).

> 🧭 **The modeler's list of questions.** Before modeling for a national framework, ask: (1) *Which texts apply to my entity* (bank, insurer, Takaful operator, member of a group)? (2) *Is the capital regime a version of Basel, of Solvency II, or a simpler regime based on flat ratios?* (3) *Which accounting standards apply to my accounts, and from what date?* (4) *Who validates my models, and which documents must be filed (documentation, independent validation, backtesting: section 3.4)?* (5) *Which periodic reports (ratios, actuarial reports, internal assessment), and with what deadlines?* (6) *Which reporting thresholds (cash, suspicion)?* (7) *Which specific rules apply to Takaful?*

A simple national framework (flat ratios, no internal model) does not remove your responsibility: it **moves** the model risk from the bank to the regulator, and the modeler's work toward **documentation** and **traceability**. In every case, what the supervisor expects of you fits in four words: **document, validate, version, reproduce** (Volume IV, chapter 4).

> 📒 **Practice.** Workbook, chapter 4: application 4.6 (the CSM of a group of contracts, step by step) and exercise 4.9.

> ✅ **Key takeaways.**
> - **IFRS 17**: the margin of an insurance contract is **stored** in the CSM and **released** with the service provided; a loss on an onerous contract is **immediate**; a variance about the **future** adjusts the CSM, a variance about the **past** goes through profit or loss.
> - **IFRS 9**: accounting expected loss (forward-looking) ≠ regulatory expected loss (through the cycle); do not confuse them.
> - **Finalized Basel III**: a revised standardized approach, restrictions on internal models, and a **floor at 72.5%** of standardized risk-weighted assets; in our example, it raises the risk-weighted assets of very good borrowers by 13.7% (almost a quarter of the advantage of the internal model) and plays no role on the whole portfolio.
> - You discover a national framework **by asking questions**; documentation, validation, and traceability are always required.


## 4.5 ➕ Takaful and Islamic finance: the surplus, the wakala and mudaraba models

> 🧭 **Optional section.** Section 4.3 presented the organization of Takaful. This one does the **accounts**: how the operator is paid, what becomes of the surplus, how a deficit is filled, and what this changes for each of the two sides. The parameters (20% fee, 30% of the profit, 70% of the surplus distributed) are **illustrative values**: real contracts set them differently and have them approved by their supervisory board. The section ends with an overview of the usual contracts of Islamic finance.

### 4.5.1 The underwriting surplus

The **underwriting surplus** (or underwriting result of the fund) is the difference between what the participants' fund **receives** and what it **pays out** over the year:

$$\text{surplus}=\underbrace{\text{contributions}}_{\text{in}}-\underbrace{\text{claims}}_{\text{out}}-\underbrace{\text{operator's remuneration}}_{\text{fee or profit share}}+\underbrace{\text{investment income}}_{\text{if the investments are compliant}}.$$

If the surplus is positive, it does not go to the operator: it is **shared between the participants and the reserve**. If it is negative, it is a **deficit**, which the operator fills with an interest-free loan (*qard hasan*) that it will recover from **later surpluses**, before any distribution. To simulate a fund over fifteen years, we track three variables from one year to the next: the **reserve** (surpluses set aside), the **debt** to the operator, and the **operator's result** (its remuneration minus its actual management expenses).

The data are those of `takaful_funds.csv`: three funds (family, auto, health) followed from 2010 to 2024, with, for each year, the contributions, the claims paid, the management expenses **actually incurred** by the operator (10% of contributions, for all three funds), and the investment return. Claims represent on average **73.6%** of contributions for the family fund, **78.1%** for auto, and **75.7%** for health, with year-to-year fluctuations of 4.5 to 7 points.

### 4.5.2 The wakala model: a commission on contributions

In **wakala** ("mandate"), the operator acts as an **agent** of the participants: for its management, it takes a percentage of the contributions fixed in advance. Investment income stays in the fund. For the operator, this income is **stable**: it does not depend on claims, and it exceeds its expenses if the percentage is higher than the actual cost of management (here, 20% against 10%: a margin of 10% of contributions). For the participants, it is a **certain** deduction that reduces the surplus.

The **break-even rate** for the participants is immediate: the average surplus is zero when the fee rate equals $1-\overline{\text{claims}/\text{contributions}}$, that is 26.4% for the family fund, **21.9% for auto**, and 24.3% for health (excluding investments). A rate of 20% therefore leaves the auto fund **an average margin of only 1.9 points of contributions**, far below the annual fluctuation of claims (4.5 points): the fund is in **deficit two years out of five** (6 years out of 15 in our data).

Wakala also carries an **incentive** to watch: a commission proportional to contributions rewards **growth** more than the **quality of underwriting**; some contracts add a **performance fee** on the surplus to realign interests.

### 4.5.3 The mudaraba model: a share of the investment profit

**Mudaraba** is a **partnership**: the participants bring the capital (their invested contributions), the operator brings its work and receives, as its only remuneration, **a share of the investment profit**. Here, 30% of the fund's investment income. The providers of capital give up control, but the operator shares in the **actual profit**.

The problem is one of **scale**: the investment income of a non-life insurance fund is **small** compared with management expenses, because the reserve is small relative to contributions. In the auto fund under mudaraba, this income represents on average only **1.7% of contributions**; the operator's 30% share comes to **0.5%**, against management expenses of 10%. The numbers below show it: **the operator of a pure mudaraba loses money on all three funds**. This is why mudaraba alone is mostly associated with savings products (family life insurance), where investments are the heart of the product, and why the hybrid model is found in property and health lines.

### 4.5.4 The hybrid model, the deficit, and the interest-free loan

The **hybrid** model combines the two: a **moderate** wakala for underwriting (12% here, slightly above the actual cost) and a mudaraba (30%) for investments. The operator covers its expenses with the commission, and shares in the financial performance of what it manages.

When a deficit exceeds the reserve, the operator's **interest-free loan** (qard hasan) fills the gap, and it is repaid **first** out of later surpluses. In the auto fund under wakala at 20%, this happens **twice**: \$0.1M in 2010 and \$1.5M in 2013 (a deficit of \$1.9M for a reserve of \$0.4M), repaid as early as 2014. The debt is therefore **small, but the reserve stays thin**: in 2024, the fund has only \$1.3M of reserve, less than 3% of annual contributions. That is not a cushion: it is a fragility that chapter 2 would express as a capital amount or a reinsurance need (chapter 6).

### 4.5.5 Comparing the three models on the data

Let us run the three models on each of the three funds, with the parameters above.

```text
average surplus, loans, distributed, operator (its cumulative result), and reserve in 2024: in $ million
  fund            model  average surplus  deficit years  loans  distributed  operator  reserve 2024
family       wakala 20%              2.0              1    0.0         22.0      43.2           8.1
family     mudaraba 30%              8.1              0    0.0         85.1     -40.1          36.5
family hybrid 12% + 30%              4.4              0    0.0         46.5      10.3          19.9
  auto       wakala 20%              1.0              6    1.6         14.0      75.5           1.3
  auto     mudaraba 30%             11.7              0    0.0        122.9     -71.3          52.7
  auto hybrid 12% + 30%              5.3              0    0.0         55.7      17.0          23.9
health       wakala 20%              1.7              2    0.0         21.9      60.4           3.1
health     mudaraba 30%             10.0              0    0.0        105.2     -57.9          45.1
health hybrid 12% + 30%              5.0              0    0.0         52.5      13.4          22.5
auto fund, mudaraba: investment income / contributions = 0.0166 | operator's share / contributions = 0.005
```

Three observations can be read in this table.

1. **Wakala at 20% pays the operator well** (\$43M to \$76M over fifteen years) but **leaves little for the participants**: on the auto fund, \$14M distributed in total for \$755M of contributions (1.9%), and six years in deficit.
2. **Pure mudaraba ruins the operator** (−\$40M to −\$71M over fifteen years), because its income does not cover its expenses; the participants, for their part, benefit: up to \$123M distributed on the auto fund. A contract is viable only if **both sides can survive it**.
3. **The hybrid model** is a compromise: the operator earns \$10M to \$17M, the participants receive \$47M to \$56M, and no year is in deficit. But it is not "better" in absolute terms: it is a **different sharing of risk and profit**.

![Auto fund, fifteen years: on the left, the operator's cumulative result; on the right, the cumulative amounts distributed to the participants, by model. Wakala enriches the operator and leaves little for the participants; mudaraba does the opposite; the hybrid lies between the two.](figures/ch04-takaful-models.png)


> ⚠️ **Pitfall: illustrative parameters are not prices.** The three models were compared **with fixed parameters** (20%, 30%, 12% + 30%). Change them (a wakala rate of 15% or 25%, a mudaraba share of 50%) and the winners change. The right exercise is not to pick the "best model" but to **find the parameters for which neither side systematically loses**: this is the purpose of application 4.7 of the workbook. Do not forget either that we have simulated fifteen years of **a single draw**: the operator's result is a random variable.

> 📒 **Practice.** Workbook, chapter 4: application 4.7 (look for the parameters that balance the two sides) and exercise 4.10.

### 4.5.6 An overview of Islamic finance

Takaful is only one part: Islamic banking applies the same principles to financing. Here are the most common contracts, each described in one sentence.

| Contract | Principle | What the bank bears |
|---|---|---|
| ***Murabaha*** (cost-plus sale) | the bank buys an asset and resells it to the customer at cost **plus a known markup**, payable later | the credit risk on the claim, and the risk on the asset between purchase and sale |
| ***Ijara*** (leasing) | the bank buys an asset and leases it; possibly with a purchase at the end | ownership of the asset: structural maintenance, residual value |
| ***Mudaraba*** and ***musharaka*** (partnerships) | financing of a project by profit sharing (mudaraba: the bank brings the capital; musharaka: both sides do) | part of the business risk, **including losses** |
| ***Sukuk*** | certificates representing ownership of an asset or a cash flow, paid from the income of the asset | the risk of the underlying asset, depending on the structure |

A modeler's remark. Murabaha financing sets a **markup**, not an interest rate, and its documentation, its governance, and its legal treatment are distinct. But from the point of view of **financial calculation**, an investor comparing two offers always computes a **yield**: for an asset worth \$10,000 sold for \$10,800 payable in 12 monthly installments of \$900, the yield is equivalent to about 1.2% per month, or **15.4% per year** (the calculation of an internal rate of return, which the "8%" markup hides because it applies to the initial capital and not to the outstanding balance). As for **credit risk**, it is measured in the same way: PD, LGD, and EAD (chapter 1) apply to a murabaha claim, and so does the IRB formula of section 4.1. The **difference** lies elsewhere: in the fact that **a late payment cannot be penalized with interest** (mechanisms such as charitable donations are used), which changes the calculation of the **exposure at default**, and in the difficulty of using **conventional interest rate derivatives** to hedge the risk on the markup. These points go beyond the scope of this book: consult the standards of your supervisory board.

> ✅ **Key takeaways.**
> - The Takaful surplus goes back to the participants (distribution or reserve), a deficit is filled by an **interest-free loan** repaid out of surpluses; a **fund under wakala** needs a fee rate compatible with its ratio of claims to contributions.
> - **Wakala**: stable income for the operator, a certain deduction for the participants. **Mudaraba**: a share of the investment profit, not enough to cover the expenses of a non-life fund. **Hybrid**: a compromise.
> - Over our 15 years: wakala at 20% → operator +\$43M to +\$76M, 6 deficit years on the auto fund; pure mudaraba → operator −\$40M to −\$71M; hybrid → operator +\$10M to +\$17M, no deficit.
> - A contract is viable if **both sides** can survive it; the actuarial technique remains that of chapter 2.
> - The contracts of Islamic finance (murabaha, ijara, mudaraba, musharaka, sukuk) are **modeled** with the tools of credit risk, but their **treatment** (late payment, hedging) is specific to their framework.


## 4.6 ➕ Anti-money laundering and fraud analytics

> 🧭 **Optional section.** Banks and insurers are required to **detect suspicious transactions** and report them. This is one of the areas where the modeler works most with rules written by experts, and where errors cost in both directions: a criminal who gets through, or hundreds of honest customers examined for nothing. On **simulated** transactions, we build detection by rules, by graphs, by anomalies, and then supervised, and we measure one thing above all: **how many human alerts each method costs**. The suspicious schemes in our data are programmed, hence clear-cut: the performance we measure is **much better than in reality**.

### 4.6.1 Money laundering, and what is expected of a bank

To **launder** money is to pass off as legitimate funds that come from an illegal activity. Three stages are classically described:

1. **placement**: bringing cash into the financial system (cash deposits split into small amounts);
2. **layering**: multiplying transactions to blur the origin (chains of transfers, circular transfers, shell companies);
3. **integration**: putting the funds back into the legal economy (purchases, investments).

The international framework, developed in particular by an intergovernmental body that serves as the reference, rests on a **risk-based approach**: the institution must identify its risks (customers, countries, products, channels), apply proportionate **due diligence** (knowing the customer, with enhanced due diligence for politically exposed persons and high-risk countries), **monitor** transactions, and **report** to the financial intelligence unit those it finds **suspicious** (a suspicious activity report), without telling the customer. Some countries also require every cash transaction above a threshold to be reported; we will take **\$10,000** as an illustrative threshold. The cornerstone of this framework is that **we do not judge an isolated transaction: we judge behavior over time**.

Our data set contains 110,223 transactions on 3,000 accounts over the year 2024. Among these accounts, **57** (1.9%) follow a programmed suspicious scheme:

| Scheme | Accounts | What we observe |
|----------------|------|----------------------------------------|
| **Structuring** (*smurfing*, placement) | 15 | 8 to 15 cash deposits of \$9,000 to \$9,900, within two weeks, just under the threshold |
| **Transit** (layering) | 15 | 10 to 19 small incoming transfers in three days, then an outflow of about 95% to a high-risk country |
| **Circular transfers** (layering) | 12 | groups of 4 accounts that send each other almost identical amounts in a loop (\$4,000 to \$8,000) |
| **To a high-risk country** | 15 | 6 to 13 transfers of \$2,000 to \$9,000 to two countries designated as high-risk |

Added to these are **40 legitimate businesses** that deposit a lot of cash, between \$5,000 and \$9,990 per deposit, sixty times a year: these are the **hard false positives**, as in real life, because a shopkeeper differs from a structurer only by the **rhythm** and the **concentration** of the deposits, not by their amount.


### 4.6.2 Features per account

A monitoring rule does not read a transaction: it reads the **profile of an account** over a period. The first step is therefore to go from 110,000 rows of transactions to 3,000 rows of accounts, with the measures that translate the schemes we fear: the number of cash deposits just under the threshold (between 90% and 100% of \$10,000) and their **concentration in 14 days**, the largest number of incoming transfers in 3 days, the outflows to high-risk countries and their share of the inflows.

```python
F = account_features(tx, accounts).merge(truth, on="account_id")        # one row per account
```

Choosing the features is already an act of modeling: it is where we **encode what we know** about the typologies. A feature without a time window (the yearly number of deposits under the threshold) and the same feature with a window (the maximum over 14 sliding days) do not say the same thing, as we are about to see.

### 4.6.3 Rules: fast, readable... and short-sighted

Threshold rules are written in the language of the business. Here are four of them, with a measure of their effectiveness: the number of **alerts** they raise, the **precision** (share of alerts that are true cases), and the **recall** (share of the 57 true cases that they find).

```python
r_naive   = F["n_deposits_below"] >= 5                              # 5 deposits under the threshold in the year
r_window  = F["max_deposits_below_14d"] >= 5                        # 5 deposits under the threshold in 14 days
r_transit = (F["max_transfers_in_3d"] >= 8) & (F["risk_outflow_share"] >= 0.5)
r_country = F["n_out_risk_country"] >= 4                            # at least 4 outflows to high-risk countries
```

```text
                      rule  alerts  true cases  false positives  precision  recall
      deposits below, year      54          16               38        0.3    0.28
   deposits below, 14 days      15          15                0        1.0    0.26
 burst + high-risk outflow      12          12                0        1.0    0.21
outflows to risk countries      15          15                0        1.0    0.26
   union of the last three      42          42                0        1.0    0.74
```

The result is instructive. **The rule without a window** (five deposits under the threshold in the year) raises **54 alerts for 16 true cases**: it takes the 38 others for structurers, legitimate shopkeepers included, a precision of 30%. **The same rule with a 14-day window** raises 15 alerts for 15 true cases: the shopkeepers deposit often, but **not in bursts**. A simple change of window takes the load from 38 false positives to zero. The three rules other than the first all have, in our simulated data, perfect precision; the transit rule is stricter than the others (it also requires an outflow to a high-risk country) and **misses 3 of the 15 transit accounts**. The union of the three rules, each aimed at one typology, finds **42 of the 57 cases** (a recall of 74%) with no false positive.

Fifteen cases are missing: the 12 circular-transfer accounts, which **no threshold rule on a single account** can see, since each account taken alone makes ordinary-looking transfers, and the 3 transit accounts left out by the strict rule. **A rule finds only what its author imagined**; its recall, on the schemes we do not know how to describe, is zero.

> ⚠️ **Pitfall: perfect precision is an artifact of the simulation.** In real data, no rule reaches 100% precision: the schemes programmed here are as clear-cut as possible, and the simulated legitimate businesses show **little variety** of behavior. Remember the **relative lesson** (window, typology, missed schemes), not the absolute values.

### 4.6.4 Graphs: seeing the relationships

A circular transfer is a **relationship between accounts**, not a property of one account. We see it by building a **directed graph**: one node per account, one edge from A to B for each transfer from A to B. Circular transfers form **short cycles**. A classic trap: with about 17,700 transfers between 3,000 accounts, the full graph contains **so many paths** that there is almost always some cycle (a dense random graph has a large strongly connected component); looking for cycles in the whole graph points to nobody. We have to **restrict** it: keep only the transfers of at least \$2,000 and look for cycles of length at most 4.

```python
large = tx[(tx["type"] == "transfer") & (tx["direction"] == "debit") & (tx["counterparty"] > 0) & (tx["amount"] >= 2000)]
G = nx.DiGraph(); G.add_edges_from(zip(large["account_id"], large["counterparty"]))
cycles = list(nx.simple_cycles(G, length_bound=4))
```

```text
transfers kept (>= $2,000): 226 | cycles of length <= 4: 3 | accounts involved: 12
accounts of true rings found: 12 out of 12 | false positives: 0
```

The three cycles found bring together **12 accounts, exactly the 12 of the programmed circular transfers**, with no false positive. In real life, cycles also appear by chance (a rent refunded, a repayment between friends), and the amounts are not so close; we would refine with a criterion of **similar amounts** and **closeness in time**, and we would also examine the accounts **next to** the cycles. The principle remains: **network features** (belonging to a cycle, number of distinct counterparties, centrality) enrich the features per account.

![The three cycles of four accounts that were detected. Each arrow is a transfer of \$2,000 or more, whose amount is almost the same from one link to the next: the sign of a programmed circular transfer.](figures/ch04-aml-rings.png)


### 4.6.5 Detecting the unknown: anomalies

For schemes we have not described, we can look for **unusual** accounts. An **isolation forest** (Volume III, section 6.3) isolates rare observations with random splits; we give it the same features per account, on a log scale, without telling it who is suspicious.

```text
isolation forest: AUC 0.986 | average precision 0.634
top 60 accounts: precision 0.57 | recall 0.6
composition of the top 60: {'none': 26, 'to_risk_country': 14, 'transit': 12, 'structuring': 8}
business profiles among the false positives: 26
```

The AUC is high (0.986): suspicious accounts have higher scores than the others. But the AUC does not say what the examination costs. The **average precision**, which rewards having the true cases **at the top of the list**, is 0.63, and among the 60 highest-ranked accounts, **only 57% are true cases**, with a recall of 60%. The 26 false positives are **all businesses** with a large volume of deposits: the algorithm found **unusual** accounts, not necessarily **suspicious** ones. Nor does it find a single circular transfer. Anomaly detection is a **complement** that guides investigations; it replaces neither rules nor labels.

### 4.6.6 When we have labels: supervised learning

If we have **labels** (here, the 57 confirmed accounts), we can learn to recognize them. With **only 57 positive cases**, we need **stratified cross-validation** and modest models: a logistic regression and a boosting with small trees, each evaluated on **unseen** accounts.

```text
logistic regression          AUC 0.999 | average precision 0.972 | top 60: precision 0.90, recall 0.95 | circular transfers found: 9 out of 12
boosting                     AUC 0.997 | average precision 0.969 | top 60: precision 0.92, recall 0.96 | circular transfers found: 10 out of 12
boosting + cycle membership  AUC 1.000 | average precision 0.995 | top 60: precision 0.93, recall 0.98 | circular transfers found: 12 out of 12
```

The two supervised models far outperform the isolation forest: an average precision of about 0.97 against 0.63. They still miss 2 or 3 of the 12 circular-transfer accounts among the top 60 (9 found by the logistic regression, 10 by boosting); **adding the network feature** "belongs to a cycle" lets boosting find them all (12 out of 12) and raises the average precision to 0.995: the graph **brought information** that the features per account did not have. This progression sums up the reasoning: *rules for what we know, graphs for relationships, anomalies for the unknown, supervised learning to combine them*.

This performance is **optimistic for three reasons**. First, the schemes are **programmed** and clear-cut. Second, the labels here are **the truth**; in reality they are analysts' decisions ("case closed" or "reported"), **biased** by the rules that raised the alert in the first place: a model trained on these labels mostly learns the rules already in place, and will not find what they missed. Third, criminals **adapt**: a scheme that is detected stops being used, and yesterday's data no longer describe tomorrow's (concept drift, Volume IV, section 4.7).

![Recall as a function of the number of alerts examined, by method (100 accounts examined at most). With 30 slots, the supervised methods and the rules reach the maximum possible; the difference appears with more capacity.](figures/ch04-aml-capacity.png)


```text
recall with 30 accounts examined:
  isolation forest     0.37
  boosting             0.53
  boosting + cycle     0.53
  rules (union)        0.53
maximum possible recall with 30 slots: 0.53 (30 out of 57 cases)
```

### 4.6.7 The alert workload decides

A monitoring system is judged by the **workload** it imposes. Suppose the team can examine **30 accounts per month** (an illustrative value). With the isolation forest, 30 accounts examined find **37%** of the 57 cases; with boosting (with or without the graph), as with the union of the rules, **53%**, which is the **maximum possible** with 30 slots (30 cases out of 57): their first thirty alerts are all true cases. At this capacity, then, these three methods cannot be told apart; they separate as capacity grows. With 60 slots, the recall is 60% for the isolation forest, 95% and 96% for the logistic regression and boosting, and 98% for boosting enriched with the graph. This is why the **operational metric** is **recall at fixed capacity** (or the precision of the top $k$), not the AUC. And this is why the **threshold** is not chosen by the modeler alone: it depends on the team's budget, on the cost of a missed case (fine, reputational damage), and on the cost of an unnecessary examination.

A few principles complete the implementation:

- **Feedback loop**: the analysts' decisions (reported, closed) feed the labels of the next period; without it, the model ages.
- **Explainability**: an alert must come with **its reasons** ("11 deposits under the threshold in 9 days"): the analyst must justify the report, and the regulator asks for that justification. The methods of Volume III (section 5.3) apply; rules are naturally explainable, boosting models less so.
- **Fairness and privacy**: we do not profile on protected characteristics (origin, religion, nationality used as a proxy); we collect and keep the minimum data necessary, with restricted access; the **confidentiality** of an alert is strict (telling the customer is forbidden).
- **A global network**: most schemes cross several institutions: detection by a single institution sees only part of the story, which is one of the structural limits of the system.

**What about insurance fraud?** The same approach, other typologies: claims reported in bursts shortly after a policy is taken out, networks of repair shops or providers sharing the same beneficiaries, inflated invoices. Rules, graphs, and **anomalies** (Volume III, chapter 6) apply in the same way, and the **investigators' workload** decides the threshold. A fraud score used to **refuse** a claim engages the insurer's liability: the policyholder must be able to **contest** it, and it must be explained.

> 📒 **Practice.** Workbook, chapter 4: application 4.8 (rules, graph, anomalies, and supervised learning, from end to end) and exercises 4.11 and 4.12.

> ✅ **Key takeaways.**
> - Money laundering is described in three stages (placement, layering, integration); we **judge behavior over time**, not a transaction.
> - Readable **rules** take business knowledge into account, but they find only what we have imagined: simply adding a **time window** took a rule from 38 false positives to zero.
> - **Graphs** detect relationships (circular transfers) that are invisible account by account, provided we **restrict** the graph.
> - **Anomalies** spot the unusual (average precision 0.63 here) without calling it suspicious; **supervised learning** (average precision 0.97, or 0.995 with the graph) requires labels that are themselves biased.
> - The operational criterion is **recall at fixed capacity**; the threshold is decided with the business; explainability, fairness, and confidentiality are requirements, not options.
> - Our performance figures are **optimistic**: programmed, clear-cut schemes and error-free labels.


## Chapter 4 summary

You can now:

- **explain why** banks and insurers **are regulated**, and distinguish the **expected loss** (provisioned, charged to customers) from the **unexpected loss** (covered by capital);
- **read a prudential framework**: the three pillars (quantitative requirements, supervision, transparency), the **ratios** (capital over risk-weighted assets, leverage, liquidity), the **tiers** of capital, and the buffers;
- **prove the IRB formula** from a one-factor model (the 99.9% quantile of the loss minus the expected loss), **check it by simulation**, **apply** it to a loan portfolio (capital of 5.5% of the exposure, average risk weight of 68.6% against 75% in the standardized approach), and say what it assumes;
- **build an insurer's economic balance sheet**: best estimate, risk margin by the cost of capital, **SCR aggregated** with a correlation matrix (\$345M in total, \$241.8M aggregated, \$253.8M with operational risk), solvency ratio and shocks, knowing that the aggregation is **exact for normal losses** and can be conservative or too low otherwise;
- **describe Takaful** (contribution to a common fund, two funds, paid operator, interest-free loan, Sharia supervision) and **what it changes for the modeler**;
- (optionally) **read IFRS 17** (CSM released with the service, immediate loss on an onerous contract, future variance versus past variance), place IFRS 9 and the **72.5% floor** of finalized Basel III, and **approach a national framework** by asking questions;
- (optionally) **compare the wakala, mudaraba, and hybrid models** on data (wakala at 20% pays the operator well, pure mudaraba ruins it, the hybrid strikes a balance) and place the contracts of Islamic finance;
- (optionally) **detect suspicious transactions**: features per account, rules with a time window, cycles in a graph, anomalies, supervised learning, and judge them by **recall at fixed capacity**.

The following table summarizes the **frameworks** seen in this chapter, with what they measure and where they take their inputs from.

| Framework | For whom | What it sets | Risk measure | Inputs from your models | Where |
|---------------|---------------|------------------------|------------------------|--------------------|--------|
| **Basel** (IRB) | banks | capital ≥ 8% of RWA, plus buffers; leverage; liquidity | loss at the 99.9% quantile over one year, minus the expected loss | PD, LGD, EAD (ch. 1) | 4.1 |
| **Solvency** | insurers | SCR (eligible own funds ≥ SCR), MCR | value at risk at 99.5% over one year of the own funds | reserves (ch. 2), risk measures (ch. 3) | 4.2 |
| **Takaful** | operators and participants | two-fund structure, interest-free loan, Sharia supervision | the same as insurance (identical technique) | frequency, severity, reserves (ch. 2) | 4.3, 4.5 |
| **IFRS 17 / IFRS 9** | accounts of insurers / banks | when and how to recognize margins and losses | discounted expected value plus risk adjustment; expected credit loss | cash flows, PD/LGD (ch. 1 and 2) | 4.4 |
| **Anti-money laundering** | banks, insurers | due diligence, monitoring, suspicious activity reports | no single measure: alert workload, recall | transactions, graphs, labels | 4.6 |

Four ideas go beyond this chapter.

**First, regulatory capital is a quantile, and therefore a convention.** The 99.9% of banks and the 99.5% of insurers are not truths but **chosen confidence levels**, which each formula surrounds with assumptions (a single factor, imposed correlations, infinite granularity, modules aggregated with linear correlations). To read a capital ratio is to read its assumptions.

**Second, the measure is always a calculation on estimates.** PD, LGD, CCF, best estimate, risk adjustment: each one is estimated with an uncertainty that carries through to the capital (an LGD that is 20% too optimistic gives capital that is 20% too low). The framework responds with **floors**, **validation** requirements (section 3.4), a **leverage ratio** that is independent of models, and **documentation**.

**Third, the same risk is read at several levels.** Accounting expected loss (IFRS 9), regulatory expected loss (IRB), an insurer's best estimate, the CSM of IFRS 17: different conventions, for different purposes (financial reporting, protection of depositors, protection of policyholders). Saying which one you are using is part of the job.

**Finally, the detection of suspicious transactions is judged by the human workload.** A rule without a time window, or a model without a graph, costs hundreds of unnecessary examinations or missed relationships; the criterion is **recall at fixed capacity**, and our simulated performance is always **optimistic**.

> ⚠️ **A reminder, for honesty's sake.** This chapter names neither a country nor an authority; it presents the **logic** of international frameworks, based on the state of the texts known at the time of writing (2026), with illustrative parameters (coefficients, correlation matrix, fee rates, thresholds). **Nothing here is legal, accounting, or financial advice**: for a real decision, read the text in force in your jurisdiction. The data are simulated and their schemes programmed; detection performance is therefore **much higher** than in reality.

The supplementary chapters that follow build on this one: chapter 5 constructs the **life tables** that feed life insurance and its reserving; chapter 6 explains how a mutual insurer **protects itself** through reinsurance (which the counterparty default module of section 4.2 measures); chapter 7 deals with **asset-liability management**, which links the economic balance sheet of section 4.2 to investments.

> 📒 **Practice.** Workbook, chapter 4: applications 4.1 to 4.8 (the IRB capital of a portfolio, simulating the 99.9% quantile, procyclicality, aggregating the SCR, the risk margin and shocks, the CSM of IFRS 17, the Takaful models, detecting suspicious transactions) and exercises 4.1 to 4.12.
