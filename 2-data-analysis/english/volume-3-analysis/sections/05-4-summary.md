## Chapter 5 summary

You can now:

- **decompose** a series into **trend, season, and residual**, additive or multiplicative, and recognize that the season is multiplicative when its size grows with the level (the December/February ratio stays close to 2.5 while the difference in dollars increases);
- **compare honestly**: with the same period last year, or over a rolling twelve months, never consecutive months of a seasonal series; **add up** the amounts before computing a percentage;
- **compute seasonal indices** by hand (ratio to the centered moving average, averaged by position, normalized), **deseasonalize**, and use `seasonal_decompose` and STL;
- **measure a trend** by the slope of the logarithm of the deseasonalized series, with errors robust to autocorrelation, and read it with its interval; separate underlying growth from a **break** (the price rise of 2025);
- **take the calendar into account** (weekday, length and composition of the months) and **deal with incidents**: find them (exact checks, robust z-score), choose a threshold according to the cost of mistakes, correct or flag, and document it;
- **smooth** (simple, centered, exponential moving average) while knowing the lag and the false regularity;
- **forecast** with simple baselines, **evaluate** without temporal leakage, with a suitable measure and at several origins, **give an interval** and check it, and know the **floor** set by chance;
- (optionally) **regress** on calendar and decision indicators, **compare** with a seasonal ARIMA model, **forecast by channel**, measure the effect of the **horizon**, build **scenarios**, and derive decisions about staff and stock.

The chapter's numbers, which answer the owner:

| Question | What we measured |
|--------------------|----------------------------------------|
| Are sales really growing? | yes: 8.2% a year on average (interval 6.4% to 10.0%); with the 2025 price rise set apart, 6.5% of underlying growth (3.6% to 9.6%) and a 3.5% jump in level (-0.8% to 8.0%) |
| Comparison with last year | +4.4% in 2024, +11.4% in 2025; rolling twelve-month growth from 4.4% at the end of 2024 to 11.4% at the end of 2025 |
| Season | December 1.583 times an average month, February 0.677; Saturday 1.390 times an average day, Sunday 0.657 |
| Incidents | at the threshold of 3.5, 4 statistical incidents out of 7 found (and 4 false alarms); at the threshold of 3, 7 out of 7 (and 11 false alarms) |
| Forecasting 2025 from 2023-2024 | seasonal naive: MAPE 10.2%; with growth: 7.2%; trend × indices: 7.0%; Holt-Winters: 7.1%; these last three underestimate the year by about 6% (change of regime) |
| Forecasting 28 days, day by day | MAE of \$718 a day for Holt-Winters, floor set by chance of about \$630; on the 28-day total, the error is 7.2% for the best method |
| Next December | \$191,934 (cautious), \$195,795 (central), \$201,669 (with a price rise of 3%); model: \$190,904 |

**The thread running through the chapter fits in one sentence: a time series is read by separating what comes back from what changes, and a forecast is judged by its ability to beat a simple number, with the uncertainty written next to it.** The most costly errors are not errors of modeling; they are **changes of regime** (a price rise, a new competitor) that nobody could see in the history, and that we must name rather than let a model absorb them.

> 🧭 **In practice: checklist for a time series analysis.**
> 1. Is the time step that of the decision (day, week, month)? Are the months comparable (length, calendar)?
> 2. Have we looked for incidents and breaks before decomposing, and recorded what we did about them?
> 3. Is the comparison made with the same period last year (or over a rolling twelve months)?
> 4. Has a seasonal naive baseline been computed, and does the chosen method clearly beat it?
> 5. Is the evaluation done in time (without leakage), with a stated measure and, if possible, several origins?
> 6. Does every forecast come with an interval or scenarios, and with what would change them?

Chapter 6 deals with a subject that touches everything so far: how to **choose** the numbers we follow, that is, design **key performance indicators** (KPIs), connect them in a **tree**, and set **targets** and **thresholds** that keep us from reacting to noise.

> 📒 **Practice.** Workbook, chapter 5: applications 5.1 to 5.9 (components and comparisons, seasonal indices and decomposition, calendar, incidents, moving averages, forecasting 2025, several origins, regression with indicator variables, next December and planning) and exercises 5.1 to 5.12.
