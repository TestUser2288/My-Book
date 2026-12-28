## Chapter 6 summary

You can now:

- **explain** why a cedent reinsures: not to lower its average cost, but to **stabilize** its result, gain **capacity** and **save capital**; and why the variance of the annual loss comes from the large claims, which pooling does not smooth out (a gross coefficient of variation of 17.1%, and 11.7% once claims are capped at \$500,000);
- **tell** **proportional** treaties (quota share, surplus share: same proportions of premiums and claims) from **non-proportional** ones (excess of loss "limit xs retention", per event, stop-loss), calculate by hand what each one cedes on eight claims (1,207.5, 2,560 and 1,000 out of 4,025), and read the **reinstatements**, the **annual aggregate limit**, the **premium rate** and the **ROL**;
- **estimate** the pure premium of a layer by the burning cost (**to be adjusted for exposure and inflation**), by a **GPD** tail distribution (with its closed formula) and by **exposure** (the curve $G(d)$);
- **measure the uncertainty** with the bootstrap by years, and know that the typical error of a price based on fifteen years of history is 8%, 16% and 31% for three higher and higher layers;
- **handle** catastrophes with little data (a Pareto distribution fitted on 17 events, layers whose expected loss is uncertain to within a factor of two), and go from the pure premium to the **technical premium** (standard deviation, cost of capital);
- **compare** programs on four criteria (cost, volatility, capital, ruin) through the **cost of one dollar of capital saved**, assess the effect of a catastrophe tower according to your view of the tail, and put numbers on **counterparty risk** and on a cover that **runs out**.

The chapter has put numbers on ideas that often stay qualitative.

| What we saw | Measured result |
|---|---|
| Raw burning cost against exposure-adjusted | underestimated by 26 to 45% without the adjustment |
| Indexing at 4% out of habit, when severity is stable | layers overestimated by 46 to 86% |
| GPD at the \$1 million threshold | $\hat\xi=-0.15$ (truth 0.55): threshold too high, too few points |
| Bootstrap on the layer \$2M xs \$2M | 95% interval from \$0.56 to \$1.54 million (truth 1.42) |
| Catastrophes: $\hat\alpha$ on 17 events | 1.33 against a true value of 1.11 |
| Cost per dollar of capital saved | stop-loss 0.008; quota share 0.14; excess of loss from 0.27 to 0.42 |
| Reinsurer's default linked to large losses | probability of ruin multiplied by 3.2 |

The thread of the chapter fits in one sentence: **the price of a protection is an uncertain estimate of a rare risk, and its value depends on what constrains the cedent**. The uncertainty of the price is of the same order of magnitude as the loading being negotiated; short data underestimate the tail; a cover is never stronger than the contract and the reinsurer behind it.

> ⚠️ **An honest reminder.** The claims and the catastrophes are **simulated**: we were able to compare the estimates with the truth, which nobody can do in practice. The loadings, the cost of capital (8%), the expense structure (25%) and the prices of the programs are **assumptions made for the example**, not market conditions. Catastrophe models, the modeling of dependence between lines of business, and the accounting and prudential treatment of reinsurance are beyond the scope of this chapter.

> 📒 **Practice.** Workbook, chapter 6: applications 6.1 to 6.10 (sharing eight claims between three treaties, coefficient of variation and retention, burning cost, exposure curve, GPD, bootstrap, catastrophe layer, risk loading, comparing programs, counterparty and exhaustion) and exercises 6.1 to 6.12.

Chapter 7 changes the subject: it connects what we **owe** (an insurer's liabilities) to what we **own** (its investments), with asset-liability management and portfolio theory.
