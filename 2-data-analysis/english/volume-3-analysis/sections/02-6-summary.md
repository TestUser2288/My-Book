## Chapter 2 summary

You can now:

- **formulate a test**: a null hypothesis and an alternative, a statistic, a p-value read correctly (the probability of a gap at least this large **if nothing were going on**), a significance level fixed in advance, two possible errors (type I, type II), and a **confidence interval** to state the size of the effect;
- **avoid the five misreadings** of the p-value, and never confuse **significant** with **important**, or **not significant** with **absent**;
- **choose a test** according to the variable, the number of groups, and the independence of the observations: two proportions ($z$, chi-square, Fisher), two means (Welch), skewed distributions (Mann-Whitney, bootstrap), paired measurements (paired $t$, Wilcoxon), several groups (ANOVA, Tukey, Kruskal-Wallis), breakdowns (chi-square);
- **design an A/B test**: unit drawn at random, primary metric, guardrail metrics, size and duration fixed in advance, decision rule; and **read** a test starting with the **split** (sample ratio mismatch), then the overall gap and its interval, then the **corrected** subgroups (Holm);
- **spot the traps**: peeking (a test with no effect "wins" in one case out of four), comparing several subgroups, novelty effect, interference;
- **measure a correlation** (Pearson, Spearman, Kendall) and its interval (Fisher transformation), and **remove** the part that a season or a trend creates; do not conclude to a cause without an experiment;
- (optionally) **compute the power** of a test, the **sample size** required, the **minimum detectable effect**, and the **duration** of a test with the real traffic.

Here is what the chapter measured, with the **built-in truth** where there is one.

| Question | What the analysis gave | Built-in truth |
|---|---|---|
| Email: does subject line B increase purchases? | +0.47 points (CI −0.16 to +1.09), $p=0.14$: inconclusive | +0.4 points, real: **power of 24%**, 30,400 per group would have been needed |
| Email: opens, clicks | +4.27 and +1.00 points, highly significant | real effect on opens, passed on to clicks |
| Amount per contact | +\$0.37 (CI −\$0.39 to +\$1.09): no conclusion; 1% of contacts make up 60% of the dollars | no effect on the order value of buyers |
| Checkout page: 50/50 split? | 48.1% of B, $\chi^2=56$: **sample ratio mismatch** | bot filter applied to group B only (−20% of desktop sessions) |
| Checkout page: effect by device | mobile +0.57 pts, $p=0.025$, **0.075 after Holm** | +0.75 pts on mobile, 0 elsewhere: real effect, not demonstrated after correction |
| Looking at an A/A test every day | about 1 test in 4 "wins" on at least one day | no effect |
| Advertising × orders | correlation 0.53, **0.11 within the same month**; controlled coefficient 0.006 (CI −0.0004 to +0.0124) | +1.5% for \$1,000 a week, that is, 0.0035: inside the interval |
| Promotion × orders | raw correlation 0.07 (−0.01 with revenue); controlled effect +19% (CI +14% to +24%) | +18% |
| Independent time series | 41% of pairs with $|r|>0.5$; almost none on the changes | no relationship |

Four ideas go beyond this chapter. **A test is prepared before it is read**: the effect that matters, the size required, and the decision rule are written down before the launch. **The confidence interval is more informative than the p-value**: it gives the size and the uncertainty. **Looking often, comparing a lot, stopping early** all multiply false positives: fix the analysis plan in advance. **A correlation is a question**: season, trend, and selection create one easily; an experiment remains the best way to settle the matter. Chapter 3 extends this last idea: **regression** makes it possible to compare "all else being equal" when an experiment is impossible.

> 📒 **Practice.** Workbook, chapter 2: applications 2.1 to 2.8 (shuffling the labels, reading an email test, sample ratio mismatch and subgroups, stopping early, correlation within the same season, series with a trend, choosing a test, size and duration of a test) and exercises 2.1 to 2.14.
