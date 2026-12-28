# Introduction: why risk modeling is a discipline of its own

> "We do not measure a risk in order to know it, but to decide what we can afford to lose."

## Where the earlier volumes left us

The first four volumes gave you a complete toolbox: **probability** and **statistics** (Volume I), **regression models** and **duration models** (Volume II), a **rigorous approach to predictive modeling** (Volume III), then the means to **put a model into service and monitor it** (Volume IV). With all this, you know how to build a model that predicts well, you know how to prove that it predicts well on data it has never seen, and you know how to keep it running.

This volume changes the **question**. Until now, we asked: *what is the best prediction?* We now ask: **how much can we lose, with what probability, and what do we do with that number?** A bank that lends money does not only want to know which borrowers may fail to repay; it has to decide **at what rate to lend**, **how much to set aside** and **how much capital to keep** in order to survive a bad year. A mutual insurer does not only want to predict the number of claims; it has to set a **premium**, build up a **reserve** for claims that have not been paid yet (or not even reported yet), and prove to a supervisor that it will be able to keep its promises.

In this volume, the common thread is therefore no longer a shop but two fictional organizations, **a bank** (a lender) and **a mutual insurer**, with no name and no country. Amounts are in \$. The data are, as always, **simulated** with fixed seeds, with one exception (a real dataset of credit card defaults, which you already met in Volume III): you will get exactly the same figures as in the book.

## A risk is a possible loss, with numbers attached

### Three ingredients

In everyday life, "risk" loosely means whatever could go wrong. In modeling, the word has a precise meaning: a risk is a **possible loss whose probability and size we can put a number on**. So there are always three ingredients: an **event** (a borrower does not repay, a driver reports an accident, a market collapses), the **probability** that this event happens over a given horizon, and the **financial consequence** if it does.

Credit is the simplest case to write down. For a loan, we write PD for the one-year **probability of default**, EAD for the **exposure at default** (what the bank has lent and has not yet got back when the borrower stops paying) and LGD for the **loss given default** (the share of that exposure that the bank never gets back, after security and recovery). The **expected loss** of the loan is the product of the three:

$$\text{EL} = \text{PD} \times \text{LGD} \times \text{EAD}.$$

Here are three loans, to be worked out by hand:

| Loan | EAD (\$) | PD | LGD | Expected loss (\$) |
|---|---|---|---|---|
| A | 10,000 | 1% | 45% | 10,000 × 0.01 × 0.45 = 45 |
| B | 20,000 | 4% | 40% | 20,000 × 0.04 × 0.40 = 320 |
| C | 5,000 | 10% | 60% | 5,000 × 0.10 × 0.60 = 300 |
| **Total** | 35,000 | | | **665** |

Loan B is four times as risky as A in terms of probability, but its expected loss is more than seven times as large: the exposure counts as much as the probability. And loan C, the smallest, costs almost as much as B because its probability of default and its loss given default are both high. These three abbreviations, PD, LGD and EAD, structure chapter 1 and come back in chapter 4 in the capital rules.

### The expected loss, and everything it leaves out

The expected loss is an **average**. It is useful: it is what we charge in the interest rate or in the premium, on the understanding that, over many contracts, the average losses will be covered by the income. But an average says nothing about what happens in **a bad year**, and yet it is that bad year that causes bankruptcy.

Take a portfolio of 10,000 identical loans: an EAD of \$10,000, a PD of 2%, an LGD of 45%. The expected loss is 10,000 × 10,000 × 0.02 × 0.45, that is, \$900,000. Let us imagine two worlds.

- **Independent defaults.** Each borrower defaults or not, regardless of the others. The number of defaults then follows a binomial distribution: 200 on average, with a standard deviation of about 14. It is very unlikely that we would see many more: even in the worst one-thousandth of cases, we barely exceed 245 defaults.
- **Correlated defaults.** The borrowers share a **common factor** (the state of the economy): when the economy does badly, many of them default together. Each one keeps its average probability of 2%, but the defaults are no longer independent.


![Distribution of the annual loss of the same portfolio of 10,000 loans (expected loss: \$0.9M), in two worlds. Left, independent defaults: everything is concentrated around the mean. Right, defaults correlated through a common factor: the mean is the same, but the distribution has a long tail.](figures/ch00-tail-loss.png)

