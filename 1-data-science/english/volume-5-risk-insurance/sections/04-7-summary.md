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
