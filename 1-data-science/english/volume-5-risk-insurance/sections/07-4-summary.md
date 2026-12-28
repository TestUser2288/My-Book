## Chapter 7 summary

You can now:

- **read a balance sheet as two schedules**, tell the **economic value** ($A-L$) from current earnings, and explain why the main risk of a life insurer is a **fall** in rates and that of a retail bank a **rise**;
- **calculate by hand** the present value, the **duration** (Macaulay and modified) and the **convexity** of a schedule, prove that $\Delta P/P\approx-D_{\text{mod}}\,\Delta y+\frac12\,C\,\Delta y^2$, and know when the approximation stops being valid (large shocks, curve that changes shape);
- **build the liability of a life insurance portfolio** from a life table and a ratio of actual to expected deaths, discount it on a yield curve and read its duration (16.2 years);
- **match an asset to a liability** in dollars ($D_A\,A=D_L\,L$), see why equal durations alone are a trap when $A\neq L$, state and check **Redington's conditions**, and understand the role of a **barbell**;
- **measure the exposure to the shape of the curve** (key rate durations, steepening, flattening) and **replay** a history of rates on a balance sheet; **read a bank's repricing schedule**;
- **calculate the return and risk of a portfolio** (matrix formulas), draw the **efficient frontier** with two and then five assets, find the **minimum-variance** and **tangency** portfolios, and break the risk down into **Euler contributions**;
- **explain the CAPM** as a language (beta, systematic risk) and **doubt the estimates**: standard error of returns, instability of weights, shrinkage of the covariance (useful for large $n$, useless for small $n$);
- **show that diversification weakens under stress** (rising correlations, heavy tails);
- **optimize for the surplus rather than for the asset** (replication, surplus frontier), estimate its **VaR and expected shortfall** with their uncertainty, and **simulate** the funding ratio over ten years.

A few numbers to keep from this chapter (the mutual insurer's toy balance sheet, simulated data):

| Question | Measured result |
|---|---|
| Modified duration of the liability | 16.2 years (convexity 408) |
| Surplus after a 1 point move in rates, 5-year portfolio | +\$42M for +1 point; −\$59M for −1 point |
| Surplus after ±3 points, dollar-matched barbell | from −\$1.2M to +\$0.8M |
| Volatility of the minimum-variance portfolio (5 assets) | 4.1% on average, 3.6% in calm times, 7.9% under stress |
| Weight of bonds in the tangency portfolio, by year | from 0% to 100% |
| 99.5% VaR of the surplus: "Market" against "Matched" | \$134M against \$5.1M |
| Probability of ever falling below 1 (10 years): "Market" against "Matched" | 48% against 0.2% |

The common thread of the chapter fits in one sentence: **the risk of a financial institution is that of the gap between its promises and its investments, and it can only be managed by looking at both at once**. A portfolio that is "optimal" for the asset can be very bad for the surplus; a portfolio matched today no longer is when the curve changes shape; a frontier estimated on sixteen years must be read with its error bars. The risk measures of chapter 3, the capital requirements of chapter 4, the mortality of chapter 5 and the reinsurance of chapter 6 are the bricks of a single building: this chapter has shown its **blueprint**.

> ⚠️ **An honest reminder.** All the data in this chapter are simulated, rates and equities are independent by construction, the liability is a fixed schedule without options, and the scenarios are drawn from a short history. The results illustrate **mechanisms**; they do not calibrate any real portfolio and are not investment advice.

> 📒 **Practice.** Workbook, chapter 7: applications 7.1 to 7.8 (price and duration of a bond, liability of a life portfolio, matching, curve shocks, efficient frontier, risk contributions, estimation and shrinkage, surplus and simulation) and exercises 7.1 to 7.12.
