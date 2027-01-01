## Chapter 1 summary

You can now:

- **summarize** a variable by its **center** (mean, median, mode, trimmed mean), its **spread** (range, quartiles, interquartile range, standard deviation, coefficient of variation), and its **shape** (skewness, kurtosis, outliers by the 1.5 interquartile range rule), and **choose** the summary that answers the question asked;
- **avoid** two pitfalls of averages: the unweighted average of ratios (go back to the totals) and **Simpson's paradox** (compare comparable groups);
- **find the same summaries** in Excel, in R, and in pandas, knowing the conventions that set them apart (inclusive or exclusive quartiles, $n$ or $n-1$);
- **recognize** the distribution that describes a phenomenon: **binomial** for successes out of $n$ trials, **Poisson** for events in an interval (variance = mean, valid within a homogeneous group), **normal** for a bell-shaped quantity (68-95-99.7 rule, $z$-score), **log-normal** as a first approximation for amounts; and **check it** with a quantile-quantile plot;
- **measure sampling error**: standard error $\sigma/\sqrt n$, central limit theorem, **confidence interval** of a mean and of a proportion, required **sample size**; and tell apart the error due to chance, **selection bias** (which no size can fix), and measurement error;
- **measure a relationship** (Pearson's and Spearman's correlation), **draw** before computing (Anscombe's datasets), spot a **confounder** by comparing "within the same season", be wary of spurious correlations, and state the four explanations of a correlation (cause, reverse cause, confounding, chance);
- (optionally) do the **everyday calculations**: percentage points and percent, compounding changes, compound annual growth rate, comparison with the same month, weighted averages, price-volume breakdown, margin, markup, and sales tax, rounding.

The following table sums up **what we measured** on the shop's data, with the **built-in truth** when it is known:

| Question | Measured result | What to remember |
|------------------------|------------------------|------------------------|
| Mean and median order value | \$100.4 and \$79.8 | 61% of orders are below the mean: report both |
| Spread of order values | standard deviation \$81, CV 0.80; skewness 1.85 | the mean alone is a poor portrait |
| Return rate: average of the channels or overall rate | 6.24% against 5.96% | go back to the totals |
| Age of customers and the 68-95-99.7 rule | 66%, 97%, 99.8% | age is roughly normal; order values are not |
| Standard error of the mean of 100 orders | \$8.1 (formula: \$8.2) | quadrupling $n$ halves the error |
| 95% interval: actual coverage | 94.2% of the 1,000 intervals contain the truth | "95%" describes the method |
| Orders per customer: drawing customers or orders | 6.1 against 15.9 (truth: 6.1) | size does not fix a selection bias |
| Correlation between advertising spend and revenue | 0.42 overall, 0.05 within the same month | the season is a confounder |
| Effect of advertising spend (per \$1,000 a week) | +32% naive, +0.7% adjusted (truth +1.5%) | the effect is too small to be measured with these data |
| Effect of the promotion on orders | +8% naive, +19% adjusted (truth +18%) | adjusting for the calendar recovers the truth |
| Revenue growth 2023-2025 | CAGR 7.85% a year; in 2025, 67% driven by volume | separate price from volume |

The thread running through the chapter fits in one sentence: **a number is worth something only if you know what it summarizes, what it ignores, and how far off it can be**. An average without a spread, a percentage without a base, a correlation without an explanation or an interval are half-truths; fixing them is the most ordinary, and the most useful, part of the analyst's job.

> 🧭 **In practice: five questions before you publish a number.**
> 1. **Which summary?** (mean, median, percentile: which one answers the question?)
> 2. **What spread?** (standard deviation, quartiles: is the number representative?)
> 3. **What base?** (population, sample: how did the observations get into my file?)
> 4. **What precision?** (confidence interval, sample size)
> 5. **What explanation?** (correlation or causation: which confounders have I ruled out?)

> 📒 **Practice.** Workbook, chapter 1: applications 1.1 to 1.8 (summarizing order values, averages that mislead, Excel versus pandas, which distribution for what, simulating sampling, confidence intervals and bias, correlation and confounding, everyday math) and exercises 1.1 to 1.14.

Chapter 2 takes up the first everyday tool of the analyst: **Excel**. There you will find the summaries of this chapter again (averages, quartiles, percentages) in the form of formulas, then pivot tables and Power Query to import and transform data.
