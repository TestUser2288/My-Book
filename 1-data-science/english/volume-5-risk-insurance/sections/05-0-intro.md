# Chapter 5: ➕ Life Insurance

> "To insure a life is to put a price on a date that nobody knows, relying on what we know about all the others."

> 🧭 **Optional chapter.** The rest of the volume does not depend on it. It shows how the tools of the previous chapters (Poisson count model, likelihood, out-of-time validation, quantiles of a simulated distribution) serve another branch of actuarial work: the one where we promise to pay **in twenty, forty or sixty years**. It is best read after chapter 2 (frequency, severity, pricing) and chapter 3 (risk measures).

In non-life insurance (chapter 2), a contract lasts one year and we can correct ourselves every year: if the claims experience worsens, we raise the premium at renewal. In **life** insurance, the promise is a long-term one: an annuity paid until death, a sum guaranteed at a distant age, a premium set **today** for decades. The price of such a contract therefore rests on three ingredients: **a life table** (what is the probability of dying at each age?), **a discount rate** (what is a dollar paid in thirty years worth today?) and **a projection** (will tomorrow's mortality look like today's?). This chapter follows exactly that order.

## The path of this chapter

- **5.1 Life tables.** We go from observed deaths and exposures to rates, then to death probabilities, then to the table ($\ell_x$, $d_x$, $e_x$). We compare period tables and cohort tables, smooth with the Gompertz–Makeham law, and use an **actual-to-expected ratio** to measure whether insured people die less than the population.
- **5.2 Life insurance mathematics.** We discount: death benefit $A_x$, life annuity $\ddot a_x$, the relation $A_x = 1 - d\,\ddot a_x$, level premiums from the equivalence principle, policy reserves, and the sensitivity to the technical interest rate and to the table.
- **5.3 The Lee–Carter model.** We model the **trend**: $\ln m_{x,t} = a_x + b_x k_t$. We fit it by singular value decomposition, project the index $k_t$, **compare with the programmed truth**, and quantify the **longevity risk** of an annuity portfolio.

The common thread is that of the volume: **put a number on a risk, then prove that the number holds**. Here the answer has a fortunate feature: the data are simulated from a known model, so that every estimate can be compared with the truth, which reality never allows.

## The chapter's data

> 📦 **Data.** Two datasets, both **simulated** (fixed seeds; generator `build/risk_data5.py`).
> - `population_mortality.csv`: the deaths and the exposures to risk of a **fictional population**, by sex (F, M), age (0 to 99) and year (1980 to 2019), that is, 8,000 rows. Its mortality follows a Lee–Carter model **exactly** (section 5.3), with a known truth: `mortality_truth.csv` ($a_x$, $b_x$) and `mortality_true_kt.csv` ($k_t$).
> - `life_portfolio.csv`: 20,000 contracts of a fictional mutual insurer (10-year or 20-year term, whole life), observed from 2015 to 2019, each with its issue age, sum insured, observed exposure and death indicator. The mortality of the insured was programmed at **75% of that of the population**.
>
> None of the data are real: the orders of magnitude are plausible, but the life expectancy at birth (about 74 years for the women of this fictional population) is not that of any given country.

```python hide
import os, sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import style
from style import BLUE, ORANGE, AQUA, VIOLET, RED, INK, INK2, MUTED
from tools_ch05 import *
style.setup()


def NUM(key, value):
    """prints a number quoted in the prose (reread by hand during checking)"""
    print("NUM", key, value)


pop = load()
M = {s: surface(pop, s) for s in "FM"}
E = {s: surface(pop, s, "exposure") for s in "FM"}
D = {s: surface(pop, s, "deaths") for s in "FM"}
AX, BX, KT = truth()
pf = pd.read_csv(os.path.join(DATA, "life_portfolio.csv"))
NUM("n_pop", len(pop)); NUM("deaths_pop", int(pop["deaths"].sum()))
NUM("n_contracts", len(pf)); NUM("deaths_pf", int(pf["deaths"].sum())); NUM("expo_pf", round(pf["exposure_2015_2019"].sum()))
```
<!--output-->
```text
NUM n_pop 8000
NUM deaths_pop 6596675
NUM n_contracts 20000
NUM deaths_pf 832
NUM expo_pf 84909
```

A glance at a few rows of the population dataset is enough to fix the vocabulary: one row per year, age and sex, with the **exposure** (the number of person-years lived in the cell) and the observed **deaths**.

```python
print(pop[(pop["year"] == 2019) & (pop["sex"] == "F")].iloc[[0, 30, 60, 90]].to_string(index=False))
```
<!--output-->
```text
 year  age sex  exposure  deaths        m
 2019    0   F   98750.0     332 0.003362
 2019   30   F   51759.3      37 0.000715
 2019   60   F   25642.5     340 0.013259
 2019   90   F   14196.2    4154 0.292614
```

> 📒 **Practice.** Workbook, chapter 5: applications 5.1 to 5.8 (period tables, smoothing and graduation, actual-to-expected ratio, actuarial values, reserves, Lee–Carter, longevity risk, out-of-time validation) and exercises 5.1 to 5.12.