The two portfolios have **the same expected loss**, \$900,000. Yet in the independent world, the loss in the worst one-thousandth of years is about \$1.1M, that is, 22% more than the average; in the correlated world, it is about \$7.8M, nearly **nine times** the expected loss. A bank that had kept "a little more than the expected loss" in reserve would go bankrupt in the second world.

> 💡 **The central idea of the volume.** What threatens a financial institution is not the **average** loss but the **tail**: the rare years in which everything goes wrong at the same time. We therefore separate the **expected** loss (which we forecast and charge for) from the **unexpected** loss (the gap between a bad year and the average), for which we **tie up capital**. Measuring this tail (VaR, expected shortfall, regulatory capital) is the subject of chapters 3 and 4.

This experiment also teaches a modeling lesson: **the correlation does not show up in the data of any single loan**. A model that predicts perfectly the probability of default of each borrower taken alone would still give, here, a completely false picture of the risk of the portfolio. We will meet this common factor again in the Basel formula (section 4.1).

## Three trades, one logic

This volume covers three broad fields. Their vocabularies differ, but their structure is the same: a **random loss**, modeled in two steps (how many times, then how much each time; or a probability, then an amount), and a **decision** that the number informs.

| Field | What is random | Decision that the number informs | Chapters |
|---|---|---|---|
| **Credit** (the bank) | a borrower's default, the loss it leaves behind | grant or decline a loan, set its rate, provision, tie up capital | 1, 3, 4 |
| **Insurance** (the mutual insurer) | the number and cost of claims, the date they are settled, how long people live | set a premium, build up reserves, choose reinsurance, check solvency | 2, 4, 5, 6 |
| **Markets and capital** | the value of a portfolio of assets, the yield curve, operational losses | measure a risk, simulate a shock, match assets to liabilities | 3, 7 |

The same mechanism appears everywhere: a **frequency model** (how many) and a **severity model** (how much each time) combine into an **aggregate loss**, whose tail we study. For a loan portfolio, the "frequency" is the number of defaults and the "severity" is EAD × LGD; for car insurance, they are the number of claims and their cost; for operational risk, the number of incidents and their amount. Learn this pattern once, and you will recognize it throughout the volume.

## The loop: measure, decide, validate

Risk modeling follows a loop in three steps, which each chapter goes through in its own way.

1. **Measure.** Estimate a probability, a distribution or a cost from data. The tools are those of the earlier volumes (logistic regression, GLMs, time series, machine learning methods), but the number produced is not a "prediction" to be judged case by case: it is an **estimate** of a quantity (a probability, an expected value, a quantile) whose uncertainty we must know.
2. **Decide.** Turn this number into an action: a **price** (the premium, the interest rate), a **reserve** (the money set aside for a debt whose amount we do not know yet), a **capital** requirement (the own funds that act as a cushion). These are three decisions of different kinds, and we will see that the same model cannot always serve all three.
3. **Validate.** Check that the number **holds up**: on out-of-time data, by comparison with what actually happens (backtesting), through deliberate shocks (stress tests), through an independent look (model validation). And, because of regulation, validation is not optional.

The volume is organized around this loop. Chapter 1 (credit) and chapter 2 (non-life insurance) show how to **measure** and **price**; chapter 3 shows how to **measure** a tail and **put it under stress**; chapter 4 explains the **regulatory framework** that governs the three steps; chapters 5 to 7 extend the work to life insurance, reinsurance and asset-liability management.

## What makes the discipline different

The methods are the ones you know. Yet four features make risk modeling a trade of its own.

### Rare events and heavy tails

Defaults, large claims and crashes are **rare**, and they are the ones that count. A model that is excellent on the great mass of cases can be poor where mistakes are expensive. Average accuracy is no longer enough: a model that announces "no default" is wrong for 6% of the loans in our data, and yet it is 94% accurate. Heavy-tailed distributions (Pareto, lognormal, extreme value distributions) often replace the normal distribution, and the extreme quantiles (the worst one-thousandth) have to be read from data that contain almost no such cases.

### Results that arrive late

