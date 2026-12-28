# Chapter 7: ➕ Asset-Liability Management and Portfolio Theory

> "An insurance policy sold today is a promise payable in twenty years. The risk is not in the promise, nor in the investments: it is in the gap between the two."

> 🧭 **Additional chapter.** This chapter is optional: chapters 1 to 4 can be read without it. It is for those who will have to **decide how to invest the premiums collected** (in insurance) or **how to fund loans with deposits** (in banking). It assumes the notions of return, variance and covariance (Volume I) and goes back to the risk measures of chapter 3 (VaR and expected shortfall, section 3.1).

The previous chapters put numbers on risks **one by one**: a borrower's probability of default (chapter 1), the claims cost of a portfolio (chapter 2), the largest loss on a set of positions (chapter 3), the capital the regulator requires (chapter 4), the mortality of a generation (chapter 5), the cost of a protection (chapter 6). One question remains, the one the finance department asks once all these numbers are on the table: **what will the mutual insurer (or the bank) use to pay what it has promised, and what happens if the markets move?**

This question has two faces. The first is **asset-liability management** (ALM): the promises made to policyholders or depositors form a **liability**, that is, a schedule of future payments; the investments form the **asset**. When interest rates change, the two do not move by the same amount, and it is their **difference**, the surplus, that absorbs the shock. The second face is **portfolio theory**: given assets with uncertain, correlated returns, how should we split capital between them to get the best tradeoff between expected return and risk? The chapter starts with the first, moves on to the second, then brings them together.

## The path through this chapter

- **7.1 Asset-liability management**: the balance sheet as two schedules, present value, **duration** and **convexity** (with their proof), building the **liability of a life insurance portfolio** from life tables, the **duration gap**, **immunization** and its conditions, curve shocks that are not parallel, a bank's repricing schedule, and what the (simulated) history of interest rates would have done to the surplus.
- **7.2 Portfolio theory**: return and risk of a portfolio (matrix formulas), the **efficient frontier** with two and then five assets, the minimum-variance portfolio, the Sharpe ratio, **risk contributions**, the idea of the CAPM, how fragile the estimates are (returns, covariances, shrinkage) and what becomes of diversification **in times of stress**.
- **7.3 From the efficient frontier to asset-liability management**: the **surplus** as the thing to optimize, allocation under a risk constraint, the **VaR and expected shortfall of the surplus**, a ten-year simulation of the funding ratio, and the limits of everything that came before.
- **Chapter summary.**

> 📒 **Practice.** Workbook, chapter 7: eight applications (price and duration of a bond, liability of a life portfolio, matching, curve shocks, efficient frontier, risk contributions, estimation and shrinkage, surplus and simulation) and twelve exercises with solutions.

## The data of the chapter

> 📦 **Data (all simulated).** `yield_curve.csv`: 120 months of zero-coupon yield curves at nine maturities (from 3 months to 30 years). `market_returns.csv`: 4,000 days of returns on five asset classes (two equity indices, bonds, real estate, commodities), and `market_truth.csv`, the true regime (calm or stress) of each day, which **nobody knows** in reality. `life_portfolio.csv`: 20,000 life insurance contracts observed from 2015 to 2019, and `population_mortality.csv`, the mortality of the population by sex and age, used to build the life table.

Three precautions to keep in mind throughout the chapter.

> ⚠️ **Honesty.** (1) The data are **simulated**, and the two market datasets (`yield_curve.csv` and `market_returns.csv`) were simulated **independently**: interest rates and equities are therefore uncorrelated here, whereas they are correlated in reality (and this correlation matters a great deal to an insurer). (2) The "balance sheet" built in this chapter is a **toy**: a liability with fixed benefits, no lapses, no future improvement in mortality, no expenses, no credit spread. It is there to understand mechanisms, not to calibrate a portfolio. (3) This chapter is **not investment advice**: the allocations we obtain depend on a simulated history and on assumptions that are stated each time.

The chapter's tools fit in a module written by hand, `build/tools_ch07.py`. It builds the mutual insurer's **toy balance sheet**: the liability is the expected schedule of death benefits on the contracts in force on January 1, 2020, and the asset is worth 10% more than the present value of this liability.

```python hide
import os, sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, "build")
import style
from style import BLUE, ORANGE, AQUA, VIOLET, RED, MUTED, INK2
style.setup()
import tools_ch07 as T

def NUM(k, v):
    print("NUM", k, v)

b = T.BalanceSheet(surplus=0.10)
NUM("surplus_init_pct", 100 * (b.A0 / b.L0 - 1))
NUM("n_contracts", b.n_contracts)
NUM("L0_M", b.L0 / 1e6)
NUM("A0_M", b.A0 / 1e6)
```
<!--output-->
```text
NUM surplus_init_pct 10.000000000000009
NUM n_contracts 16908
NUM L0_M 460.2259525825695
NUM A0_M 506.24854784082646
```
