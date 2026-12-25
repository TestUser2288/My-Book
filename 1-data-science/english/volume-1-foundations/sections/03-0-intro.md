# Chapter 3: Statistics

> "Probability goes from the **cause** to the **data**.
> Statistics travels the other way: from the **data** back to the cause."

In chapter 2, we *knew* the distribution (for example, "the conversion rate is 20.5%") and we computed the probability of observing certain data. In real life, it is the reverse: we **observe** data (400 orders) and we want to work out the distribution ("What is the true average order value? Is the Social channel really less profitable than the shop?"). That is the job of **statistics**.

## The path through this chapter

- **3.1 Descriptive statistics**: summarize the data and look at them (mean, median, quantiles, charts) before anything else.
- **3.2 Estimation**: deduce an unknown parameter from a sample (method of moments, maximum likelihood), and judge the quality of an estimator.
- **3.3 Confidence intervals**: give not a single figure, but an honest **range**.
- **3.4 Hypothesis tests**: decide, with a controlled risk, whether an observed effect is real or due to chance (tests on means and proportions, chi-squared, A/B).
- **3.5 p-values, power and multiple testing**: interpret results properly, size an experiment, avoid false positives.
- ➕ **Going further**: surveys (how to sample), and nonparametric methods (when you do not want to assume a distribution).
- **Chapter summary**, then, in the **workbook**, guided applications and solved exercises.

> 💡 **The common thread: a dataset of 400 orders.** Throughout the chapter we work on one and the same table of 400 orders from the shop (channel, amount, delivery time, satisfaction), supplied in `data/orders.csv`. It is **simulated** (fixed seed) so that you can reproduce every calculation, and you will see some very realistic phenomena in it: skewed amounts, differences between channels, a link between delivery time and satisfaction.

> 🧭 **Little code in this chapter.** The formulas, the proofs and the examples worked out by hand carry the content; the numerical results come from calculations run on the dataset (reproducible, and supplied with the book). Code appears only when a short call is instructive: we use `pandas` for tables (studied in detail in section 4.4) and `scipy.stats` for tests. The full simulations and the guided applications are in the **workbook**.