A loan granted today reveals its default in one year, sometimes three; a liability claim that occurred this year may be settled in twelve years; a life insurance contract takes decades to run its course. There is no "test set" that we can consult right away. So we work with incomplete claims **triangles**, defaults observed over a fixed window, mortality projections. Reality answers late, and we have to decide before it does.

### Numbers that commit us, and that are regulated

A premium is a contract; a reserve appears in the accounts; a capital requirement is imposed by the regulator. A wrong number therefore has immediate consequences (a badly set price attracts the bad risks and drives away the good ones), and the regulatory framework imposes methods, documentation and validation. A model is not only an analysis tool: it is an **audited** object.

### Model risk

Every model is a simplification, and what it simplifies away may be exactly what matters. **Model risk** is the possible loss due to a model that is wrong, badly used or badly understood. It takes many forms, which this volume illustrates: a correlation that was ignored (the experiment above), an assumption of the triangle method that no longer holds when inflation changes, a default model that is excellent in calm times and mediocre in a crisis, a tail estimated on too few points.

> ⚠️ **A model that is well calibrated on average can be wrong where it matters.** The mean predicted probability of default can be right (6% predicted for 6% observed) while the model is off by a factor of two for the worst borrowers, or while its tail systematically underestimates crisis years. The volume therefore insists on checks **by bands**, **out of time** and **in the tails**.

This book has one happy peculiarity: since our data are **simulated**, we know the truth (the true probability of default, the true future amount of the claims, the true mortality). We can therefore do what is impossible in real life: **compare each estimate with the programmed truth**. It is a luxury of teaching: in practice, we will never know for certain whether a reserve was right, only whether it turned out to be sufficient.

## What the earlier volumes give you

This volume assumes that you have the following tools; we point to them rather than building them again.

| What you need in this volume | Where to find it |
|---|---|
| Probability, expected value, variance, common distributions, law of large numbers | Volume I, sections 2.2 to 2.4 |
| Estimation, confidence intervals, tests | Volume I, sections 3.2 to 3.5 |
| Logistic regression (the heart of scoring) | Volume II, section 2.2 |
| Poisson and Gamma regressions (frequency, severity) | Volume II, section 2.3 |
| Deviance, goodness of fit, excess zeros, Tweedie distribution | Volume II, sections 2.4 and 2.6 |
| Time series, GARCH | Volume II, chapter 4, section 4.4 |
| Survival, censoring | Volume II, chapter 5 |
| Monte Carlo methods, extreme value theory, copulas | Volume II, sections 6.2, 6.5 and 6.6 |
| Validation, data leakage, baselines | Volume III, sections 1.1 to 1.4 |
| Classification metrics, calibration, interpretability | Volume III, sections 5.1 to 5.3 |
| Monitoring a model in service, drift, population stability index (PSI) | Volume IV, chapter 4 (4.3 and 4.7) |

## Six ideas that come back throughout the volume

> 💡 **The six ideas.**
> 1. **A risk is measured in three steps**: a frequency or a probability, a severity, a dependence. Forgetting the dependence means underestimating the tail.
> 2. **The average is charged for, the tail is covered by capital.** Expected loss and unexpected loss are two quantities, with two tools.
> 3. **A risk figure is a convention.** A one-day 99% VaR, a one-year capital requirement, a "best estimate" reserve: each number can be read only together with its assumptions.
> 4. **Reality answers late**: we validate out of time, we compare with what actually happened, we plan the backtest.
> 5. **Price, reserve and capital are three decisions**: three possible models, three horizons, three levels of precision required.
> 6. **The model itself is a risk.** We document its assumptions, we test it in the tails, we have someone else review it.

## How to work with this volume

### A book, and its workbook

Like the earlier ones, this volume is published as **two books**. The **book** you are reading explains: intuitions, examples worked by hand, proofs, pitfalls. It contains neither exercises nor solutions. The **Exercises and Applications Workbook** contains the guided applications, the solved exercises, the **volume project** (building a pricing model, with validation and regulatory notes) and the self-assessment. A line like this one closes each section:

> 📒 **Practice.** Workbook, chapter 1: application 1.1, exercises 1.1 to 1.4.

