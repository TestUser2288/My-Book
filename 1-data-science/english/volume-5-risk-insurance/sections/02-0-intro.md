# Chapter 2: Actuarial Modeling

> "Selling a promise before knowing what it will cost: that is the trade."

A mutual insurer sells, today, a coverage whose cost will only be known in several months, sometimes in several years. Yet it must set **the price** of that coverage (pricing), and then **put aside the money** that claims which have already happened will still cost (reserving). These two decisions rest on statistical models, and they have no exact equivalent in the bank of the previous chapter: the insurer *inverts the production cycle*. It collects first and pays later, and the gap between the two is a **risk** that it has to measure.

This chapter is the technical heart of the volume for anyone who works in insurance. It takes tools you already know (the generalized linear models of Volume II, the out-of-time validation of Volume III) and gives them their professional vocabulary: frequency, severity, pure premium, loadings, development triangle, reserve. It rests on one guiding idea: **an insurance model is never judged on its likelihood, but on what happens the following year**. Since the data are simulated, we will even have the rare luxury of comparing our estimates with the **programmed truth**.

## The path of this chapter

- **2.1 Frequency and severity models**: we split the cost of a contract into a *number* of claims and an *amount* per claim; we learn to count (Poisson, negative binomial), to describe heavy-tailed amounts (Gamma, generalized Pareto) and to rebuild the annual claims cost of a portfolio (collective risk model).
- **2.2 Pricing and building the tariff**: from the pure premium to the commercial tariff; two models (frequency × severity) or a single one (Tweedie); validation on a year that was not used; what a tariff that is too coarse costs (adverse selection).
- **2.3 Claims reserving**: the development triangle, the *chain ladder* method, the tail, and how to judge a reserve *in hindsight*.
- **➕ 2.4 Pricing GLMs and credibility theory**: under the hood of the GLM (deviance, tests, splines, regularization), Bühlmann–Straub credibility, comparison with boosting.
- **➕ 2.5 Chain ladder, Bornhuetter–Ferguson, Mack, bootstrap**: four ways to estimate a reserve *and its uncertainty*, and what makes them fail.
- **➕ 2.6 Health insurance**: costs, adverse selection, moral hazard, morbidity table.

Sections 2.4 to 2.6 are **optional**: they go deeper, but nothing later depends on them. Chapter 6 (reinsurance) takes up the heavy-tailed severity of section 2.1; chapter 3 (risk measures) and chapter 4 (Solvency) take up the quantiles of the annual claims cost.

## The data of this chapter

> 📦 **Data (simulated).** Four datasets, made by `build/risk_data5.py` with fixed seeds. **Nothing is real**: the mutual insurer, its policyholders and their claims are fictional, and that is what allows us to reveal the programmed parameters at the end of each study.
> - `auto_policies.csv`: 100,000 *policy-year* rows (2022 to 2024), with the exposure (fraction of the year covered), the driver (age), the vehicle (age, power), the zone ("Zone A" to "Zone F"), the bonus-malus, the use, the fuel and the number of claims.
> - `auto_claims.csv`: the 5,722 corresponding claims, property damage (90%) or bodily injury (10%), with their amounts.
> - `triangle_liability.csv`, `triangle_property.csv`, `triangle_shock.csv`: three payment triangles (ten accident years), with their `*_truth.csv` files that contain the actual **future** payments.
> - `health_members.csv`: 39,112 *member-year* rows with the costs by item (section 2.6).

We will follow a simple rule for pricing: **we estimate on 2022 and 2023, we judge on 2024**. Amounts are **restated in 2024 dollars** whenever we compare years with each other (cost inflation is about 4% per year).

```python hide
import os, sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np, pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import style
from style import BLUE, ORANGE, AQUA, VIOLET, RED, INK, INK2, MUTED
from tools_ch02 import *
style.setup()


def NUM(key, value):
    """Prints a number quoted in the prose: the text is checked against this output."""
    print("NUM", key, value)


pol, clm = load_policies()
INFL = 1.04
clm = clm.merge(pol[["policy_id", "power", "zone", "age_class"]], on="policy_id")
clm["adj"] = clm["amount"] * INFL ** (2024 - clm["year"])      # amounts in 2024 dollars
health = pd.read_csv("data/health_members.csv")
NUM("n_pol", len(pol)); NUM("n_clm", len(clm)); NUM("n_health", len(health))
```
<!--output-->
```text
NUM n_pol 100000
NUM n_clm 5722
NUM n_health 39112
```

## One reading rule for the whole chapter

In this volume, **a model figure is never given alone**: it comes with its uncertainty, or with a comparison to the truth when we have it. This has been the common thread of the series since Volume III (rigorous evaluation), and it matters even more here: a tariff or a reserve commits money, and the gap between a *precise* figure and a *correct* figure has to be paid for.
