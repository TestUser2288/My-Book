## Chapter 4 summary

You can now:

- **describe** a time series (trend, season, noise, accident) and **decompose** it (classical method, robust STL), working on the **logarithm** when the season is proportional to the level;
- define **stationarity**, measure memory with the **autocorrelation** and the **partial autocorrelation**, and test for white noise (**Ljung-Box**) and for a unit root (**ADF**, **KPSS**) while knowing the limits of these tests (low power, a Dickey-Fuller distribution that is not normal);
- tell a **deterministic trend** from a **stochastic trend**, and avoid **over-differencing**;
- build **AR, MA, ARMA, ARIMA, SARIMA** and **SARIMAX** models, know their stationarity and invertibility conditions, follow the **Box-Jenkins** method (identification, estimation, diagnosis, forecasting) and read residual diagnostics;
- **forecast** with intervals, go from logarithms back to dollars, and **evaluate honestly**: time-based splits, simple benchmarks, MAE, RMSE, MAPE, **MASE**, block bootstrap, **rolling-origin validation**, forecast combination;
- understand that a single test set is **noisy**: the model that is best on average does not always win (4.3.8);
- (optionally) model **several series** (VAR, Granger causality, **cointegration**, spurious regression), **volatility** (GARCH), **state space models** and the **Kalman filter** (exponential smoothing, missing data), and put **Prophet** and the modern libraries in context.

> 📒 **Practice.** Workbook, chapter 4: applications 4.1 to 4.4 and exercises 4.1 to 4.13.

Chapter 5 moves to another world: no longer a series that evolves **in calendar time**, but an event whose **waiting time** we measure, with the special challenge of **censoring**: how long does a customer stay loyal, when some of them are still customers today?