### The rhythm of a section

Each section follows the same rhythm: an **intuition**, a small example **worked by hand**, the **formal version** (with the proof when it sheds light), the **application** to the volume's data, the **pitfalls** and a **Key takeaways** callout. The chapters marked ➕ are **optional**: the rest of the volume does not depend on them.

### The code in this book

The book shows **very little code**: only to get a result with a library, or when the code is the subject. The formulas, the algorithms and the numerical checks behind the text are run **behind the scenes**: every number quoted was produced by a program. The workbook, on the other hand, contains the code in small steps.

### Simulated data, with the programmed truth

Almost all the data are **simulated** (script `build/risk_data5.py`, fixed seeds), from a mechanism that we know. At the end of a study, we **reveal the programmed truth** and compare it with what the estimation found. This does not replace real data: simulated data are **cleaner** than real ones (few hidden dependencies, no unplanned change of regime, no typing errors); the conclusions about method carry over, the numerical conclusions do not. Only one dataset is **real**: `credit_default.csv` (missed payments on credit cards, UCI source, CC0 license), used in the "detours through real data".

### Dated regulatory texts, and no advice

Chapter 4 presents regulatory frameworks (Basel, Solvency, IFRS 9 and 17, principles of Takaful). The **mechanisms** (the logic of the formulas, the aggregation of risks, the three pillars) are stable; the **parameters** (thresholds, coefficients, timetables) change. This book describes the state of the texts **as it was known at the time of writing (2026)**: every numerical parameter is given as an **illustrative example** and must be checked against the texts in force in your jurisdiction. **Nothing in this volume is legal, accounting, actuarial or financial advice.** The texts of one country are never presented as universal, and no national authority is named: the examples speak of "the supervisor" or "the central bank".

### What could not be checked

All the code in this volume runs (on an ordinary computer, with no graphics card and no network). Two limits are worth knowing. First, no human reviewer has read this volume from end to end: every number in the text has been compared with the output of the programs, but some clumsy wording probably remains. Second, the specialized libraries of actuarial science and finance (reserving, portfolio optimization, scoring libraries) **are not used**: we write the methods by hand, because that is the best way to understand them; in practice, you will often use specialized tools, once you have understood what they compute.


# The volume's map, data, and environment

This section opens the volume with three things: the **map of the chapters**, the **catalog of the datasets** (with, for each one, what it contains and what was "programmed" into it), and the **environment** you need to redo all the calculations.

## The map of the volume

The chapters follow the loop of the introduction: **measure**, **decide**, **validate**. The chapters marked ➕ are optional: the rest of the volume does not depend on them, and each chapter can be read on its own once you have read the introduction.

| Chapter | Question asked | Contents |
|---|---|---|
| **1. Credit risk and scoring** | Which borrower may default, and how much will the bank lose? | scorecard, default models, performance measures (Gini, KS, ROC); ➕ WOE and IV, PD-LGD-EAD and expected losses (IFRS 9), transition matrices |
| **2. Actuarial modeling** | What premium should we ask for, and how much should we set aside for future claims? | frequency and severity, pricing, reserving; ➕ pricing GLMs and credibility, *chain ladder*, Mack and bootstrap, health insurance |
| **3. Risk measures and stress tests** | What can we lose in the worst one-thousandth of cases? And what if the crisis is harsher than expected? | VaR and expected shortfall, stress tests; ➕ operational, market and liquidity risks, backtesting and validation |
| **4. Regulatory frameworks** | What capital is required, and under which rules? | Basel, Solvency, principles of Takaful; ➕ IFRS 17, Takaful and Islamic finance, anti-money laundering and fraud |
| **➕ 5. Life insurance** | What is a promise that lasts forty years worth? | life tables, the actuarial mathematics of life insurance, the Lee–Carter model |
| **➕ 6. Reinsurance** | How much of the risk should we cede, and at what price? | forms of reinsurance, pricing a treaty, choosing a cover |
| **➕ 7. Asset-liability management and portfolios** | How do we match what we own to what we owe? | asset-liability management, portfolio theory, from the efficient frontier to asset-liability management |
| **Volume project (workbook)** | A tariff we can defend, from start to finish | a pricing model with out-of-time validation and regulatory notes |

