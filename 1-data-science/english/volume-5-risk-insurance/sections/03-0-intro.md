# Chapter 3: Risk Measures and Stress Tests

> "A risk figure is an answer to a question. Before reading it, you have to find the question."

The first two chapters put numbers on *individual* risks: the probability that a borrower does not repay, the claims cost of an insurance contract. But neither the bank nor the mutual insurer lives contract by contract. They live **as a portfolio**, with thousands of risks that offset each other one day and add up the next, and it is the **loss of the whole portfolio** that decides whether they stay solvent. This chapter teaches you to summarize that loss in a few numbers, to compute them in several ways, to **put them to the test** with extreme scenarios, and then to check that they hold up against reality.

One sentence runs through the chapter: **a risk number only has meaning with its definition, its horizon, its confidence level… and its uncertainty**. The one-day *value at risk* (VaR) at 99% and the ten-day VaR at 99% do not answer the same question; the VaR and the average loss beyond the VaR (the *expected shortfall*) do not say the same thing about the tail of the distribution; a model calibrated on a calm period goes wrong precisely when the period stops being calm. We will see this on simulated data whose truth we know: so we will be able to do what real life almost never allows, **judge each method against what really happened**.

## The path of this chapter

- **3.1 VaR and expected shortfall.** Define a loss, a quantile, a horizon. Compute the VaR with the normal distribution (the formula is proved), from history, by simulation, and with a model of changing volatility (EWMA, GARCH). Understand expected shortfall, prove why the VaR is not a *coherent* measure, and measure the uncertainty of a tail figure.
- **3.2 Stress tests and scenarios.** Answer the question "what if?": sensitivities, historical and hypothetical scenarios, a *macroeconomic* scenario linked to credit defaults by a statistical model, an interest rate shock, a *reverse* stress test, and why correlations rise when everything goes wrong.
- **➕ 3.3 Operational, market, and liquidity risk.** The loss distribution approach (frequency × severity) applied to operational incidents, the risk contributions of a market portfolio, and a first look at liquidity.
- **➕ 3.4 Backtesting and model validation.** The Kupiec and Christoffersen tests, the "traffic light", checking the expected shortfall, and the independent validation of a model, with a risk of its own: **model risk**.
- **Chapter summary**, then, in the **workbook**, eight applications and twelve exercises with solutions.

This chapter builds on Volume II (logistic regression, section 2.2; GARCH models, section 4.4; extreme values, section 6.5) and on Volume III (validation, chapter 1; metrics and calibration, chapter 5). It prepares chapter 4: the Basel and Solvency regulatory frameworks *require* risk measures, and we will know what they are worth.

## The chapter's data

> 📦 **Data (simulated, fixed seeds).** Four datasets, all made by `build/risk_data5.py`, which therefore knows the truth.
> - `market_returns.csv`: 4,000 business days of daily returns for five assets (two equity baskets, bonds, listed real estate, commodities). Volatility changes over time (GARCH model) and the market alternates between a **calm** regime and a **stress** regime (volatility doubled, correlations up); `market_truth.csv` gives the true regime of each day.
> - `macro_default_rates.csv`: 80 quarters of macroeconomic variables (growth, unemployment, change in house prices) and the annualized default rate of a credit portfolio, with a recession in quarters 49 to 55.
> - `yield_curve.csv`: 120 months of a yield curve with nine maturities, with a cycle of rising rates between months 60 and 90.
> - `operational_losses.csv`: ten years of operational incidents (fraud, execution errors, IT failures, sales practices) with gross loss, recovery and net loss.
>
> The example portfolio belongs to a fictional institutional investor: **\$100M** split into 35% equities A, 15% equities B, 30% bonds, 10% real estate and 10% commodities. All losses are expressed in **millions of dollars** and counted as **positive** (a loss of 2 means that the portfolio lost \$2M).

```python hide
import sys
sys.path.insert(0, "build")
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib.pyplot as plt
import style
from style import BLUE, ORANGE, AQUA, VIOLET, RED, INK2, MUTED
import tools_ch03 as T3
style.setup()
r, regime = T3.load_market()
rg = regime.values
L = T3.portfolio_losses(r)
print("days:", len(L), "| share of stress days:", round((rg == "stress").mean(), 3))
T3.num("n_days", len(L), "d")
T3.num("stress_share", 100 * (rg == "stress").mean(), ".1f")
T3.num("sd_calm", L[rg == "calm"].std(), ".2f")
T3.num("sd_stress", L[rg == "stress"].std(), ".2f")
T3.num("ratio_sd", L[rg == "stress"].std() / L[rg == "calm"].std(), ".1f")
```
<!--output-->
```text
days: 4000 | share of stress days: 0.07
NUM n_days 4000
NUM stress_share 7.0
NUM sd_calm 0.57
NUM sd_stress 1.56
NUM ratio_sd 2.7
```

A first look is enough to see what is at stake: the standard deviation of the portfolio's daily loss is \$0.57M in the calm regime and \$1.56M in the stress regime, 2.7 times more, although stress days are only 7.0% of the 4,000 days observed. Almost all the difficulty of the chapter lies in this asymmetry: **the tail of the distribution is made by a minority of days that do not look like the others**.
