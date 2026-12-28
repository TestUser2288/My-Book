# Key points

> "A risk figure is useful only if we know by how much it can be wrong."

This short chapter sets down the essentials of the volume, chapter by chapter, then the ideas that connect them. The **volume project** (the tariff of a car insurance product, validated out of time, with its regulatory notes) and a **self-assessment** of forty questions are in the workbook.

> 📒 **Practice.** Workbook, volume project and self-assessment: eight steps, from the data audit to the report, a credit score variant, then forty questions with their solutions.

## The key points, chapter by chapter

| Chapter | What you should take away |
|----------|----------------------------------------|
| **1. Credit risk and scoring** | A score is **odds written in points**: bins, weight of evidence, logistic regression, scale (base score, PDO). We judge it by its **ranking** (AUC, **Gini = 2·AUC − 1**, KS), its **calibration** (is the announced probability the right one?) and its **stability** (PSI), **out of time** whenever the applications are dated. Declined applications bias the scorecard (4.4% announced against 6.0% in reality). ➕ WOE/IV; **expected loss = PD × LGD × EAD**, three IFRS 9 stages, scenarios; migration matrices distorted by the economy. |
| **2. Actuarial modeling** | The cost of a contract is a **frequency** (Poisson on the **exposure**, overdispersion) and a **severity** (Gamma, generalized Pareto tail); **pure premium = frequency × severity**, then loadings. A tariff is **validated out of time** (Lorenz, Gini, calibration) and read together with its **noise**: the tail is volatile. Reserving: triangle, **chain ladder**, tail, judgment in hindsight. ➕ GLMs, credibility; BF, Mack, bootstrap; health (adverse selection, moral hazard). |
| **3. Risk measures and stress tests** | The **VaR** is a quantile, the **expected shortfall** a tail average: the VaR is not subadditive, the ES is. The normal distribution **underestimates** the tail; the square-root rule assumes independent losses. A **stress test** links a scenario to losses; the **reverse** stress test starts from the unacceptable loss; in a crisis, **correlations rise**. ➕ A 99.9% quantile based on ten years is **unstable**; backtests (Kupiec, Christoffersen, traffic light) have **low power**; validation and **model risk**. |
| **4. Regulatory frameworks** | Capital covers the **unexpected loss**; the expected loss is provisioned. **Basel**: three pillars, ratios, the **IRB** formula (proved from a systematic factor). **Solvency**: best estimate, risk margin, **SCR aggregated by correlations** (exact for normal losses only). **Takaful**: two funds, an interest-free loan, Sharia supervision. ➕ IFRS 17 and the Basel III floor; the surplus (wakala, mudaraba, hybrid); **AML**: rules with a time window, graphs, anomalies, supervised learning. The texts must be **dated** and checked. |
| **➕ 5. Life insurance** | Death rate $m_x=D_x/E_x$, table ($\ell_x$, $d_x$, $e_x$), period or cohort, **Gompertz–Makeham**, **actual-to-expected** ratio with its interval. Actuarial present values: $A_x=1-d\,\ddot a_x$, equivalence premiums, reserves. **Lee–Carter**: $\ln m_{x,t}=a_x+b_xk_t$, projection of $k_t$; falling mortality **helps** death benefits and **hurts** annuities; individual risk (can be pooled) and trend risk (cannot). |
| **➕ 6. Reinsurance** | We reinsure to **stabilize**, gain **capacity** and save **capital**, not to reduce the average cost. **Proportional** (quota share) or **non-proportional** (excess of loss). Pricing a layer: *burning cost* (adjusted for exposure and inflation), **tail distribution**, exposure rating, with **high** uncertainty on the high layers. |
| **➕ 7. Asset-liability management and portfolios** | A balance sheet is two schedules: **duration**, **convexity**, immunization $D_A\,A=D_L\,L$ (in dollars, not in durations). **Markowitz**: efficient frontier, risk contributions, fragile estimation (shrinkage), diversification that **wears away under stress**. Optimize the **surplus** rather than the asset; VaR of the surplus, ten-year simulation. |
| **Project (workbook)** | Audit and split out of time → frequency (GLM) → severity (capped, pooled if the noise wins) → validated pure premium → tariff → scenarios, capital and reinsurance → regulatory notes → **go / no-go report** (criteria set before the results). |

## Six ideas that run through the whole volume

> 💡 **The six ideas.**
> 1. **A risk figure is a convention.** A 99% VaR, a 99.5% SCR, a 99.9% IRB formula: each one is read with its level, its horizon and its assumptions.
> 2. **The average is charged for, the tail is covered by capital.** The expected loss goes into the price or the provision; the unexpected loss requires capital, reinsurance or limits.
> 3. **We validate out of time, and we state the uncertainty.** A gap between predicted and actual is first of all noise: we simulate it before we conclude (deciles, quantiles, intervals).
> 4. **Models are most wrong in the tails, where it costs the most.** Normality, extreme quantiles, calm correlations, high layers: the model is less reliable precisely where the stakes are highest.
> 5. **Common factors do not diversify away.** Individual chance dies out in a large portfolio; the economy, inflation, longevity and crisis correlations remain.
> 6. **The model is a decision, and therefore a file.** Data, assumptions, independent validation, limits, decision criteria written in advance, dated texts: without these, the best model cannot be defended.

## And now?

You now know how to **put a number on a credit, claims, market or longevity risk, and defend that number**: measurement, validation, scenarios, capital, reinsurance. This volume closes the series. To keep practicing, the best way is to take **a portfolio you know** and go through the steps of the project: audit, model, out-of-time validation, scenarios, report.

> ✅ **Key takeaway, quite simply.** A risk model is not worth its goodness of fit, but the **quality of the decision it informs**: a price, a reserve, a capital requirement. Put a number on the risk, validate, doubt the tails, and write down what the number does not know.