## The volume's datasets

Everything is **simulated** with fixed seeds (script `build/risk_data5.py`), except for one **real** dataset. Each simulated dataset follows a mechanism that the script documents at the top of the file: this is the **programmed truth**. We will reveal it at the end of the studies where it is instructive, and the workbook lets you recover it.

Let us load all the files and look at their shape and their missing values.

```text
credit_default             30000 rows  24 columns      0 missing
consumer_loans             40000 rows  12 columns   4787 missing
recoveries                  6000 rows   7 columns      0 missing
revolving_defaults          8000 rows   5 columns      0 missing
ifrs9_portfolio            20000 rows   9 columns      0 missing
ratings_panel              39102 rows   4 columns      0 missing
macro_default_rates           80 rows   7 columns      0 missing
auto_policies             100000 rows  12 columns      0 missing
auto_claims                 5722 rows   5 columns      0 missing
triangle_liability            55 rows   5 columns      0 missing
triangle_property             45 rows   5 columns      0 missing
triangle_shock                55 rows   5 columns      0 missing
health_members             39112 rows  15 columns      0 missing
large_claims                2898 rows   2 columns      0 missing
annual_cat                    40 rows   2 columns      0 missing
market_returns              4000 rows   6 columns      0 missing
yield_curve                  120 rows  10 columns      0 missing
operational_losses          1802 rows   6 columns      0 missing
population_mortality        8000 rows   5 columns      0 missing
life_portfolio             20000 rows   8 columns      0 missing
aml_transactions          110223 rows   8 columns      0 missing
aml_accounts                3000 rows   4 columns      0 missing
takaful_funds                 45 rows   7 columns      0 missing
```

The only missing values are those of `consumer_loans`: they are **intentional**, and we come back to them below. Here now is the catalog, with the chapters that use each dataset.

| Dataset | Contents | Type | Chapters |
|----------------------------------|------------------------------------------|----------------|----------------|
| `credit_default.csv` | 30,000 credit card customers, default the following month | **real** (UCI, CC0) | 1 |
| `consumer_loans.csv` | 40,000 loans at origination, 12-month default | simulated | 1, 4, project (variant) |
| `recoveries.csv`, `revolving_defaults.csv` | realized losses after default; revolving credit in default | simulated | 1 |
| `ifrs9_portfolio.csv` | 20,000 outstanding loans, with days past due and probabilities of default | simulated | 1 |
| `ratings_panel.csv` | 5,000 borrowers rated over ten years | simulated | 1 |
| `macro_default_rates.csv` | 80 quarters of economic conditions and default rates | simulated | 1, 3, 4 |
| `auto_policies.csv`, `auto_claims.csv` | 100,000 policy-years of car insurance; their claims | simulated | 2, project |
| `triangle_*.csv` and `triangle_*_truth.csv` | three payment triangles; the actual future payments | simulated | 2 |
| `health_members.csv` | members of a supplementary health plan, three years | simulated | 2 |
| `large_claims.csv`, `annual_cat.csv` | large fire claims; annual catastrophe losses | simulated | 6 |
| `market_returns.csv`, `market_truth.csv` | daily returns of five assets; true regime | simulated | 3, 7 |
| `yield_curve.csv` | yield curve, month by month | simulated | 3, 7 |
| `operational_losses.csv` | operational risk events | simulated | 3 |
| `population_mortality.csv` (+ truth), `life_portfolio.csv` | deaths and exposures by age; life insurance contracts | simulated | 5, 7 |
| `aml_transactions.csv`, `aml_accounts.csv`, `aml_truth.csv` | bank transactions and labels of the suspicious accounts | simulated | 4 |
| `takaful_funds.csv` | three Takaful funds over fifteen years | simulated | 4 |

### Consumer credit

The main dataset of chapter 1 is `consumer_loans.csv`, a portfolio of consumer loans observed **at origination**, with the target `default_12m`: 1 if the borrower defaults within twelve months.

