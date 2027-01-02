## Chapter 1 summary

You can now:

- **explore** a single variable with the three-move method (summarize, draw, write one sentence): median, quartiles, and percentiles for a skewed variable, **log scale** for amounts, **one bar per value** for a discrete variable, **sorted bars** for a categorical one, a **line** for a series;
- **choose the bins** of a histogram (Sturges' and Freedman-Diaconis rules, trying two or three values) and avoid three reading pitfalls: the mean, the truncated axis, too many bins;
- **explore relationships** according to the type of the two variables (scatter plot and correlation, boxes and means with intervals, cross-tabulations and profiles, correlation matrix), and read a **measure of strength** such as Cramér's V;
- **recognize a confounder** (the season) by comparing "within the same season", and a **Simpson's paradox** (promotion days bring in less on average, but more within the same month);
- **measure regular patterns** (index by day of the week and by month) and a **change of level** at constant composition (the 3% price increase);
- **detect incidents** with a local reference, a relative gap, and a robust z-score (MAD), **evaluate** the method with precision and recall, and **tell apart** an error, an event, and a poorly known regularity;
- (optionally) **run through an exploration checklist**, automate its first round, and write the one-page report.

The following table sums up **what we measured** on the shop's data, with the **built-in truth** when it is known.

| Question | Measured result | What to remember |
|---|---|---|
| Order value: mean and median | \$100.4 and \$79.8; skewness 1.85 | six orders out of ten are below the mean; report the median |
| The "68%" rule on order value | 78.2% within one standard deviation | do not read the standard deviation as you would for a bell curve |
| Order value, in logarithms | skewness −0.71 | the log scale brings the shape closer to a bell |
| Bins of a histogram | 17 (Sturges) against 177 (Freedman-Diaconis) | try two or three values |
| Delivery times | median 6 days; 96.2% in 8 days or less | for a service level, use percentiles |
| Annual revenue | \$1,139, \$1,189, then \$1,325 thousand (+4.4% then +11.4%) | strong season (low in February, peak in December) and a trend |
| Correlation advertising - orders | 0.53 overall, 0.10 within the same month | the season explains most of the link |
| Order value by channel | \$100.9, \$99.8, \$100.5 (overlapping intervals) | no detectable difference between channels |
| Delivery time by carrier | 5.2, 5.8, 6.7 days (separate intervals) | Carrier C is clearly slower |
| Return rate by channel | 3.1%, 6.7%, 9.0% (Cramér's V 0.118) | the channel matters for returns, not for promo codes (0.010) |
| Promotion and revenue | \$3,300 against \$3,339 overall, but more in every comparable month | Simpson's paradox: compare within the same season |
| Weekly rhythm | Saturday 1.39 times the average, Sunday 0.67 | there is no "typical day" |
| The 2025 price increase | invisible in the monthly order value; index 1.000 then 1.030 for the same products | compare at constant composition |
| The 1.5 interquartile range rule on revenue | 29 days flagged, 90% in November or December | the season creates false alarms |
| Incident detection (threshold 4) | 11 days flagged, 6 real ones out of 8: precision 55%, recall 75% | a threshold is a trade-off between false alarms and missed incidents |

The thread running through the chapter fits in one sentence: **before you model, look, draw, and compare comparable things**. Each result of an exploration is a **better question**: *does advertising drive sales within the same season? Does Carrier C explain the late deliveries? By how much does the promotion increase orders?* The following chapters answer them with tools that measure uncertainty: tests and A/B tests (chapter 2), regression (chapter 3), segmentation (chapter 4), time series (chapter 5).

> 🧭 **In practice: a checklist before you move on.**
> 1. You know what **a row** represents and what identifies it (introduction, 1.4).
> 2. Each important variable has **its sentence** (1.1); amounts have been looked at on a log scale.
> 3. Group comparisons have **intervals**, and you have looked for the confounder (1.2).
> 4. The **rhythms** (week, season) are known, the anomalies dated and **qualified** (error, event, regularity) (1.3).
> 5. The **one-page report** is written (1.4).

> 📒 **Practice.** Workbook, chapter 1: applications 1.1 to 1.7 (summarizing order value, choosing bins, scatter plots and season, comparing groups, weekly profiles and price index, detecting incidents, automatic report) and exercises 1.1 to 1.14.

Chapter 2 takes up the question that naturally follows exploration: **is this difference real, or due to chance?** That is the subject of hypothesis tests and A/B tests.
