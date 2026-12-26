# Chapter 4: Time Series

> "Yesterday explains a little of today.
> Time series are the art of measuring *how much*."

So far, we have almost always assumed that our observations were **independent**: 400 orders drawn at random, 2,000 customers who never talk to each other. That assumption gave volume I all its power (the law of large numbers, the central limit theorem, confidence intervals), and the regressions of chapters 1 and 2 theirs.

It collapses as soon as we observe **the same thing over time**. The shop's revenue in March depends on February's: a good year pulls every month up, December is always the holiday month, and a shock like the one in 2020 lasts for months. The observations are **dependent**, and that dependence is both the **trap** (the formulas of volume I become wrong) and the **resource** (the past lets us forecast the future).

This chapter teaches you to read, model and forecast a time series, with a single series as its guiding thread: **ten years of the shop's monthly revenue** (January 2016 to December 2025).

## The path through this chapter

- **4.1 Stationarity, autocorrelation, decomposition**: what does it mean to "have a structure that is stable over time"? How do we measure the memory of a series (the autocorrelation function)? How do we separate trend, seasonality and noise?
- **4.2 ARIMA and seasonal models**: the AR and MA building blocks, the Box-Jenkins method, adding explanatory variables (promotions, COVID), checking the residuals.
- **4.3 Forecasting and evaluation**: forecasting, quantifying uncertainty, comparing models honestly (time-based splits, error measures, rolling-origin validation), and a first revelation about how the data were made.
- ➕ **Going further**: multivariate VAR models, cointegration and GARCH (4.4); state space models and the Kalman filter (4.5); Prophet and modern forecasting libraries (4.6).
- **Chapter summary**. The four guided applications and thirteen solved exercises of this chapter are in the **workbook** (look for the 📒 box at the end of a section).

> 💡 **How to work with this chapter.** The guiding thread is a **forecasting contest**: several models forecast the last 24 months of the series, which we will have set aside **from the very start**, before even looking at the data. You will see that the model that looks best on paper is not always the one that wins, and why. The book shows code only when it helps understanding (a few `statsmodels` calls); the simulations and figures are produced by hidden code, but every number quoted is reproducible, and the full applications are in the workbook, where you can type the code yourself, change the parameters and see what breaks.

> 📦 **The data.** The file `data/monthly_sales.csv` contains 120 months: `month`, `revenue` (in \$), `orders` (the number of orders), `promo` (1 if there was a promotion during the month) and `covid` (1 from March to June 2020, four months of partial closure). As in the previous chapter, these data are **simulated** with fixed seeds: we therefore know the truth, and we will reveal it at the end of section 4.3, to see whether the methods found it. Sections 4.4 and 4.5 also use separately simulated series, announced each time.

> 🧭 **Prerequisites.** Volume I (section 2.4 on the law of large numbers, section 3.3 on confidence intervals, section 3.5 on p-values, section 1.1 on eigenvalues) and chapter 1 of this volume (linear regression and its diagnostics, section 1.3). Deep down, ARIMA models are regressions whose explanatory variables are the past of the series itself.