| Column | Meaning |
|---|---|
| `age`, `annual_income`, `job_tenure` | characteristics of the borrower (job tenure in years) |
| `housing` | `lease`, `own`, `free` (renting, owner, living rent-free) |
| `purpose` | `auto`, `renovation`, `personal` |
| `amount`, `term_months` | characteristics of the loan (in \$, in months) |
| `debt_ratio` | monthly payments divided by monthly income, after the new loan |
| `incidents_12m`, `relationship_years` | recent payment incidents; length of the relationship with the bank |
| `default_12m` | **target**: default within twelve months |


The default rate is **6.0%** (2,387 defaults out of 40,000 loans): a rare event, as it should be. Two columns have missing values, **on purpose**: 5.0% of the incomes and 6.9% of the job tenures. But these gaps are not random: job tenure is missing for 14.0% of the borrowers who default, against 6.5% of the others, just as in a real application, where what people cannot say about themselves is often significant. A model that ignores this fact loses information (section 1.1). Default is also closely tied to payment history: it goes from 4.4% for borrowers with no incident to 37.1% for those with three or more, and it is 4.4% among owners, against 6.6% among renters and 7.5% among those living rent-free. Finally, the default mechanism contains **nonlinear effects** (a U-shaped effect of age, a "kink" in the debt ratio) that a binned scorecard will recover better than a linear logistic regression: this is the subject of sections 1.1 and 1.4.

The **real** dataset is `credit_default.csv`: 30,000 credit card customers of a bank, observed in 2005, with their default on the following month's payment (22.1%). It comes from the UCI repository under the CC0 license, and was put together by Yeh and Lien (2009). We use it for the "detours through real data": it is trickier than our simulated datasets (hidden dependencies, related variables), and that is what makes it instructive.

### Losses given default, exposures, provisions

Five datasets complete the credit part for chapter 1 (➕ sections 1.5 and 1.6):

| Dataset | Main columns |
|---|---|
| `recoveries.csv` (6,000 defaulted loans) | `security` (`none`, `personal_guarantee`, `pledge`), `purpose`, `ead`, `recovery_months`, **`realized_lgd`** (share of the exposure lost for good, from 0 to 1) |
| `revolving_defaults.csv` (8,000 defaulted revolving credit lines) | `limit`, `drawn_12m_before` (the part used one year earlier), `ead` (the exposure at the time of default), `observed_ccf` (the share of the unused part that was drawn in the end) |
| `ifrs9_portfolio.csv` (20,000 outstanding loans) | `ead`, `origination_pd`, `current_pd`, `days_past_due`, `residual_maturity`, `estimated_lgd`, `effective_rate`, `restructured` |
| `ratings_panel.csv` (5,000 borrowers, ten years) | `year` (0 to 9), `start_rating` (from 1, the best, to 7), `end_rating` (from 1 to 7, **8 = default**, 0 = left the portfolio) |
| `macro_default_rates.csv` (80 quarters) | `gdp_growth`, `unemployment`, `housing_change`, `default_rate` |


Realized losses after default have a characteristic look: the **mean LGD is 45.9%**, but 12% of the defaults end with a **zero** loss (everything is recovered), and the security matters enormously (a mean loss of 61% with no security, 27% with a personal guarantee, 37% with a pledge). For revolving credit, the mean **CCF** is 40.2%: on average, a borrower who defaults had drawn 40% of what was still available to them before the break. The portfolio `ifrs9_portfolio.csv` totals \$302.4M of outstanding loans; 5.9% of the loans are at least 30 days past due and 2.4% at least 90 days; computing the "stages" of the standard is up to you (section 1.5). The ratings panel has 39,102 yearly observations of 5,000 borrowers, with 767 defaults and 1,537 exits from the portfolio (withdrawals, which must not be confused with defaults, section 1.6). The quarterly default rates go from 1.0% to 12.8%, with a peak in quarter 52: a programmed **recession** that chapter 3 will use for the stress tests.

### Car insurance, triangles, health

Chapter 2 rests on the mutual insurer's car insurance.

