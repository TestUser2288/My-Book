## Chapter 3 summary

You can now:

- **fit a line by least squares** (the slope is the covariance divided by the variance of $x$, $R^2$ the share of variability explained), and **read a results table**: coefficient, standard error, $t$, p-value, confidence interval, adjusted $R^2$;
- **move to several variables** and read a coefficient "all else being equal", knowing that it **changes with the control variables** (advertising goes from +31% to +0.1% once the season is controlled for);
- **handle categories** with dummy variables and a reference, **read percentage effects** ($e^{\beta}-1$) and elasticities, and **test an interaction** rather than assume it;
- **inspect a model**: residuals, robust standard errors (HAC), collinearity (VIF), Cook's distance;
- **tell explaining from predicting**: a model judged on days that were set aside;
- **translate into plain language**: sentences with effect, uncertainty, and conditions; relative and absolute; orders and revenue; effect plots; warnings about relative importance;
- (optionally) **model a yes/no**: odds, odds ratios, marginal effects, confusion matrix, AUC, calibration, and a **threshold** derived from a cost calculation.

The following table sums up **what we measured**, with the built-in truth:

| Question | Result | Built-in truth |
|---|---|---|
| Effect of a promotion day on orders | +19.2% (+13.5; +25.1) | +18% |
| Effect on revenue | +8.3% (+0.7; +16.4) | (20% off on 55% of orders) |
| Effect of \$1,000 of weekly advertising | +0.1% (−5.1; +5.7): not detected | +1.5% |
| Rain | −1.7% | about −1.7% |
| 2025 forecast (average error per day) | 4.4 orders (13%) | naive baseline: 6.7 |
| Odds ratio of a return, Website versus Shop | 3.1 (2.9; 3.3) | ≈ 3.2 (9% against 3%) |
| Other variables (price, category, discount, quantity) | no effect detected | no effect |

The thread running through the chapter fits in one sentence: **a coefficient is not a fact of nature, it is a model's answer to a precise question, with an uncertainty.** The effect of the promotion stands out clearly because it is large and there are many promotion days; that of advertising does not, because it is small and drowned in the season. In both cases, the right conduct is the same: **control for what misleads, show the interval, and say what the data cannot say.**

Regression explains **average** effects over all the days or all the customers. Chapter 4 turns to the **differences between groups** of customers (segmentation) and to their **evolution over time** (cohorts); chapter 5 comes back to time in order to **forecast** with specialized methods.

> 📒 **Practice.** Workbook, chapter 3: applications 3.1 to 3.7 (the line by hand, reading a table, the promotion and advertising model, diagnostics, forecasting, presenting to the owner, returns) and exercises 3.1 to 3.14.