| Column of `auto_policies.csv` | Meaning |
|---|---|
| `year` | insurance year (2022, 2023 or 2024); one row = one contract over one year |
| `exposure` | fraction of the year during which the contract was in force (from 0.05 to 1) |
| `driver_age`, `license_years`, `vehicle_age`, `power` | characteristics of the driver and the vehicle |
| `zone` | `Zone A` to `Zone F` (fictional rating zones) |
| `bonus_malus`, `use`, `fuel` | bonus-malus coefficient (50 to 150), use, type of engine |
| `n_claims` | **frequency target**: number of claims reported during the exposure |

`auto_claims.csv` gives the detail of each claim: `policy_id`, `year`, `type` (`property` or `bodily`) and `amount` (in \$). The **triangles** (`triangle_liability.csv`, `triangle_property.csv`, `triangle_shock.csv`) give, for ten accident years (2015 to 2024) and for each settlement **delay**, the incremental payment, the cumulative payment, and the earned premium of the year; the `*_truth.csv` files contain the **full** square, that is, also the payments that had not been made yet at the end of 2024, which lets us judge a reserve **in hindsight**. Finally, `health_members.csv` follows the members of a supplementary health plan (`age`, `sex`, `level` of cover, `chronic` for a chronic condition, `exposure`, the costs by item and `total_cost`).


The car insurance portfolio has 100,000 policy-years (86,602 vehicle-years of exposure) and **5,722 claims**, an annual frequency of 6.6%. Most are property damage (5,146, with a mean cost of \$2,638); 576 are bodily injury, with a mean cost of \$53,099 and a maximum of more than \$2.4M: **a small number of claims carries most of the cost**, hence the value of a heavy-tailed distribution (section 2.1). The triangles show how much the lines of business differ: at the end of 2024, **\$242.1M** is still to be paid on the liability line (long tail, thirteen delays) against **\$32.3M** on property (short tail, six delays), for payments already made of the same order (about \$424M and \$410M). In the third triangle (`shock`), an inflation shock hit the 2022 diagonal: the amount actually left to pay (\$243.5M) is of the same order, but the chain ladder method will get it wrong (section 2.5).

### Markets, the economy and operational losses

For the risk measures (chapter 3), `market_returns.csv` gives the daily returns of five assets (`equities_A`, `equities_B`, `bonds`, `real_estate`, `commodities`) over 4,000 business days starting on January 4, 2010. The generator programmed **regimes** into it (calm, stress); `market_truth.csv` gives the true regime of each day. `yield_curve.csv` gives, month by month (120 months), the rates for nine maturities from 3 months to 30 years. `operational_losses.csv` lists ten years of operational risk events (`category`, `business_line`, `gross_loss`, `recovery`, `net_loss`).


The returns carry the classic defects of markets: volatility that clusters, heavy tails, correlations that rise in a crisis. Stress days make up 7% of the sample, and the worst day reaches −10.9% for the second equity index and −13.9% for commodities. The ten-year rate of the curve goes from 2.3% in the first month to 2.7% in month 60, rises to 4.35% in month 90 (the programmed rate-hike cycle), then comes back to 2.5%. The operational losses comprise 1,802 events, from 2015 to 2024, for \$25.7M in total: the mean net loss is \$14,238, but the maximum is close to \$1.8M, which is typical of a heavy-tailed distribution.

### Life insurance, reinsurance, anti-money laundering, Takaful

The following chapters use more specialized datasets:

| Dataset | Contents and main columns |
|---|---|
| `population_mortality.csv` | for each `year` (1980 to 2019), `age` (0 to 99) and `sex`: `exposure` (person-years) and `deaths` |
| `mortality_truth.csv`, `mortality_true_kt.csv` | the true parameters of the Lee–Carter model that produced the deaths |
| `life_portfolio.csv` | `sex`, `issue_age`, `issue_year`, `contract` (`term_10`, `term_20`, `whole_life`), `sum_insured`, `exposure_2015_2019`, `deaths` |
| `large_claims.csv`, `annual_cat.csv` | large fire claims (`accident_year`, `amount`); annual loss from catastrophes (`year`, `cat_loss`, often zero) |
| `aml_transactions.csv` | bank transactions: `date`, `account_id`, `direction`, `type` (`transfer`, `cash`, `card`), `amount`, `counterparty`, `counterparty_country` |
| `aml_accounts.csv`, `aml_truth.csv` | account profiles; **truth label**: the suspicious scheme that was planted (or `none`) |
| `takaful_funds.csv` | for three funds (`family`, `auto`, `health`) and fifteen years: `contributions`, `claims`, `management_fees`, `investment_return`, `opening_reserve` |


The life insurance portfolio has 20,000 contracts for 84,909 years of exposure and 832 deaths; the population mortality covers more than 6.5 million deaths. There are 2,898 large fire claims over fifteen years, the largest above \$4.3M; among the 40 catastrophe years, 17 had an event (the maximum reaches \$35.6M). As for anti-money laundering, 57 accounts out of 3,000 (1.9%) carry a planted suspicious scheme (structuring, transit, circular transfers, flows to high-risk countries), drowned in 110,223 transactions, along with legitimate businesses that deposit a lot of cash and will be difficult **false positives**.

> 📦 **Regenerating the data.** The files are versioned with the volume, but the command `python build/risk_data5.py` regenerates them identically (about ten seconds). The docstring of this script contains the whole programmed truth; `risk_data5.true_matrix()` gives the rating transition matrix that produced `ratings_panel.csv`.

## The working environment

This volume uses only tools you have already met (Python and its scientific stack, statsmodels for the GLMs, `arch` for the GARCH models), with no pretrained model and no external service. The versions are **pinned** (file `requirements.txt`): the numerical stack must stay the same as in the earlier volumes, otherwise some results may change in the last decimal.

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt           # pinned versions (pandas 3.0.6, numpy 2.5.3, scikit-learn 1.9.1, statsmodels 0.15...)
python build/risk_data5.py                # regenerates the simulated datasets; credit_default.csv (real, UCI CC0) is supplied
```

```text
Python        : 3.13.3
numpy         : 2.5.3
pandas        : 3.0.6
scipy         : 1.18.1
scikit-learn  : 1.9.1
statsmodels   : 0.15.0
arch          : 8.0.0
lifelines     : 0.30.3
lightgbm      : 4.7.0
xgboost       : 3.4.1
shap          : 0.52.0
matplotlib    : 3.11.2
pyarrow       : 25.0.1
```

| Library | What it does | Chapters |
|---|---|---|
| `numpy`, `pandas`, `scipy` | computation, tables, probability distributions, optimization | all |
| `statsmodels` | logistic regressions, GLMs (Poisson, negative binomial, Gamma, Tweedie) | 1, 2, 3, project |
| `scikit-learn`, `lightgbm` | machine learning models | 1, 2, 4, 7, project |
| `arch` | GARCH models for returns | 3 |
| `matplotlib` | figures | all |
| `lifelines`, `xgboost`, `shap` | installed with the stack shared with the earlier volumes | not used here |

> ⚠️ **What is not installed, and what we write by hand.** There are specialized libraries for building scorecards, reserving with triangles, optimizing portfolios or doing actuarial calculations. They are **not** used here: the main methods (binning, chain ladder, efficient frontier, actuarial values) are written in a few lines of NumPy, because that is the best way to know what the tool computes, assumptions included. No tool is presented as "the standard".

## Conventions of the volume

- **Out-of-time validation.** When the data are dated, we **train on the past and validate on the period that follows**: for example, 2022 and 2023 to learn, 2024 to judge. A random split mixes the future with the past and gives results that are too optimistic; reality never hands us the future to train on (Volume III, section 1.1).
- **Same names everywhere.** The default target is called `default_12m`; the sets are the "training set", the "validation set" and the "test set"; the "baseline" is the simple model to beat.
- **Currency and units.** Amounts are in \$, durations in months or in years (stated for each column), rates are fractions (0.02 for 2%) in the tables and percentages in the text.
- **Anonymity.** The bank and the mutual insurer have no name; the zones are "Zone A... Zone F", the countries "Country P1... Country P12". No national authority is mentioned: we speak of "the supervisor" or "the central bank". **International** texts are named.
- **Fixed seeds.** Each simulation sets its seed: `np.random.default_rng(seed)`. No result in the book depends on the computing time.
- **A programmed truth to compare with.** When a study ends with a comparison with the truth, that is a peculiarity of simulated data, and we point it out each time; in practice, all we have is reality as it unfolds, and too late.
