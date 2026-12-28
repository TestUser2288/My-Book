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


---

# Chapter 1: Credit Risk and Scoring

> "To lend is to bet on a person's future with someone else's money. The score is the way we write down that bet."

The previous volumes taught you how to **build and validate** predictive models. This volume puts them to work in a particular trade: **measuring risks that are paid for in dollars**, by a bank that lends and by a mutual insurer that insures. The first of these risks is the oldest and the best formalized: the risk that a borrower **does not repay**. This is **credit risk**.

Every day, a lender decides on hundreds or thousands of applications: accept or decline, at what rate, with what limit. It cannot examine them one by one; it needs a **rule** that turns the information in an application into a number, the **score**, and a rule that turns that number into a decision. This rule must be **effective** (it separates good payers from bad ones), **stable** (it does not collapse when the customers change), **explainable** (we can tell a customer why they were declined, and the regulator why the model is sound) and **calibrated** (when it announces 3% defaults, about 3% of the loans default). The first three sections of the chapter follow this thread: we **build a scorecard** (1.1), we **compare it with more flexible models** (1.2), then we **measure what it is worth** with the indicators of the trade (1.3): the Gini, the KS and the ROC curve. Three optional sections extend the work toward what accounting and regulation require: **WOE and IV** to bin features properly (1.4), the **expected credit losses** of the IFRS 9 standard with their three components PD, LGD and EAD (1.5), and the **migration matrices** of ratings (1.6).

> 🧭 **What this chapter assumes.** Logistic regression (Volume II, section 2.2), validation and metrics (Volume III, chapters 1 and 5, in particular 5.1 and 5.2 for the AUC and calibration) and the notion of drift (Volume IV, section 4.7). We recall the essentials when they are needed.

## The path of this chapter

| Section | Question | Central idea |
|---|---|---|
| 1.1 | How is a scorecard built? | Frame, bin, estimate on the WOEs, convert into points |
| 1.2 | Is a scorecard as good as a more flexible model? | On these data, almost: the shape of the effects matters more than the algorithm |
| 1.3 | How do we measure a score? | Gini, KS, calibration, stability, uncertainty |
| ➕ 1.4 | How do we bin features without going wrong? | WOE, IV, monotonic merging, pitfalls |
| ➕ 1.5 | How much will the portfolio lose? | PD × LGD × EAD, IFRS 9 stages, scenarios |
| ➕ 1.6 | How do ratings evolve? | Transition matrices, the cycle, PD over several years |

## The data of this chapter

> 📦 **Simulated data.** All the files in this chapter are **simulated** (fixed seeds, generator `build/risk_data5.py`), except for a detour through a **real** dataset in section 1.3 (credit card customers, UCI source, CC0 license, Yeh and Lien, 2009). The bank is fictional. Because the data are simulated, we know the **programmed truth** and reveal it when it sheds light on a study: in real life, nobody gives it to you.

- `consumer_loans.csv`: **40,000 consumer loans**, described **at origination**, with the outcome observed twelve months later (`default_12m`, about 6%).
- `recoveries.csv`: 6,000 loans **in default**, with the loss actually suffered (section 1.5).
- `revolving_defaults.csv`: 8,000 revolving credit lines in default (section 1.5).
- `ifrs9_portfolio.csv`: 20,000 outstanding loans, with their probability of default at origination and today (section 1.5).
- `macro_default_rates.csv`: 80 quarters of economic conditions and portfolio default rates (sections 1.3 and 1.5).
- `ratings_panel.csv`: 5,000 borrowers rated every year for ten years (section 1.6).


Here is what an application looks like: ten pieces of information known **at the time of the application**, and the outcome.

```python
print(tr.drop(columns="loan_id").head(3).T.to_string())
```
<!--output-->
```text
                         37690       20231    31011
age                         30          21       66
annual_income          15010.0     25950.0  41940.0
job_tenure                 7.8         0.8      8.4
housing                   free       lease     free
purpose             renovation  renovation     auto
amount                 18900.0      4000.0   6000.0
term_months                 36          60       60
debt_ratio               0.519        0.06    0.331
incidents_12m                0           0        0
relationship_years        12.7         7.1      4.4
default_12m                  0           0        0
```

The features are those of a consumer loan application: age, annual income, job tenure, housing, purpose of the loan, amount and term, the **debt ratio** (monthly debt payments, including the new installment, divided by income), the number of payment incidents in the last twelve months, and the length of the relationship with the bank. Two features have **missing values**: income (5%) and job tenure (7%). We will see that the second is missing **more often among risky borrowers**: a missing value is not neutral.

The data are split **once and for all** into a **development** sample (70%, 28,000 loans) and a **test** sample (30%, 12,000 loans), both with the same proportion of defaults. We do not touch the test sample during construction (bins, coefficients); it is then used to measure candidates **fixed in advance**, with no tuning done while looking at it.


> 📒 **Practice.** Workbook, chapter 1: all the applications start from these files; begin with application 1.1.


## 1.1 Building a scorecard

This section walks through the making of a **scorecard**, in the order a credit analyst follows: frame the problem, cut each feature into bins, estimate the weights, then translate the result into points that can be read and audited. It is a very old craft of applied statistics, and it has left a solid practice: a scorecard is **simple to explain**, **easy to check** and **hard to derail**.

### 1.1.1 A score, a decision

A **score** is a number attached to an application, built so that the order of the numbers reproduces the order of the risks. By convention in this chapter, **a high score signals a safe application**. The score decides nothing by itself; it feeds three decisions:

- **accept or decline**: we set a **cutoff** below which the application is declined or sent to a human for review;
- **set the price and the limit**: a riskier borrower pays a higher rate or receives a smaller amount, because the bank must cover its expected losses (section 1.5);
- **monitor the portfolio**: grouped into risk classes (a **master scale**), the scores give **probabilities of default** by class, which accounting and regulation reuse (chapter 4).

The vocabulary is that of the trade: a customer who defaults within the observation period is a **bad**, the others are **goods**. The **odds** of a group are the ratio of goods to bads; odds of 50 to 1 correspond to 2% of bads. A score is really **odds written in points**, and this is what makes a scorecard readable: we come back to it in 1.1.5.

> 💡 **Why a scorecard rather than a more powerful model?** Because the gain in accuracy from a flexible algorithm is often small compared with the cost of its opacity: we must be able to justify a refusal to a customer, show the supervisor that the model makes sense, and monitor it with proven tools. Section 1.2 measures this gain **on our data** instead of assuming it.

### 1.1.2 Framing the problem

Before the first regression, four framing decisions determine what the score *means*.

**The population.** We model **the people the decision applies to**: here, individuals applying for a consumer loan. We exclude whatever calls for a different treatment (business loans, proven fraud, very different products). Mixing populations that do not obey the same laws is the leading cause of disappointing scores.

**The definition of default.** It is a **convention** and must be written down in black and white: for example, *a payment 90 days or more past due on a material amount*, or an event showing that the customer will probably not pay (restructuring, insolvency proceedings). The choice affects everything: a 30-day threshold produces many more "bads" (and more noise), a 180-day threshold produces fewer of them, and later. Here, `default_12m` equals 1 if the loan defaulted within the twelve months following its origination.

**The two windows.** The score must predict the future from what we **know on the application date**. So we distinguish the **observation window** (the past, where the explanatory features come from) and the **performance window** (the future, where we look at whether default occurs):


![The two windows of a credit score: we describe the customer with what we know on the application date, and we measure default afterwards.](figures/ch01-windows.png)

The consequence is a golden rule against **data leakage** (Volume III, section 1.1): a feature computed *after* the application date, even slightly after, has no right to enter the score. In our data, `incidents_12m` counts the incidents of the twelve months **before** the application; the number of late payments on the loan itself would be an obvious leak.

⚠️ **The maturity pitfall.** A loan granted six months ago has not yet had twelve months in which to default: its "non-default" is a **truncated** observation. In a real database, we keep only loans whose performance window is complete, or we apply a correction. Our data already stop at twelve months for everyone.

**The samples.** We split into development, validation (tuning) and test. When applications are **dated**, we also validate **out of time**: development on older originations, test on the most recent ones, because the goal is to predict the future, not applications mixed in with those of the past. Our file has no dates: so we used a stratified random split, and section 1.3 shows in another way what the passing of time does to a score (the economic cycle).

### 1.1.3 Cutting into bins

A scorecard **does not use raw age**: it groups ages into **bins**. *Binning* is there for four reasons.

1. **Effects are rarely linear.** Risk does not rise steadily with age: it is high among the very young, low in midlife, a little higher among the oldest. Bins let each age group have its own level of risk, without imposing a shape.
2. **Extreme values lose their power to do harm.** An income of 4 million dollars simply falls into the last bin.
3. **Missing values have a place.** We put them in a separate bin, with its own risk (as we will see), instead of imputing them arbitrarily.
4. **The result can be read.** "Between 25 and 30 years old: 52 points" can be discussed with a customer and checked by an auditor.

Let us look at the observed default rate, age bin by age bin, on the development sample:

```python
t_age = T.woe_table(tr["age"], tr["default_12m"], "age")
print(t_age[["count", "bads", "default_rate", "woe"]].round(3).to_string())
```
<!--output-->
```text
          count  bads  default_rate    woe
bin                                       
1: <25     2121   299         0.141 -0.950
2: 25-30   2127   149         0.070 -0.173
3: 30-40   7498   410         0.055  0.093
4: 40-55  12135   558         0.046  0.276
5: 55-65   3289   183         0.056  0.073
6: 65+      830    72         0.087 -0.408
```

The default rate goes from 14.1% among the under-25s to 4.6% between 40 and 55, then climbs back to 8.7% after 65: a **U-shaped curve**. The same is true, in a different way, of the debt ratio, whose risk stays modest up to 40% and then **takes off** (37% defaults beyond 70%):


![Observed default rate by bin (error bars: 95% interval): age draws a U, the debt ratio a kink.](figures/ch01-default-by-bin.png)

How do we choose the edges? There is no single recipe, but there are **rules of caution** that the trade has settled on:

- each bin must contain **enough people** (at least a few percent of the population) **and enough bads** (a few dozen at a minimum), otherwise its rate is only noise;
- two neighboring bins must have **clearly different** rates (otherwise we merge them);
- when economic sense demands it (more debt, more risk), the order of the bins must be **monotonic**; a U shape such as that of age is accepted when we can explain it;
- we look at the **confidence intervals** (the error bars of the figure) before believing in a difference;
- we keep the bins **readable**: round edges, a small number of bins (four to eight per feature).

The edges in this chapter were chosen by hand following these rules; section ➕ 1.4 shows how to look for them systematically.

### 1.1.4 Weight of evidence and the regression

Once the bins are drawn, we replace each bin with a number that sums up its risk: the **weight of evidence** (**WOE**). For a bin $j$,

$$\text{WOE}_j=\ln\frac{\text{share of the goods in bin } j}{\text{share of the bads in bin } j}=\ln\frac{G_j/G}{B_j/B},$$

where $G_j$ and $B_j$ are the numbers of goods and bads in the bin, and $G$ and $B$ those of the whole sample. A **positive** WOE signals a bin that is safer than average; a **negative** WOE, a riskier bin; zero, an average bin. Let us compute it by hand for the under-25s of our sample: 299 bads and 1,822 goods, while the sample has 1,671 bads and 26,329 goods in total.

$$\text{WOE}_{<25}=\ln\frac{1{,}822/26{,}329}{299/1{,}671}=\ln\frac{0.0692}{0.1789}=\ln 0.387\approx-0.95.$$

These young borrowers make up 7% of the goods but 18% of the bads. The WOE is also the **difference in log-odds** between the bin and the whole sample: $\text{WOE}_j=\ln(\text{odds}_j)-\ln(\text{overall odds})$, with $\text{odds}_j=G_j/B_j$. This is what makes it so convenient: it is expressed in **the same unit as logistic regression**, the logarithm of the odds.

The scorecard then comes from a **logistic regression on the WOEs**. We predict the event "good", and each feature $k$ enters through the WOE of the bin the application falls into:

$$\ln\frac{P(\text{good})}{P(\text{bad})}=\alpha+\sum_{k=1}^{p}\beta_k\,\text{WOE}_k(x).$$

> 📐 **Why coefficients close to 1?** If the $p$ features were **independent** conditionally on the good/bad outcome, Bayes' formula would give exactly
> $$\ln\frac{P(\text{good}\mid x)}{P(\text{bad}\mid x)}=\ln\frac{P(\text{good})}{P(\text{bad})}+\sum_k \text{WOE}_k(x):$$
> all the $\beta_k$ would equal 1 (this is **naive Bayes**). In practice, the features are correlated (income and the debt ratio share information), and the regression **corrects** this redundancy by lowering some coefficients. A **negative** coefficient would be a warning sign: it would point to a feature too correlated with another, or to badly built bins.

The following call does all of this: WOE tables, replacement of the features with their WOEs, logistic regression.

```python
from sklearn.linear_model import LogisticRegression
tables = T.woe_tables(tr)                      # one WOE table per feature (bins of T.EDGES)
W_tr = T.to_woe(tr, tables)                    # each feature replaced with the WOE of its bin
lr = LogisticRegression(max_iter=2000).fit(W_tr, 1 - y_tr)     # we predict "good"
print(pd.Series(lr.coef_[0], index=W_tr.columns).round(2).to_string())
```
<!--output-->
```text
age                   0.85
debt_ratio            0.72
job_tenure            0.80
annual_income         0.65
amount                0.25
term_months           0.35
incidents_12m         0.85
relationship_years    1.04
housing               1.01
purpose               0.98
```

The coefficients range from 0.25 for the amount to 1.04 for the length of the relationship: they are **all positive**, close to 1 for housing (1.01), purpose (0.98) and the length of the relationship, and lower for features that overlap (amount, term and income, which depend on one another).

### 1.1.5 From log-odds to points

The regression produces **log-odds** $\ln(\text{goods}/\text{bads})$ for each application. We still have to write them in **points**, so that a score of 600 means something. The convention of the trade fixes two numbers:

- a **base score** attached to **base odds** (for example 600 points for odds of 50 goods to 1 bad, that is, 2% defaults);
- the **PDO** (*points to double the odds*): the number of points to add to **double the odds** (for example 20 points).

The score is an affine function of the log-odds: $\text{Score}=\text{offset}+\text{factor}\times\ln(\text{odds})$. The two conditions give the two constants:

$$\text{factor}=\frac{\text{PDO}}{\ln 2}=\frac{20}{0.6931}\approx28.85,\qquad \text{offset}=600-28.85\times\ln 50\approx487.12.$$

Let us check by hand: odds of 50 give $487.12+28.85\times3.912=600$; odds of 100 give $487.12+28.85\times4.605=620$, that is, 20 more points: the odds have doubled, the score has gained one PDO.

Since the log-odds are a sum ($\alpha+\sum\beta_k\text{WOE}_k$), the score is a **sum of points by feature**. Spreading the intercept and the offset equally over the $p$ features, bin $j$ of feature $k$ receives

$$\text{points}_{jk}=\Bigl(\beta_k\,\text{WOE}_{jk}+\frac{\alpha}{p}\Bigr)\times\text{factor}+\frac{\text{offset}}{p}.$$

To get back to a probability, we invert: $\text{odds}=\exp\bigl((\text{Score}-\text{offset})/\text{factor}\bigr)$ and $\text{PD}=1/(1+\text{odds})$. A score of 580 corresponds to odds of $\exp(92.88/28.85)\approx25$, that is, a probability of default of $1/26\approx3.8\%$.


### 1.1.6 Reading the scorecard

The result is the **scorecard**: a table, bin by bin. Here are two of its features, with the observed default rate (for reference), the WOE and the points:

```python
card = G.points_table()
print(card[card.feature.isin(["age", "incidents_12m"])].drop(columns="feature").to_string(index=False))
```
<!--output-->
```text
     bin  count  default_rate    woe  points
  1: <25   2121        0.1410 -0.950    33.3
2: 25-30   2127        0.0701 -0.173    52.4
3: 30-40   7498        0.0547  0.093    58.9
4: 40-55  12135        0.0460  0.276    63.4
5: 55-65   3289        0.0556  0.073    58.4
  6: 65+    830        0.0867 -0.408    46.6
    1: 0  21066        0.0439  0.325    64.6
    2: 1   5964        0.0942 -0.494    44.5
   3: 2+    970        0.1907 -1.313    24.3
```

We can read at a glance what the scorecard thinks: the under-25s receive 33 points, against 63 for the 40–55 group. A gap of thirty points is one and a half PDOs, so odds **about 2.8 times** better ($2^{30/20}\approx2.8$). A single incident during the year costs 20 points compared with none; two incidents or more, 40 points. The full card has some fifty rows; the workbook (application 1.1) builds it in its entirety.

The **range** of a feature's points (highest minus lowest) measures its **influence** in the scorecard:

```text
feature
debt_ratio            55.7
incidents_12m         40.3
job_tenure            35.4
annual_income         30.4
age                   30.1
relationship_years    27.0
housing               16.5
purpose                8.0
term_months            6.6
amount                 6.2
```

The debt ratio dominates (a gap of 56 points), followed by incidents (40 points), job tenure (35), income (30) and age (30); amount, term and purpose carry little weight. Now here are **three applications from the test set**, one very safe, one median, one very risky: we simply add up the points of the bin each feature falls into.

```text
           feature           safe         median           risky
               age      30-40: 59      30-40: 59         <25: 33
        debt_ratio       <0.2: 66    0.3-0.4: 59     0.4-0.5: 51
        job_tenure        10+: 75        1-3: 46         3-6: 52
     annual_income     50000+: 73    missing: 54 40000-50000: 67
            amount 7000-12000: 57 7000-12000: 57 12000-20000: 55
       term_months      24-36: 59      24-36: 59       36-48: 57
     incidents_12m          0: 65          0: 65           1: 44
relationship_years       6-12: 66        3-6: 59         1-3: 53
           housing      lease: 53        own: 66       lease: 53
           purpose   personal: 52       auto: 59    personal: 52
    TOTAL (points)            625            583             519
```


The three scores are about 625, 583 and 519 points: the safe application collects favorable bins almost everywhere (a job tenure of ten years or more, an income above \$50,000, a debt ratio below 20%), while the risky one combines an age under 25, a payment incident and a debt ratio between 40 and 50%. Since the score is a scale of odds, the gap of 106 points between the first and the third represents $106/20=5.3$ PDOs, so odds **about 40 times** more favorable ($2^{5.3}\approx40$). The median application (583 points) corresponds to a probability of default of about 3.5%.

### 1.1.7 Declined applications: reject inference

Every scorecard is built on **accepted applications**, the ones whose outcome we know. Declined applications were never funded: we will never know whether they would have defaulted. Yet the score must apply to **all applicants**, including those the old policy would have declined. This is the problem of **reject inference**: a sample **selected** by the past policy gives a distorted picture of the population that applies.

Let us simulate it, since our data contain applications that would normally have been declined. Imagine an old policy that declines debt ratios above 50% and customers with more than one incident: it accepts about 88.5% of applicants. Let us build the scorecard on these accepted applicants only, then measure it on **all** the applicants of the test set:

```text
scorecard built on  AUC on all  mean announced PD  actual default
    all applicants      0.7712             0.0593          0.0597
     accepted only      0.7156             0.0439          0.0597
```


The scorecard built on the accepted applicants **announces 4.4% defaults** when the reality is 6.0%: it underestimates the risk of the full population by about a quarter, and its ranking power drops (an AUC of 0.716 against 0.771). The reason is visible in its bins: since almost no application with a high debt ratio was accepted, the bin from 50 to 60% contains only **20 loans**, no default, and receives a **positive** WOE (+0.66), as if these applications were safer than average. The model has seen nothing of what happens outside the acceptance zone: it **extrapolates** into the void.

What can we do? No method replaces an observation, but several are known:

- **Use external information**: the outcome of these applicants with *other* lenders, obtained from a credit bureau.
- **Parceling**: give the declined applicants a probability of default taken from the scorecard of the accepted ones, increased by a prudent factor, and add them to the sample with a weight; this assumes that declined applicants **resemble** accepted ones with a similar score, which is exactly the point in question.
- **Reweight** the accepted applicants so that they represent the full population, according to their probability of acceptance; this corrects little when some zones have **no** accepted applicant at all.
- **Deliberately accept** a small random sample of applications that would have been declined, at a controlled cost: this is the only route that supplies real data, and it has a real price for the bank and consequences for the customers concerned.

⚠️ **Honesty requires us to say it.** Reject inference reduces a bias by making assumptions that cannot be verified; it does not remove it. A scorecard built on accepted applicants must be **monitored** after it goes into production, when the acceptance policy changes, because that is when the population changes and the bias appears.

> ✅ **Key takeaways.**
> - A score is **odds written in points**: $\text{Score}=\text{offset}+\text{factor}\cdot\ln(\text{goods}/\text{bads})$, with factor = PDO/ln 2.
> - The framing (population, definition of default, observation and performance windows, split) decides what the score means; we avoid **data leakage** by keeping only what is known on the application date.
> - We **cut into bins** (enough people, enough bads, readable edges, a monotonic order when economic sense demands it), we replace each bin with its **WOE**, then we estimate a **logistic regression**; coefficients close to 1 correspond to the independent case (naive Bayes).
> - The scorecard is a **sum of points** by bin; the range of the points measures the influence of a feature.
> - Declined applicants are missing from the sample: a scorecard built on accepted ones underestimates the risk of the population that applies.

> 📒 **Practice.** Workbook, chapter 1: applications 1.1 and 1.2, exercises 1.1 to 1.3.


## 1.2 Default prediction models

The scorecard of section 1.1 is a **deliberately constrained** model: bins, additive effects, points. Today's data allow far more flexible models, such as gradient-boosted trees (Volume III, section 2.4). This section asks the question a risk committee always asks: **what do we gain by giving up the scorecard, and what do we lose?** We compare three candidates **fixed in advance** on the same test sample, we look at **why** one beats another with the help of the programmed truth, then we deal with two topics specific to credit: **calibration** and **reasons for refusal**.

### 1.2.1 Three candidates

- **"Raw" logistic regression**: the features are taken as they are (age, debt ratio… as numbers), with indicators for missing values and dummies for the categories. It is the first thing a statistician tries (Volume II, section 2.2).
- **The scorecard** of section 1.1: bins, WOE, regression, points.
- **A boosting model** (LightGBM): an ensemble of trees that learns the thresholds and the interactions by itself. We examine two versions of it, free and **monotonic** (we come back to this in 1.2.4).

All three are trained on the same 28,000 loans and measured on the same 12,000 test loans. No tuning was done while looking at the test set; the boosting parameters are those of a modest setting (300 small trees with eight leaves, a learning rate of 0.03, at least 200 loans per leaf), chosen to avoid overfitting, not to win a tenth of a point.


The constrained version of boosting requires that risk **can only increase** with the debt ratio and the number of incidents, and **only decrease** with income, job tenure and the length of the relationship, so that the shape of the model remains defensible before an auditor:

```python
constraints = {"debt_ratio": 1, "incidents_12m": 1, "annual_income": -1,
               "job_tenure": -1, "relationship_years": -1}       # +1: risk can only increase
mc = [constraints.get(c, 0) for c in Xb_tr.columns]
gbm = lgb.LGBMClassifier(n_estimators=300, learning_rate=0.03, num_leaves=8, min_child_samples=200, subsample=0.8,
                         subsample_freq=1, colsample_bytree=0.8, monotone_constraints=mc, random_state=0, verbose=-1)
gbm.fit(Xb_tr, y_tr)
```


### 1.2.2 The measured verdict

The measures are those of section 1.3 (AUC, Gini = 2·AUC − 1, KS); here, let us read them in broad strokes.

```text
                         AUC   Gini     KS
raw logistic           0.762  0.524  0.396
scorecard              0.771  0.542  0.406
free boosting          0.772  0.545  0.407
monotonic boosting     0.774  0.547  0.409
logistic, true shapes  0.777  0.555  0.420
AUC interval (resampling, 95%):
  raw logistic         [0.741, 0.779]
  scorecard            [0.751, 0.789]
  monotonic boosting   [0.753, 0.790]
AUC scorecard - AUC raw logistic: +0.0097  [+0.0009, +0.0182]
AUC scorecard - AUC monotonic boosting: -0.0022  [-0.0089, +0.0040]
```


The table tells a clear story:

- The **scorecard** (AUC 0.771) does **better than the raw logistic regression** (0.762). The gap is small (one point of AUC), but the interval of the **paired** difference (the same applications in both calculations, Volume III, section 1.4) is entirely positive: it is not due to the luck of the test sample.
- **Boosting** (0.774 for the monotonic version, 0.772 for the free one) **does no better than the scorecard**: the difference of 0.002 is within the noise (the paired interval contains zero). Imposing monotonicity costs nothing here; it even helps a tiny bit.
- The logistic regression given the **true shapes** (we are about to see which ones) reaches 0.777: this is the **attainable ceiling** with these features and this sample, the measure of what the best possible models are worth. The scorecard is 0.6 point away from it.

> 🧪 **A result that is not a slogan.** We often read that "tree models beat logistic regression". On this dataset, **that is not the case**: the features are few, the truth is a sum of effects (simple shapes with no interaction), and 28,000 rows do not leave enough to learn fine interactions. On other data (the real dataset of section 1.3, where the effect of payment status is highly nonlinear), boosting wins clearly. **The right approach is to measure**, not to assume.

### 1.2.3 Why the scorecard beats the raw logistic regression: the shapes

Why do the bins help? Because the truth is **not linear**. The data were simulated with a risk whose effect on the log-odds is:

- **U-shaped for age**: $0.0012\,(\text{age}-47)^2$ (multiplied by 1.3 like all the effects in the dataset), which gives a higher risk among the young than among the over-65s, and a minimum around age 47;
- **kinked for the debt ratio**: 1.5 per unit of debt ratio (that is, 0.015 per percentage point), then 3 more per unit **beyond 50%**.

A raw logistic regression cannot represent a U with **a single coefficient**: it fits the best straight line, which **decreases** slowly with age: it says that the oldest are the safest, when they are in fact riskier than the 40–55 group. The scorecard, which gives each bin its own level, follows the curve:


![Effect of age and of the debt ratio on the log-odds of default, centered on the population: the programmed truth (black), the scorecard that follows its shape (blue), the straight line of the raw logistic regression (dashed orange) that misses the U and the kink.](figures/ch01-shapes.png)

The orange line is the best linear approximation, and it is **wrong in the places that matter**: it underestimates the risk of the very young, the oldest and the heavily indebted, who are precisely the ones we want to spot. The scorecard follows the U of age and the kink of the debt ratio in steps. Boosting, for its part, discovers them on its own through the thresholds of its trees.

⚠️ **Do not remember "the scorecard beats logistic regression", but "shapes matter".** A logistic regression to which we add a quadratic term in age and a kink in the debt ratio (the "true shapes" row of the table) does at least as well as the scorecard, without bins. The advantage of the scorecard lies elsewhere: **it finds the shapes without our having to guess them**, handles missing values properly and stays readable.

### 1.2.4 Monotonic boosting

A free gradient-boosted tree model can produce **non-monotonic** effects where economics allows none: for example a risk that *falls* when the debt ratio goes from 55% to 60%, a mere accident of a sparse sample. For a credit model, this is a **governance** problem: we cannot explain it, and a customer could improve their score by making their application worse. Monotonicity constraints forbid every tree from reversing the direction of a feature: the score function is then **monotonic** in each constrained feature.

The code in 1.2.1 shows how it is done: a list of signs, one per column. Its cost in performance is zero here. In other situations, it can be a few thousandths of AUC; **that is the price of a defensible model**. To understand the contributions in a model of this type, the methods of Volume III (section 5.3, permutation importance, SHAP) apply without change; in credit, people often prefer **reasons for refusal** based on the scorecard (1.2.6) or on contributions by feature.

### 1.2.5 Calibrating: a probability is not a rank

A score that ranks well can announce wrong probabilities. Yet credit **uses the probabilities**: to set a price, to compute the expected loss, for regulatory capital. **Calibration** (Volume III, section 5.2) checks that a group of applications announced at 3% does produce about 3% defaults. Let us group the test applications into ten groups of equal size, by the probability the scorecard announces:

```text
          n  announced  observed
group                           
1      1200     0.0094    0.0108
2      1200     0.0151    0.0167
3      1201     0.0200    0.0216
4      1199     0.0253    0.0192
5      1200     0.0314    0.0242
6      1200     0.0395    0.0500
7      1200     0.0501    0.0500
8      1200     0.0670    0.0633
9      1200     0.0995    0.1117
10     1200     0.2356    0.2292
```


The scorecard is **well calibrated**: the mean announced probability (5.9%) is that of the observed default rate (6.0%) and, group by group, the gaps stay within two standard deviations (the tenth group announces 23.6% and observes 22.9%). This is no accident: a logistic regression **is calibrated on average by construction** on its development sample. This property is lost when the population changes (section 1.3); boosting, by contrast, is not calibrated by construction and often needs recalibration (logistic or isotonic regression on its output, Volume III, section 5.2).

### 1.2.6 Explaining a refusal: the reasons

In many jurisdictions, a declined customer is entitled to know **the main reasons** for the decision, and the lender must be able to produce them (we will come back to regulation in chapter 4; the exact right depends on the country and the period, to be checked). The scorecard answers this naturally: the **reasons for refusal** (*reason codes*) are the features on which the application **loses the most points** compared with the best possible case of each feature.

```python
def reasons(i, k=3):
    """The k features where application te.iloc[i] loses the most points, compared with the best bin of the feature."""
    loss = {}
    for v in T.FEATURES:
        rows_v = pts[pts.feature == v]
        b = T.assign_bins(te.iloc[[i]][v], v).iloc[0]
        loss[v] = rows_v.points.max() - float(rows_v[rows_v.bin == b].points.iloc[0])
    return pd.Series(loss).sort_values(ascending=False).head(k).round(1)

print(reasons(three["risky"]))
```
<!--output-->
```text
age                   30.1
relationship_years    23.4
job_tenure            22.8
dtype: float64
```


For this very risky application, the three reasons are age (30 points lost compared with the best age bin), the length of the relationship (23 points) and job tenure (23 points). Notice that **a reason is not advice**: a 24-year-old customer cannot "fix" their age. The rules of some countries in fact forbid using certain features (sex, for example) in the decision; age itself is sometimes restricted. The question of **which features we are allowed to use**, and of what to do with those that act as a proxy for forbidden ones, belongs to Volume III (section 5.4, fairness) and to the local legal framework.

### 1.2.7 Choosing

The risk committee does not choose on the AUC alone. Here are the criteria that count, in the order they come up in practice:

| Criterion | Scorecard | Monotonic boosting | Free boosting |
|---|---|---|---|
| Ranking power (measured here) | 0.771 | 0.774 | 0.772 |
| Explaining a refusal | direct (points) | through contributions | through contributions |
| Guaranteed monotonicity | yes, if the bins are monotonic | yes (constraints) | no |
| Stability when the population changes | good (wide bins) | average | more fragile |
| Monitoring and validation | standard tools (PSI, tables) | standard tools + explainability | heavier |
| Handling of missing values | separate bin, readable | native | native |

In practice, many banks keep a **scorecard as the baseline model** and set it against a more flexible model, the **challenger**: if the gap in performance is small, as here, they keep the scorecard; if it is large and stable, they adopt the challenger **with its safeguards**. This is the logic of **rigorous evaluation** from Volume III: we do not bow to sophistication without having measured it, with its uncertainty.

> ✅ **Key takeaways.**
> - On our data, three candidates rank almost equally well: the **shape of the effects** matters more than the algorithm. The scorecard beats the raw logistic regression (+0.010 of AUC, positive paired interval) because the truth is not linear; it loses nothing against boosting (a gap of 0.002, within the noise).
> - The **ceiling** (the logistic regression with the true shapes) is 0.777: it places the candidates on the scale of what is attainable.
> - A credit model must be **monotonic** when economics demands it: here, monotonicity constraints cost nothing.
> - A score must be **calibrated**: the scorecard is so by construction on its own sample, not necessarily elsewhere.
> - The **reasons for refusal** can be read in the points lost; they explain, they do not prescribe.

> 📒 **Practice.** Workbook, chapter 1: application 1.3, exercises 1.4 and 1.5.


## 1.3 Performance measures: Gini, KS, ROC

A score is judged on four separate questions that are too often confused: **does it rank well** (discrimination: AUC, Gini, KS), **does it announce the right probabilities** (calibration), **does it stay good when the customers change** (stability), and **with what uncertainty** do we know these measures? This section gives each question its tool, with the proofs that let you reread them, then takes a detour through a **real** dataset, so that we do not believe everything always goes as in our simulated data.

### 1.3.1 The ROC curve and the AUC

For a risk threshold $c$, an application is "flagged" if its risk score exceeds $c$. Two rates describe the rule:

- the **true positive rate** (TPR, the *sensitivity*): the share of the **bads** that are flagged;
- the **false positive rate** (FPR): the share of the **goods** that are wrongly flagged.

The **ROC** curve (*receiver operating characteristic*) plots the TPR against the FPR as the threshold runs through all its values. A random score gives the diagonal; a perfect score, a right angle at the top left. The **AUC**, the area under the curve, has a direct probabilistic interpretation that is easier to remember than the area:

$$\text{AUC}=P(S_{\text{bad}}>S_{\text{good}})+\tfrac12\,P(S_{\text{bad}}=S_{\text{good}}),$$

it is the probability that a **bad** drawn at random has a **higher** risk score than a **good** drawn at random. Let us compute it by hand on six applications: three bads (risk scores 0.9, 0.6, 0.4) and three goods (0.7, 0.3, 0.2). There are $3\times3=9$ pairs (one bad, one good); let us count those where the bad has the higher score:

| bad | against 0.7 | against 0.3 | against 0.2 | pairs won |
|---|---|---|---|---|
| 0.9 | yes | yes | yes | 3 |
| 0.6 | no | yes | yes | 2 |
| 0.4 | no | yes | yes | 2 |

Seven pairs out of nine: $\text{AUC}=7/9\approx0.778$.

### 1.3.2 The Gini and the CAP curve

Risk professionals often prefer the **Gini** (or *accuracy ratio*): $\text{Gini}=2\,\text{AUC}-1$. It is 0 for a random score and 1 for a perfect one. In the example, $2\times\frac79-1=\frac59\approx0.556$. Where does this formula come from? From another curve, the **CAP** (*cumulative accuracy profile*), which sorts the applications from the riskiest to the least risky and plots, against the share of the population examined, the share of the bads **captured**.

> 📐 **Proof: Gini = 2·AUC − 1.** Let $\pi$ be the proportion of bads in the population. When we examine the applications whose score exceeds a threshold, the share of the population examined is $x=\pi\,\text{TPR}+(1-\pi)\,\text{FPR}$ and the share of the bads captured is $y=\text{TPR}$. The area under the CAP is therefore
> $$A_{\text{CAP}}=\int \text{TPR}\;d\bigl[\pi\,\text{TPR}+(1-\pi)\,\text{FPR}\bigr]=\pi\int \text{TPR}\,d\text{TPR}+(1-\pi)\int\text{TPR}\,d\text{FPR}=\frac\pi2+(1-\pi)\,\text{AUC}.$$
> The random score has an area of $\frac12$; the perfect score captures all the bads within the first $\pi$ of the population, an area of $1-\frac\pi2$. The **accuracy ratio** is the ratio of two areas: the one between the score under study and the random score, and the one between the perfect score and the random score:
> $$\text{AR}=\frac{A_{\text{CAP}}-\frac12}{(1-\frac\pi2)-\frac12}=\frac{\frac\pi2+(1-\pi)\text{AUC}-\frac12}{\frac{1-\pi}{2}}=\frac{(1-\pi)(\text{AUC}-\frac12)}{\frac{1-\pi}{2}}=2\,\text{AUC}-1.$$
> The result **does not depend on $\pi$**: this is what allows us to compare Ginis from one portfolio to another... subject to the precautions of 1.3.9.

On our data, here are the Gini of the scorecard and the two curves:

```python
from sklearn.metrics import roc_auc_score, roc_curve
auc = roc_auc_score(y_te, r_card)                    # r_card: risk = − score
fpr, tpr, _ = roc_curve(y_te, r_card)
print(f"AUC {auc:.3f}   Gini {2 * auc - 1:.3f}   KS {np.max(tpr - fpr):.3f}")
```
<!--output-->
```text
AUC 0.771   Gini 0.542   KS 0.406
```


![Left, ROC curves of the three candidates on the test set; right, CAP curve of the scorecard: examining the riskiest 10% of applications captures far more than 10% of the bads.](figures/ch01-roc-cap.png)

The CAP curve can be read without an equation: by examining the 10% of applications that the scorecard considers riskiest, we capture **38% of the bads** (a random score would capture 10%); with 20% of the applications, 57%. The three ROC curves are **almost indistinguishable**: in terms of discrimination, the three models of section 1.2 are at a similar level.

### 1.3.3 The KS: the largest gap between goods and bads

The **Kolmogorov–Smirnov** statistic measures the largest vertical distance between the cumulative distribution functions of the scores of the goods and the bads:

$$\text{KS}=\max_c\,\bigl|F_{\text{bad}}(c)-F_{\text{good}}(c)\bigr|=\max_c\,\bigl(\text{TPR}(c)-\text{FPR}(c)\bigr).$$

It is the largest difference that a single threshold can make between the share of bads and the share of goods caught. The point where it is reached is a **natural cutoff** when we have no information on costs. The KS is widely read in banking, because it boils down to one number and one threshold.


![Distributions of the score of the goods and the bads (left) and their cumulative distribution functions (right): the KS is the largest vertical gap.](figures/ch01-ks.png)

### 1.3.4 From the score to the acceptance policy

A ranking measure does not say **where to cut**. The acceptance policy can be read in a table of trade-offs: at each cutoff, what share of applications do we accept, what default rate do we pay among the accepted, and what rate would the declined have had?

```text
 cutoff  share accepted  default, accepted  default, declined
    540          0.9116             0.0417             0.2451
    560          0.7828             0.0312             0.1623
    580          0.5392             0.0202             0.1058
    600          0.2431             0.0154             0.0739
```


A cutoff of 560 points accepts 78% of applications for a default rate of 3.1% among the accepted (against 6.0% without a score) and declines applications that would have had 16% defaults. Going up to 600 points brings the default rate of the accepted down to 1.5%, at the price of **declining three quarters** of the customers. The right cutoff is not a statistical matter: it depends on the **cost of a default** (the loss on the exposure, section 1.5) and on the **gain from a good customer** (the interest), hence on the bank's margin. The AUC does not choose the cutoff; it only says whether the curve of this trade-off is good.

### 1.3.5 The uncertainty of the measure


An AUC is an **estimate** based on 12,000 loans, 716 of them bad (Volume III, section 5.1: it is the number of bads that counts). What is its margin of error? A **bootstrap** (Volume III, section 1.4) resamples the test rows with replacement and recomputes the AUC: the 95% interval for the scorecard is **[0.752, 0.791]**. The uncertainty is almost **two points of AUC** on each side, whereas the gaps between the models of section 1.2 are one point. This is why we compare two models with an **interval of the difference** on **paired** resamples (the same rows for both models), narrower than each interval taken separately.

⚠️ There are three separate sources of uncertainty: the **test sample** (what the bootstrap measures), the **development sample** (another sample would give another scorecard; we measure this by redoing the whole process on resamples of the development set) and the future **drift** of the population. Only the first is easy to quantify, which explains why real-world performance is generally lower than on the test set.

### 1.3.6 Stability: the population changes

A scorecard is used for years. The customers, meanwhile, change: the bank expands toward young people, the economy worsens, a campaign attracts another profile. The **PSI** (*population stability index*, Volume IV, section 4.7) compares the distribution of a feature, or of the score, between the development population and the current population:

$$\text{PSI}=\sum_{j}(p_j^{\text{current}}-p_j^{\text{dev.}})\,\ln\frac{p_j^{\text{current}}}{p_j^{\text{dev.}}}.$$

Common practice sets **benchmarks**: below 0.10, the population is stable; between 0.10 and 0.25, a change to examine; above that, a major change. These are conventions, not laws.

Let us simulate an influx of young borrowers and heavily indebted applications: we draw 6,000 loans from the **test set**, with a higher probability when the customer is under 30 or has a debt ratio above 40%.

```text
              PSI
score       0.129
age         0.246
debt ratio  0.149
observed default: 0.0893   announced PD: 0.0873   AUC: 0.788
```


The PSI of the score exceeds 0.10 and that of age exceeds 0.20: the alarm goes off. And yet the **ranking power holds** (the AUC of 0.788 is at the level of the test set), and the announced probability of default (8.7%) stays close to the observed default rate (8.9%): the scorecard **saw the extra risk coming**, because its features describe the new customers well. What would break the score is a change in the **relationship** between the features and default (the concept drift of Volume IV, section 4.7), which the PSI does not see.

### 1.3.7 Calibration: is the announced probability the right one?

Calibration is checked **risk class by risk class**. Banks group their customers into a few **ratings** (a *master scale*), each with a probability of default attached. Let us cut the test applications into seven ratings by announced PD, and test, for each rating, the hypothesis "the true probability of default is the announced one" with a **binomial test**: under this hypothesis, the number of defaults in a rating with $n$ applications follows a binomial distribution $\mathcal{B}(n,\text{PD})$.

```text
 rating  loans  announced PD  observed default  p-value
      1    648        0.0077            0.0093   0.6484
      2   2373        0.0152            0.0169   0.5019
      3   2958        0.0269            0.0216   0.0780
      4   2628        0.0458            0.0498   0.3269
      5   1647        0.0766            0.0826   0.3542
      6   1200        0.1367            0.1300   0.5285
      7    546        0.3299            0.3352   0.7850
Hosmer-Lemeshow (10 groups, 10 degrees of freedom): 10.50   p-value 0.398
```


The p-values are high (no rating is rejected at the 5% level), and the **Hosmer–Lemeshow** test, which gathers the applications into ten groups and adds up the terms $(O_g-E_g)^2/[E_g(1-E_g/n_g)]$ ($\chi^2$ distribution with 10 degrees of freedom, since the scorecard was not fitted on these applications; we count 8 on the development sample), does not reject calibration either. The scorecard is calibrated **on this sample**. The reach of this test is limited, however, and we are about to see why.

#### The economic cycle ruins the binomial test

The file `macro_default_rates.csv` gives 80 quarters of default rates for a portfolio of 20,000 loans (an assumed number). The average rate is 3.06%. Let us apply the binomial test, quarter by quarter, to the PD "averaged over the cycle":


![Quarterly default rate of a portfolio and (95%) confidence band of the binomial test around the average PD: most quarters fall outside the band.](figures/ch01-binomial-cycle.png)

The test **rejects 65 quarters out of 80**: the confidence band of the binomial test is narrow (± 0.24 point), while the default rate swings between 1.0% and 12.8%. These rejections do not say that the PD is badly estimated: they say that **the test assumes independent defaults**. But the defaults of a portfolio are **correlated through the economic cycle**: a recession hits all borrowers at once. We model this dependence with a **common factor** (the Vasicek model, which we meet again in chapter 4 in the Basel capital formula): with an asset correlation of only 3%, a binomial test at the 5% level wrongly rejects the true PD **in 85% of cases** (simulation of 2,000 portfolios of 20,000 loans, true PD of 3%). The nominal size of the test is blown to pieces.

Two lessons to remember:

- a **through-the-cycle PD** (the average over the years) and a **point-in-time PD** (which follows the economy) answer two different questions; the first serves capital, the second serves provisions (section 1.5);
- the **binomial test** is **too severe** for an aggregate portfolio: validators use variants that build in a correlation (Blochwitz tests, Vasicek tests) or simply tolerance thresholds fixed in advance. The names of the variants differ from one practice to another; the point to remember is the assumed independence.

### 1.3.8 A detour through real data

So as not to conclude on data that we made ourselves, here are the same measures on a **real dataset**: 30,000 credit card holders (UCI source, CC0 license, Yeh and Lien, 2009; 22% default the following month). The features are the credit limit, age, education level, six months of **payment statuses** (`pay_1` to `pay_6`: −2 = no consumption, −1 = paid in full, 0 = minimum payment, 1 to 8 = months of delay), and the amounts billed and paid. The models are trained on 70% and measured on 30%:

```text
                                 AUC   Gini     KS
pay_1 alone (number)           0.694  0.388  0.383
logistic, all numbers          0.728  0.457  0.381
logistic, pay_1 as categories  0.768  0.536  0.424
boosting                       0.791  0.582  0.448
```


The numbers are of a different order from those of our simulated loans (default is almost four times more frequent, the information on recent behavior is direct), and the story is different: the logistic regression that takes `pay_1` as a **number** (from −2 to 8) loses a lot, because the effect is not linear (−2, −1 and 0 are the statuses of good payers, 2 is already a warning); **treating `pay_1` as categories**, as a binned scorecard does, recovers most of the gain, and boosting does a little better still (it also finds interactions). The lesson is that of 1.2: **it is the shapes that matter**, and we discover them by looking at the data; a scorecard is a good way not to miss them.

### 1.3.9 The pitfalls of measurement

- **The AUC says nothing about calibration.** A score that announced twice the true probability everywhere would rank just as well (the order does not change) and be wrong on every price.
- **The AUC ignores costs.** Two scores with the same AUC can be very different in the zone where the decision is made (the riskiest 20% of applications, or the acceptance cutoff).
- **The Gini depends on the population.** A Gini of 55% on one lender's customers is not comparable with a Gini of 45% on a more homogeneous portfolio: with customers who are more alike, ranking is harder. We compare Ginis **only on comparable populations**.
- **The development Gini is optimistic.** It is measured on the sample where the bins were chosen; the honest measure is that of the **test set** (and, better, of a later period).
- **A falling Gini does not always mean an aging model**: it can reflect a change in the acceptance policy (1.1.7).

> ✅ **Key takeaways.**
> - **AUC** = probability that a bad has a higher risk score than a good; **Gini** = 2·AUC − 1 (proved with the CAP curve, independent of the proportion of bads); **KS** = largest gap TPR − FPR.
> - All three measure **discrimination**, not **calibration**, not the **decision**: the cutoff is chosen from a table of trade-offs and from costs.
> - An AUC comes with its **interval** (bootstrap), and two models are compared on **paired** resamples.
> - The **PSI** detects a change in the population; it does not see concept drift.
> - The **binomial test** of calibration assumes independent defaults and wrongly rejects a portfolio exposed to the economic cycle; it must be complemented by variants that take correlation into account.
> - On real data too, **the shapes of the effects** decide the performance: measure, look at the effects, do not assume.

> 📒 **Practice.** Workbook, chapter 1: application 1.4, exercises 1.6 to 1.8.


## 1.4 ➕ WOE/IV and binning of features

> 🧭 **Optional section.** It takes up again, in more detail, the bins and the weight of evidence of section 1.1. You can go on to 1.5 without reading it.

Section 1.1 cut the features into bins "by hand". This section answers the three questions that any reviewer of the scorecard asks: **what is the IV, a very widely used indicator, good for, and what does it really measure? How do we bin without being arbitrary? What pitfalls lie in wait with the WOE?** The common thread is a warning: the WOE and the IV are excellent tools for **reading**, and poor judges of a binning when there are no safeguards.

### 1.4.1 The information a feature brings: the IV

For a feature cut into bins $j=1,\dots,J$, with $g_j=G_j/G$ the share of the goods and $b_j=B_j/B$ the share of the bads in bin $j$, the **information value** (IV) is

$$\text{IV}=\sum_{j=1}^{J}(g_j-b_j)\,\ln\frac{g_j}{b_j}=\sum_{j=1}^J(g_j-b_j)\,\text{WOE}_j.$$

Every term is **positive** (or zero): if $g_j>b_j$, the WOE is positive and so is the difference; if $g_j<b_j$, both are negative. The IV is therefore a sum of positive terms, zero only if the goods and the bads have the **same distribution** over the bins. It has a precise reading:

> 📐 **The IV is a symmetrized divergence.** Let us expand:
> $$\text{IV}=\sum_j g_j\ln\frac{g_j}{b_j}+\sum_j b_j\ln\frac{b_j}{g_j}=\text{KL}(g\,\|\,b)+\text{KL}(b\,\|\,g),$$
> the sum of the two **Kullback–Leibler divergences** between the distribution of the goods and that of the bads. So the IV measures *how well we can tell* the two populations apart with this feature, in both directions.

The conventions of the trade read an IV as follows.

| IV | Usual reading |
|---|---|
| below 0.02 | useless feature |
| 0.02 to 0.1 | weak predictive power |
| 0.1 to 0.3 | medium predictive power |
| 0.3 to 0.5 | strong predictive power |
| above 0.5 | **suspicious**: data leakage is likely |

These thresholds are **practitioners' conventions**, not theoretical results; the last row is the most useful: an IV that is too good is almost always a construction flaw (we provoke one in 1.4.4). Here are the IVs of our ten features, computed on the development sample with the bins of section 1.1:

```text
debt_ratio            0.403
job_tenure            0.258
incidents_12m         0.240
annual_income         0.236
age                   0.145
amount                0.071
housing               0.054
relationship_years    0.051
term_months           0.029
purpose               0.015
```

The debt ratio is by far the most informative (IV 0.40, strong), ahead of job tenure, incidents and income (0.24 to 0.26, medium) and age (0.15); amount, the length of the relationship and housing are weak; term and purpose are on the edge of useless. This order is consistent with the ranges of points in 1.1.6. Features with a very low IV cost nothing to keep, but they make the scorecard heavier: people often remove those below 0.02 or 0.03.

⚠️ The IV is a **univariate** measure: it does not take into account the redundancy between features (income and the debt ratio overlap), which the regression handles afterwards.

### 1.4.2 How many bins? The IV grows with their number

If we refine the binning, the IV can only grow: there are more ways to separate goods and bads. This growth is not all information; it is also **noise** that we learn. To see it, let us cut age into $k$ equal-count bins, then, as a control, a feature of **pure noise** (a Gaussian draw independent of default). For each binning, we measure the IV on the development sample, then the **same quantity** on the test sample, with the WOEs learned on the development sample:

```text
 bins  age dev.  age test  noise dev.  noise test
    3    0.0603    0.0657      0.0001      0.0008
    6    0.1096    0.1268      0.0015     -0.0012
   12    0.1453    0.1594      0.0032     -0.0034
   25    0.1515    0.1617      0.0096     -0.0048
   50    0.1664    0.1712      0.0332     -0.0108
  100    0.1785    0.1725      0.0553     -0.0155
```


Age gains a lot between 3 and 12 bins (0.06 to 0.15) and then levels off: beyond that, the extra bins add almost nothing on the test set. The **noise** feature shows the other side: its development IV climbs to 0.055 with 100 bins although it contains **no information**; on the test set, it falls to zero or becomes negative (no signal). This is what we call **overfitting the binning**. Two rules follow: we do not choose the number of bins by maximizing the development IV, and we always look at the IV **on a control sample**.

### 1.4.3 Merging to make the rate monotonic

Many features have an effect that economics says is **monotonic**: the longer the relationship, the lower the risk. Cutting into equal-count bins nevertheless produces small reversals due to chance: the rate of the third bin exceeds that of the second for no reason. The classic algorithm is **monotonic merging**: we start from $k=10$ equal-count bins and, as long as the default rate is not monotonic, we **merge the two offending neighboring bins whose merger loses the least IV**. Here is the result on the length of the relationship, then on age:

```text
relationship_years
  before: 10 bins, IV 0.054, rate (%) [8.2 6.8 7.2 6.7 6.3 6.  5.5 5.3 4.6 3.5]
  after: 9 bins, IV 0.054, rate (%) [8.2 7.  6.7 6.3 6.  5.5 5.3 4.6 3.5]
age
  before: 10 bins, IV 0.138, rate (%) [13.4  6.3  5.8  5.1  4.9  4.5  4.7  4.1  5.3  6.3]
  after: 5 bins, IV 0.127, rate (%) [13.4  6.3  5.8  5.1  5. ]
```


For the length of the relationship, a single merger (ten bins become nine) is enough and the IV does not move (0.054): the monotonic binning is **free**. For age, on the contrary, merging **forces** monotonicity where the truth is a U: it groups all borrowers aged 39 and over together and makes **the extra risk of the over-65s disappear** (the last bin has a rate of 5.0%, whereas that of the over-65s is 8.7%). The IV falls only a little (from 0.138 to 0.127), which shows that the IV is not enough to judge a binning: the loss is concentrated in a zone with few people, but economically sensitive.

> 🧪 **Monotonicity is an assumption, not a dogma.** We impose it when it has a foundation (more debt, more risk; more income, less risk) and we **refuse** it when we have good reasons to see a U (age) or a step (housing). A scorecard in which every feature is forced to be monotonic is easier to defend, and sometimes less accurate. In both cases: decide before looking at the result, and write down the reason.

The tools that carry out this search automatically (shallow decision trees, merging algorithms with a $\chi^2$ test, optimization by integer programming) give similar binnings. What matters is the safeguard: minimum counts, justified monotonicity, a check on a separate sample.

### 1.4.4 Three pitfalls of the WOE

**Rare bins.** If a bin contains no bads, $b_j=0$ and $\text{WOE}_j=\ln(g_j/0)=+\infty$. Even with a few bads, the WOE is very unstable. We **smooth** it by adding half an observation to each count (this is the choice made in the chapter's code) or by merging the bin with its neighbor. Section 1.1.7 gave a concrete example: the 50 to 60% debt ratio bin of the accepted sample contained only 20 loans and received a WOE of +0.66.

**Informative missing values.** In our data, job tenure is missing for 7% of the loans, and their default rate is 11.9% against 5.5% for the others: the fact of not supplying the information is itself a signal. Keeping it as a **separate bin** ("missing", WOE −0.75) preserves this signal; **imputing** it (with the median, 6.3 years) destroys it:

```text
IV of job tenure, missing values in a separate bin : 0.258
IV after imputation with the median (6.3 years)  : 0.163
```


Imputation loses more than a third of the feature's information (0.26 against 0.16). This holds for the scorecard; a tree-based model also handles missing values natively. What we must avoid is **assuming that a missing value is neutral**.

**Data leakage.** The last pitfall is the most costly: a huge IV. Let us simulate a feature "number of late payments on the loan" that would only be known after origination: it is zero or almost for the goods, a few units for the bads.

```text
IV of the feature "late payments on the loan": 4.64  (suspicion benchmark: 0.5)
```


An IV of 4.6 (more than ten times that of the debt ratio) is not a windfall, it is **an alarm**: a feature of this kind does not exist on the application date. When an IV clearly exceeds 0.5, we do not congratulate the model, we ask **when** the feature becomes known (Volume III, section 1.1).

### 1.4.5 The WOE is a parameterization, not magic

What do we lose by going through the WOEs instead of giving a regression the **bin indicators** (one 0/1 column per bin)? The WOE imposes on each feature **a single** coefficient $\beta_k$ multiplying precomputed values, whereas indicators let the regression adjust each bin freely. Let us compare the two on the test set:

```text
AUC, WOE scorecard           : 0.7712
AUC, bin indicators          : 0.7778
difference (indicators - WOE): +0.0065  [+0.0023, +0.0105]
```


The two approaches are **very close**: the indicators gain 0.007 of AUC, a small but real gap (the paired interval, from +0.002 to +0.011, excludes zero), because the regression can adjust each bin freely instead of bending to a single coefficient per feature. So the WOE is not a gain in accuracy; it makes the model **more readable**: one coefficient per feature, points that add up, the same scale for all the features, and a way to spot aberrant bins at a glance. It also carries a risk that indicators do not have: the WOE is a **target encoding** (Volume III, section 4.1), computed with the labels; if it is computed on all the data before a validation split, it leaks.

> ✅ **Key takeaways.**
> - $\text{WOE}_j=\ln\frac{g_j}{b_j}$ and $\text{IV}=\sum_j(g_j-b_j)\text{WOE}_j=\text{KL}(g\|b)+\text{KL}(b\|g)$: a univariate indicator of separating power, read with **conventional** thresholds, and **suspicious above 0.5**.
> - The development IV **grows with the number of bins**, even for noise: we check it on a separate sample and keep a few readable bins.
> - **Monotonic merging** is free when economics demands monotonicity; it **does damage** when the truth is a U.
> - **Missing values** often form an informative bin; **rare bins** are smoothed or merged; a **huge IV** is a leakage alarm.
> - The WOE is a **convenient parameterization**, not a source of performance: bin indicators do slightly better (+0.007 of AUC).

> 📒 **Practice.** Workbook, chapter 1: application 1.5, exercises 1.9 and 1.10.


## 1.5 ➕ PD, LGD, EAD and expected credit losses (IFRS 9)

> 🧭 **Optional section.** It extends the score toward what accounting requires: an **amount in dollars**, the loss the portfolio should suffer. The example parameters (stage thresholds, scenario weights) are **illustrative**; the IFRS 9 standard is quoted according to our state of knowledge at the time of writing (2026), and its exact requirements are to be checked in the text in force. Nothing here is accounting advice.

A score gives a probability. A bank must set aside **dollars** as provisions. Going from one to the other is a multiplication of three quantities, which we model **separately** because they do not have the same causes: the **probability of default** (PD), the **loss given default** (LGD) and the **exposure at default** (EAD). The **expected credit loss** (ECL) of a loan is

$$\text{ECL}=\text{PD}\times\text{LGD}\times\text{EAD}.$$

For a loan of \$10,000 with a PD of 3%, an LGD of 45% and an EAD of \$10,000, the expected loss is $0.03\times0.45\times10{,}000=135$ dollars. This loss is not a risk, it is a **predictable cost**: the bank covers it through the interest rate and through its provisions. **Risk** proper (the deviation around this average) is the business of capital (chapter 4).


### 1.5.1 The PD: twelve months or a lifetime

Two horizons coexist. The **12-month PD** is the probability of default in the coming year, the one our scorecard gives. The **lifetime PD** is the probability of default before the loan matures, necessarily larger. If the yearly risk is constant and equal to $h$, the probability of **surviving** $t$ years is $(1-h)^t$, hence

$$\text{PD}_{\text{cumulative}}(T)=1-(1-h)^T,\qquad \text{marginal PD of year } t=(1-h)^{t-1}\,h.$$

For $h=3\%$: $1-0.97^3=8.7\%$ over three years, $1-0.97^5=14.1\%$ over five years, with marginal probabilities of default of 3.00%, 2.91%, 2.82%… that decrease a little because fewer survivors remain. The assumption of a constant risk is a simplification: in reality, the risk depends on the age of the loan, on the economy and on the rating, which migrates (section 1.6 gives the "transition matrix" version of the same idea).

> 💡 **Why two PDs?** Because the IFRS 9 standard asks for provisions sometimes over one year, sometimes over the whole lifetime, depending on the state of the loan (1.5.4). The scorecard's 12-month PD is not always enough.

### 1.5.2 The LGD: what is really lost

The LGD is the **share of the exposure that we do not recover** after default: $\text{LGD}=1-\dfrac{\text{discounted recoveries}}{\text{EAD}}$. It depends on the **security** (a personal guarantee, a pledge), on the **recovery process** (costs, delays) and on the timing. The file `recoveries.csv` gives, for 6,000 defaulted loans, the loss actually suffered as a share of the exposure, assumed to be **already discounted** (this is the convention of this chapter); it also gives the recovery time, nineteen and a half months on average, for a dollar recovered in nearly twenty months is worth less than a dollar today (at 6% a year, about \$0.91).

Let us look first at the **distribution**, which is nothing like a bell:


![Distribution of the loss given default: U-shaped (many losses near zero or near total), and very different depending on the security.](figures/ch01-lgd.png)

The mean LGD is 46%. The shape is a **U**: 12% of the loans are fully recovered (zero loss), 9% are hardly recovered at all (loss above 95%), and the rest is spread between the two. The mean by type of security varies widely: **61%** with no security (2,993 loans), **37%** with a pledge (1,155 loans), **27%** with a personal guarantee (1,852 loans).

How do we model a quantity bounded between 0 and 1, with a U shape? Four candidates, compared on 30% of test loans (with security, purpose and amount as features):

- the **overall mean** (the naive baseline);
- **linear regression**, which can go outside $[0,1]$;
- **"fractional" regression**: a binomial GLM with a logit link, applied to the LGD taken as a proportion (Volume II, section 2.2 for the logit link), which stays within $[0,1]$;
- a **two-step model**: the probability of a zero loss (logistic regression), then the mean LGD among the nonzero losses (fractional regression).

```text
                               absolute error    RMSE      R²
overall mean                           0.3063  0.3443 -0.0003
linear regression                      0.2591  0.3047  0.2165
fractional regression                  0.2591  0.3048  0.2163
two steps                              0.2591  0.3048  0.2163
true expected value (ceiling)          0.2577  0.3049  0.2158
```


The three models do **exactly as well as one another** (absolute error 0.259, $R^2=0.216$) and clearly beat the overall mean (0.306, zero $R^2$). The ceiling itself, the true conditional expected value known by construction, is no higher: **what we can predict of an individual loan's LGD is very limited**. The security explains the **mean** of a segment but, within a segment, the losses stay scattered between 0 and 1. The accuracy of an LGD is therefore judged **by segment**, and the individual error matters little for a portfolio provision (where only the mean counts).

⚠️ Three precautions. First, recovery is **slow and censored**: recent defaults have not finished recovering, and their observed LGD is too high (we exclude them, or we project). Next, LGDs are **higher in a crisis** (security worth less, slower recoveries): regulatory approaches ask for a *downturn* LGD, which our file does not allow us to estimate. Finally, linear regression can go outside $[0,1]$ with other features; here, with two categorical features and the amount, it does not, and the difference does not show.

### 1.5.3 The EAD: what will have been lent at the time of default

For an amortizing loan, the exposure on a given date is known (an amortization schedule). For a **revolving credit line** (overdraft, card), the customer can **draw** more before defaulting. We model the exposure at default as

$$\text{EAD}=\text{drawn}+\text{CCF}\times(\text{limit}-\text{drawn}),$$

where the **credit conversion factor** (CCF) is the share of the **undrawn** amount that will be drawn before default. In `revolving_defaults.csv`, we have 8,000 lines that defaulted, with the amount drawn one year before:

```text
            mean_utilization  mean_ccf
quintile 1             0.137     0.495
quintile 2             0.272     0.443
quintile 3             0.383     0.414
quintile 4             0.506     0.357
quintile 5             0.691     0.299
total actual EAD $23.8M; drawn one year before $14.5M; EAD with the mean CCF $23.4M
```


The mean CCF is 0.40: on average, **40% of what was undrawn is drawn before default**. It is higher for **little-used** lines (0.50 in the first quintile of utilization, 0.30 in the last): a customer in difficulty empties their reserve. Using the amount drawn one year before as the EAD would give \$14.5M for \$23.8M actually exposed: the exposure would be **underestimated by 39%**. Applying the mean CCF gives \$23.4M, within 2% of reality; a regression of the CCF on utilization (slope −0.35, $R^2$ of 0.10) is a modest improvement. As with the LGD, the mean is well estimated, the individual detail much less so.

### 1.5.4 IFRS 9: three stages

The **IFRS 9** standard (in force since 2018, according to our state of knowledge; to be checked) replaces provisioning for **incurred** losses with provisioning for **expected** losses. The principle is to sort loans into **three stages**:

| Stage | Situation of the loan | Provision |
|---|---|---|
| **1** | credit risk **not significantly increased** since origination | **12-month** expected loss |
| **2** | credit risk **significantly increased** since origination, no default | **lifetime** expected loss |
| **3** | **actual default** | lifetime expected loss, on a defaulted loan (PD = 1) |

The idea is **forward-looking**: we do not wait for default before setting money aside, we do it as soon as the risk clearly worsens. The standard leaves each institution to define precisely the "significant increase"; it only supplies presumptions (more than 30 days past due generally signals a significant increase, more than 90 days past due a default). Our **example rules**, on the 20,000 loans of `ifrs9_portfolio.csv`, are:

- stage **3**: 90 days past due or more;
- stage **2**: 30 days past due or more, **or** a current PD more than 2.5 times the origination PD, **or** a restructured loan;
- stage **1**: all the others.

```text
         loans   ead_M  ecl_M  coverage_%
stage                                    
1      16607.0  251.65   2.92        1.16
2       2923.0   43.43   1.78        4.09
3        470.0    7.32   2.89       39.48
total  20000.0  302.41   7.59        2.51
```


The portfolio has 16,607 loans in stage 1, 2,923 in stage 2 and 470 in stage 3, for an exposure of \$302M and a **total expected loss of \$7.6M** (2.5% of the exposure). The **coverage** (expected loss divided by exposure) rises sharply from one stage to the next: 1.2% for stage 1, 4.1% for stage 2, 39% for stage 3. Moving from one stage to another is a **threshold effect**: if we provisioned **the whole portfolio over 12 months**, the expected loss would be \$4.1M; **all of it over the lifetime**, \$6.7M, that is, 1.6 times more, for an average residual maturity of 3.7 years. So a loan that tips into stage 2 sees its provision **jump all at once**, which makes the bank's earnings **sensitive to the transfer rules**, a point that regulators and auditors examine closely.

The expected loss of a stage 2 loan is the **sum over the years** of its residual life: probability of default in year $t$ ($(1-h)^{t-1}h$, with $h$ the annual PD), loss given default, and exposure at that date (which falls with amortization), **discounted** at the loan's effective interest rate. The details are in the workbook (application 1.7).

### 1.5.5 Looking ahead: the scenarios

IFRS 9 asks for the expected loss to reflect **forward-looking information**, hence the expected economy and not only yesterday's. Institutions compute the loss under **several macroeconomic scenarios** and take an **average weighted by their probability**. To translate a scenario into a PD, we rely on the historical relationship between the economy and defaults, that of `macro_default_rates.csv`: a regression of the logit of the quarterly default rate on growth, unemployment and the change in housing prices.

```text
const            -5.030
gdp_growth       -0.401
unemployment      0.245
housing_change   -0.063
R² = 0.989
           growth  unemployment  housing  modeled default (%)  weight  ECL ($M)
central       1.4           8.2      0.6                 2.61     0.5      7.59
adverse      -1.0           9.5     -2.5                10.51     0.3     19.89
favorable     2.4           7.4      2.5                 1.29     0.2      5.27
```


The regression explains most of the variations in the logit of the default rate ($R^2=0.99$ on the historical data): one point less of growth multiplies the odds of default by 1.5 (+49%), one more point of unemployment raises them by 28%. The **central** scenario (the average economy of the historical data) gives 2.6% defaults; the **adverse** one (a moderate recession, unemployment at 9.5%, falling housing prices), 10.5%; the **favorable** one, 1.3%. We multiply the PD of each loan by the ratio between the scenario's rate and the central one (the stages stay fixed for simplicity: in reality, an adverse scenario also makes loans **tip** into stage 2).

The expected loss is \$7.6M in the central scenario, \$19.9M in the adverse one (multiplied by 2.6) and \$5.3M in the favorable one. Weighted 50 / 30 / 20%, they give a **weighted expected loss of \$10.8M**, that is, about **43% more than the central one**. One point deserves to be understood: the loss under the **average scenario** (the weighted economy: growth 0.9%, unemployment 8.4%) would be \$9.1M, **less** than the weighted loss of the three scenarios: the loss is a **convex** function of the economy (a bad scenario costs more than a good one gains), so that averaging the economy **underestimates** the average loss by \$1.7M. This is why the standard asks for several scenarios and not one "average" scenario.

Finally, the **sensitivity** of the provision to the PD is almost linear for stages 1 and 2: a PD multiplied by 2 gives \$11.9M (1.6 times the central loss, not 2 times, mainly because stage 3, \$2.9M, is insensitive to the PD) and multiplied by 3, \$16.0M.

⚠️ **Limits.** The scenarios and their weights are **judgments**, which auditors examine; the macro-default relationship is estimated on 80 quarters of **a single portfolio**; the PDs of `ifrs9_portfolio.csv` are assumed to be already "point in time"; the LGD of this file is not a downturn LGD.

> ✅ **Key takeaways.**
> - $\text{ECL}=\text{PD}\times\text{LGD}\times\text{EAD}$: three quantities modeled separately. The expected loss is a **predictable cost**, not a risk.
> - **PD**: over 12 months or over the lifetime ($1-(1-h)^T$ if the risk is constant). **LGD**: U-shaped, closely tied to the security, **hard to predict individually** (the three models tested have the same $R^2$ of 0.22, ceiling included) but well estimated by segment. **EAD**: the CCF captures the share drawn before default (0.40 on average); ignoring future draws underestimates the exposure by 39%.
> - **IFRS 9**: stage 1 (12 months), stage 2 (lifetime, after a significant increase in risk), stage 3 (default). Moving from 1 to 2 multiplies the provision (by 1.6 on average here).
> - Weighted **scenarios** replace an average scenario: the loss is **convex** in the economy, and averaging the economy underestimates the loss.

> 📒 **Practice.** Workbook, chapter 1: applications 1.6 and 1.7, exercises 1.11 and 1.12.


## 1.6 ➕ Rating migration and transition matrices

> 🧭 **Optional section.** It studies the **dynamics** of risk: a rating is not frozen, it goes up and down, and the probability that a borrower defaults within five years depends on this path.

Banks and rating agencies place borrowers on a **rating scale** (here from 1, the best, to 7, the riskiest) and follow how they evolve each year. The table of the probabilities of moving from one rating to another is the **transition matrix**. It serves three purposes: estimating the probability of default **over several years** (1.6.4), anticipating the **deterioration** of a portfolio (it is one of the engines behind the IFRS 9 stages of section 1.5), and simulating stress scenarios. This section estimates it on ten years of ratings, compares it with the **programmed truth**, and shows why an "average" matrix misleads in a crisis.


### 1.6.1 What is a transition matrix?

Let $X_t$ be the rating of a borrower at the end of year $t$, in $\{1,\dots,7\}$, plus the **default** state (coded 8). The annual transition matrix $P$ has the entries $P_{ij}=P(X_{t+1}=j\mid X_t=i)$: each **row** is a probability distribution (it sums to 1). Two properties give it its structure:

- **default is absorbing**: a borrower in default stays there ($P_{88}=1$); the full matrix is therefore of size $8\times8$, and we estimate its first 7 rows;
- ratings move **little**: the **diagonal** dominates (most often, the rating stays the same), and moves to a neighboring rating are far more frequent than jumps of several notches.

The last column is the **one-year probability of default** of each rating: this is the link with everything that came before. Here is the **true** matrix used to simulate the data (a "neutral" year, with no economic shock):

```text
             1     2     3     4     5     6     7  default
rating 1  91.5   7.0   1.0   0.3   0.1   0.0   0.0      0.1
rating 2   4.0  88.0   6.0   1.2   0.4   0.2   0.1      0.1
rating 3   0.5   6.0  86.0   5.5   1.2   0.4   0.2      0.2
rating 4   0.2   1.0   7.0  83.0   6.2   1.5   0.6      0.5
rating 5   0.1   0.3   1.2   7.5  80.0   7.0   2.2      1.7
rating 6   0.0   0.2   0.4   1.5   8.0  76.0   8.0      5.9
rating 7   0.0   0.0   0.2   0.5   2.0   9.0  60.0     28.3
```

How to read it: a borrower rated 4 has an 83.0% chance of staying at 4, 7.0% of moving to 3 (an improvement), 6.2% of moving to 5, and a **0.5% chance of defaulting within the year**. Rating 7, the riskiest, defaults in more than one case out of four (28.3%).

### 1.6.2 Estimating by cohorts

The simplest estimation is called the **cohort method**: for each starting rating $i$, we count, among the borrowers rated $i$ at the start of the year, how many end up in state $j$ at the end of the year, and we divide:

$$\widehat P_{ij}=\frac{N_{ij}}{N_{i\cdot}}.$$

This is the maximum likelihood estimator of a multinomial model, independently for each row. One practical question remains: what do we do with borrowers **whose rating is withdrawn** (exit from the portfolio, early repayment, loss of contact)? We count them separately and **remove them from the denominator** for the year: the assumption is that their exit tells us nothing about their risk, and it is only an assumption (it is true in our data, where 4% leave each year at random; it is often false in reality, where people leave more readily when all is well, or when all is going very badly).

Here are the transition counts of the panel (5,000 borrowers followed for up to ten years, 39,102 "borrower-year" observations), before the division:

```text
          withdrawn     1     2     3     4     5     6    7  default
rating 1         96  2150   205    29     1     2     0    0        1
rating 2        280   254  5669   447    91    31    16    6        6
rating 3        404    55   605  8401   625   174    46   26       23
rating 4        390    26    91   653  7770   650   163   75       55
rating 5        215     2     8    56   416  4179   439  141      109
rating 6        115     0     5     3    44   174  1977  279      186
rating 7         37     0     0     0     5    20    87  702      387
```

The counts are very uneven: 10,359 borrower-years for rating 3, 1,238 for rating 7. Rare transitions (a jump from rating 1 to rating 5) rest on a few cases or none, hence the importance of **uncertainty**. To measure it, we resample the **borrowers** (not the rows: the years of a single borrower are not independent): this is a cluster bootstrap.


```text
          true PD (%)  estimated PD (%)  CI low  CI high
rating 1          0.1              0.04    0.00     0.13
rating 2          0.1              0.09    0.03     0.19
rating 3          0.2              0.23    0.15     0.33
rating 4          0.5              0.58    0.44     0.73
rating 5          1.7              2.04    1.65     2.45
rating 6          5.9              6.97    6.14     8.00
rating 7         28.3             32.22   29.59    34.71
```


The estimated probability of default is **systematically higher** than the true one for the risky ratings (7.0% against 5.9% for rating 6, 32.2% against 28.3% for rating 7), and the true value falls outside the confidence interval for two ratings out of seven (6 and 7): this is not a flaw of the estimator but a **revelation**. The true matrix describes a neutral year; but the panel contains ten years, **two of them in recession**, which increase the downgrades. The estimated matrix is therefore an **average over the cycle**, darker than a neutral year. Let us see it.


![Left, transition matrix estimated by cohorts; right, its difference from the true matrix of a neutral year: the diagonal is weaker and the downgrades stronger.](figures/ch01-migration.png)

### 1.6.3 The economy distorts the matrix

Let us separate the years. The default rate of the whole panel and the share of **downgraded** borrowers (end rating worse than the start rating) vary widely:

```text
year                 0        1        2        3        4        5        6        7        8        9
borrowers      5000.00  4755.00  4517.00  4268.00  4041.00  3814.00  3527.00  3260.00  3046.00  2874.00
default_pct       1.10     1.07     1.44     1.34     1.76     3.64     4.17     2.39     1.77     1.74
downgrade_pct     7.42     7.00     8.10     9.98    12.00    19.87    19.14    11.60     7.78     6.40
```


Years 5 and 6 stand out: the default rate goes from 1.1–1.8% in ordinary years to 3.6–4.2%, and the share of downgrades from 6–12% to nearly 20%. Let us compare the matrices estimated on **two sub-periods**: the calm years (0 to 3, 8 and 9) and the recession (5 and 6).

```text
          calm PD (%)  recession PD (%)  calm defaults  recession defaults  ratio
rating 1         0.07              0.00              1                   0   0.00
rating 2         0.08              0.08              3                   1   1.04
rating 3         0.13              0.49              8                   9   3.85
rating 4         0.45              1.11             28                  18   2.46
rating 5         1.39              4.71             46                  49   3.38
rating 6         4.95             14.07             79                  76   2.84
rating 7        24.49             51.55            167                 133   2.11
```


For the ratings in the middle of the scale (3 to 6), the **probability of default is multiplied by 2.5 to 3.9** in recession: for rating 5, from 1.4% to 4.7%. For the first two ratings, defaults are so rare (zero to three per sub-period) that the ratio is meaningless: this is the limit of any estimation of rare transitions. For rating 7, the ratio is only 2.1: a PD that is already high (24.5% in calm times) cannot be multiplied by more than about 4. The factor programmed in the simulator, which multiplies the raw probabilities of downgrade by $e^{0.6\,\Delta z}\approx2.75$ before renormalization, gives the same order of magnitude.

> 💡 **"Through the cycle" or "point in time"?** The average matrix (1.6.2) suits a long horizon and capital, which must survive a crisis. The matrix of a given year (or of a state of the economy) suits provisions (section 1.5), which must reflect the current situation and the outlook. Using the average for provisioning **underestimates** the loss of a recession and **overestimates** that of an expansion. This is why institutions estimate matrices **conditional** on an economic indicator, which we do here in the simplest way: one matrix per regime.

### 1.6.4 The probability of default over several years

The strength of a matrix is that it gives the PD at an **$n$-year horizon**. If the next rating depends only on the current one (the Markov property) and if the matrix is the same every year (homogeneity), the $n$-year matrix is the $n$-th power of the annual matrix: $P^{(n)}=P^n$. With default absorbing, the last column of $P^n$ is the **cumulative probability of default** at $n$ years for each starting rating.

```python
M_abs = np.vstack([M_hat, np.r_[np.zeros(7), 1.0]])       # adds the row "default → default": the state is absorbing
PD_5 = np.linalg.matrix_power(M_abs, 5)[:7, 7]             # cumulative default at 5 years, rating by rating
print((100 * PD_5).round(1))
```
<!--output-->
```text
[ 0.4  1.2  2.7  6.5 17.  39.3 76.5]
```

At 5 years, rating 1 has a cumulative risk of 0.4% and rating 7 one of 76.5%: three borrowers out of four default within five years. Let us compare this prediction with what we actually observe by following the **initial cohort** (the 5,000 borrowers of year 0, followed over five years, with withdrawals treated as exits without default), and with the true value $P^5$ of the neutral matrix:

```text
          estimated matrix (%)  true matrix (%)  observed cohort 0 (%)
rating 1                   0.4              0.6                    0.5
rating 2                   1.2              1.0                    0.8
rating 3                   2.7              2.0                    1.1
rating 4                   6.5              5.0                    5.2
rating 5                  17.0             13.3                   10.8
rating 6                  39.3             31.7                   28.1
rating 7                  76.5             69.5                   63.0
```


![Cumulative probability of default by horizon, for four starting ratings: the matrix estimated over ten years (solid line) is darker than the neutral matrix (dashes), and the gap widens with the horizon, except for rating 7, where both curves level off.](figures/ch01-cumulative-pd.png)

There are three things to read here. **First**, the cumulative PD grows **faster than in proportion** to the number of years for **good** ratings (rating 3: 2.7% at 5 years for 0.23% at one year, that is, twelve times more for five times as long), because these borrowers first migrate to riskier ratings before defaulting; it **flattens out** for very bad ratings (saturation). **Second**, the estimated matrix gives higher 5-year PDs than the neutral matrix from rating 2 on (rating 5: 17.0% against 13.3%), since it includes the recession: errors **accumulate** with the horizon. **Third**, the year 0 cohort, which goes through years 0 to 4, hence **before** the recession, sees fewer defaults than both matrices for five ratings out of seven (rating 5: 10.8%): the average annual matrix is neither the past cohort nor the one to come. The gap is not a calculation error: it is the difference between **the average of the cycle** and **one particular piece of the cycle**.

### 1.6.5 The assumptions: Markov, homogeneity

The calculation $P^n$ assumes two things, which we **test** before relying on it.

**The Markov property**: tomorrow's rating depends only on today's, not on the path taken. In reality, there is often a **momentum** effect: a recently downgraded borrower is more likely to be downgraded again than one that has remained stable. Let us test it on the borrowers rated 4: are they riskier if they come from **higher up** (they were downgraded), from **lower down** (they improved) or if they were already at 4 the year before?

```text
col_0                      better  default  downgraded  unchanged  withdrawn
origin                                                                      
came from a better rating     7.1      0.4         9.2       80.7        2.6
came from a worse rating      8.7      0.9         9.6       77.5        3.3
was already 4                 7.7      0.6         9.5       78.1        4.2
chi-square test of independence: p = 0.49
```


The distributions of outcomes are **similar** whatever the origin (the probability of a downgrade stays around 9 to 10%, that of default below 1%) and the test of independence gives $p=0.49$: we **detect no momentum effect**, which is consistent with the truth, since our data were simulated with Markov transitions. On real data, this test often concludes the opposite, and the model is then enriched (the state becomes the rating **and** the previous rating, or the time spent in the rating).

**Homogeneity over time**, on the other hand, is plainly **false** here: we have just seen that two years out of ten multiply defaults by about three. A formal homogeneity test compares the matrices of two periods (a chi-square comparison row by row); it rejects massively for the ratings in the middle of the scale. The practical consequence: the power $P^n$ of an average matrix is an **approximation**, valid on average over a cycle and misleading on the day of a crisis.

### 1.6.6 A word on continuous time

One year is an arbitrary step: we would like the transition probability over six months, or over eighteen. The **continuous-time** model describes the transitions with a **generator** $Q$ (instantaneous rates of moving from one rating to another) such that $P(t)=e^{tQ}$. We obtain it formally with the **matrix logarithm** $Q=\ln P$, which we can compute on the estimated matrix:

```text
negative off-diagonal entries: 7  (the lowest: -0.001)
[[-0.107  0.097  0.01  -0.001]
 [ 0.044 -0.145  0.079  0.013]
 [ 0.005  0.071 -0.176  0.074]]
```


The logarithm of the estimated matrix contains 7 **negative rates** (very small: −0.001 at the lowest, in the rarest transitions), which makes no sense for a rate of transition. An annual matrix is called **embeddable** when a valid generator exists; the estimated one is not. We then **regularize** it (we replace the negative rates with zero and readjust the diagonal) or we estimate the generator directly from the time spent in each rating, which is another method (the duration estimator, in continuous time). Remember the precaution: **the square root of a transition matrix is not always a transition matrix, nor is its logarithm always a valid generator**.

> ✅ **Key takeaways.**
> - A **transition matrix** is a stochastic matrix whose last column is the one-year PD; default is **absorbing**. The **cohort** estimator is a simple ratio of counts; its uncertainty is measured with a bootstrap **by borrower**.
> - **Rare transitions** are poorly estimated; the extreme ratings have few observations.
> - The economy **distorts** the matrix: in recession, the PD of the middle ratings is multiplied by 2.5 to 3.9 in our data. An average matrix serves capital, a conditional matrix serves provisions.
> - The $n$-year PD is the last column of $P^n$, under the assumptions of **Markov** and **homogeneity**, which we test: here, no momentum effect, but strong heterogeneity over time.
> - The logarithm of an estimated matrix is not always a valid generator.

> 📒 **Practice.** Workbook, chapter 1: application 1.8, exercises 1.13 and 1.14.


## Chapter 1 summary

You can now:

- **frame** a credit score: population, definition of default, observation and performance windows, samples, and the safeguard against data leakage (keep only what is known on the application date);
- **build a scorecard**: cut into bins, compute the **WOEs** (by hand on an example), estimate a logistic regression, write the result in **points** with a base score and a PDO, read a scorecard and explain a refusal by its **reasons**;
- **measure the effect of declined applications**: a scorecard built only on accepted applicants announces 4.4% defaults when the population that applies has 6.0%;
- **compare** a scorecard, a raw logistic regression and monotonic boosting on a test sample, with paired intervals, and understand **why** (the shape of the effects, revealed by the programmed truth);
- **measure** a score: AUC, **Gini = 2·AUC − 1** (proved with the CAP curve), **KS**, table of cutoffs, bootstrap interval, **PSI**, calibration by rating (binomial test, Hosmer–Lemeshow) and its limits when the economic cycle correlates defaults;
- (optionally) **judge a binning**: IV (a symmetrized Kullback–Leibler divergence), monotonic merging, rare bins, informative missing values, suspicious IV;
- (optionally) **put a figure on an expected loss**: 12-month and lifetime PD, LGD (U-shaped, hard to predict individually), CCF and EAD, **three IFRS 9 stages**, weighted macroeconomic scenarios and the convexity effect;
- (optionally) **estimate a migration matrix**, see the economy distort it, compute a PD over several years with a matrix power, **test** Markov and note the limits of homogeneity and of continuous time.

The chapter put numbers on ideas that often remain slogans:

| Question | What we measured |
|---|---|
| Performance of the scorecard (test set) | AUC 0.771 [0.752, 0.791], Gini 0.542, KS 0.406 |
| Scorecard against raw logistic regression | +0.010 of AUC, paired interval [+0.001, +0.018] |
| Scorecard against monotonic boosting | −0.002 of AUC, within the noise; ceiling (true shapes): 0.777 |
| Acceptance policy at 560 points | 78% of applications accepted, 3.1% defaults among the accepted |
| Scorecard built on accepted applicants only | AUC 0.716 instead of 0.771; announced PD 4.4% for an actual 6.0% |
| Influx of young borrowers | PSI of the score 0.129, of age 0.246; the scorecard stays calibrated (8.7% announced, 8.9% observed) |
| Binomial test, 80 quarters | 65 rejections; with an asset correlation of 3%, it wrongly rejects 85% of the time |
| Real dataset (credit card) | AUC 0.728 (all numbers), 0.768 (status as categories), 0.791 (boosting) |
| IV of a noise feature | 0.055 on development, −0.016 on test (100 bins) |
| Job tenure | IV 0.258 with missing values in a separate bin, 0.163 after imputation |
| LGD | mean 46% (61% with no security, 27% with a personal guarantee); $R^2$ of 0.22, ceiling included |
| EAD of a revolving line | mean CCF 0.40; EAD underestimated by 39% if we ignore future draws |
| IFRS 9 expected loss | \$7.6M (2.5% of \$302M); \$10.8M when weighting three scenarios, 43% more |
| Migration in recession | PD of the middle ratings multiplied by 2.5 to 3.9 |
| 5-year PD of rating 5 | 17.0% (estimated matrix), 13.3% (neutral matrix), 10.8% (cohort observed before the recession) |

The common thread of the chapter fits in one sentence: **a credit score is odds written in points, and its value is measured with indicators that answer different questions** (does it rank well, is it calibrated, is it stable, with what uncertainty). Each time we compared models, sophistication brought less than the **shape of the effects** and the **quality of the data**; each time we translated a score into dollars, the assumption about the economy weighed more than the model.

> 🧭 **In practice: a checklist for a credit score.**
> 1. The population, the definition of default and the windows are written down (1.1.2).
> 2. No feature is later than the application date; no IV is abnormally high (1.4.4).
> 3. The bins hold enough people, are justified, and are monotonic when economics demands it (1.1.3, 1.4.3).
> 4. Declined applications are discussed: is the sample representative of the applicants (1.1.7)?
> 5. Gini, KS and AUC are given **with their interval**, on a test sample (1.3.5).
> 6. Calibration is checked by rating, with a test that takes correlation into account (1.3.7).
> 7. Stability is monitored (PSI of the score and of the features, 1.3.6).
> 8. The reasons for refusal can be read from the scorecard (1.2.6).
> 9. The PD feeds an expected loss with documented LGD, EAD and scenarios (1.5).

The next chapter changes trade, not logic: **insurance**. A mutual insurer does not lend, it **promises** to pay claims; its risk is the **frequency** and the **cost** of these claims, which we model separately and turn into a **price** (a tariff) and into **reserves**, a path parallel to that of the PD, the LGD and the EAD.

> 📒 **Practice.** Workbook, chapter 1: applications 1.1 to 1.8 (full scorecard, reject inference, model comparison, performance and stability, WOE and monotonic merging, LGD and CCF, IFRS 9 expected loss, migration matrix) and exercises 1.1 to 1.14.


---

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


## One reading rule for the whole chapter

In this volume, **a model figure is never given alone**: it comes with its uncertainty, or with a comparison to the truth when we have it. This has been the common thread of the series since Volume III (rigorous evaluation), and it matters even more here: a tariff or a reserve commits money, and the gap between a *precise* figure and a *correct* figure has to be paid for.


## 2.1 Frequency and severity models

Over a year, an auto insurance contract produces either nothing (most often), or one claim, or, rarely, several. When there is a claim, its amount ranges from a few dozen dollars to several million. This section **separates these two sources of randomness**, because they obey neither the same distributions nor the same risk factors, and then **puts them back together** to describe what the portfolio will cost over a year.

### 2.1.1 The cost of a contract: a number, then an amount

Let $N$ be the number of claims of a contract over the period and $X_1,\dots,X_N$ their amounts. The **total cost** is
$$S=\sum_{k=1}^{N}X_k,\qquad S=0\ \text{if } N=0.$$
This is the structure of the **collective risk model**: $N$ is the *frequency* (a count variable), and the $X_k$ form the *severity* (positive amounts). We usually assume that the $X_k$ are **independent of each other and independent of $N$**, and identically distributed. These assumptions are wrong in a thousand ways (one storm causes many claims at once), but they give a starting point we can compute with, and at the end of the section we will see what they cost.

**Worked by hand.** Five contracts, one year each:

| Contract | Claims $N$ | Amounts (\$) | Cost $S$ (\$) |
|---|---|---|---|
| 1 | 0 | — | 0 |
| 2 | 1 | 1,800 | 1,800 |
| 3 | 0 | — | 0 |
| 4 | 2 | 900; 2,400 | 3,300 |
| 5 | 0 | — | 0 |

The mean frequency is $3/5=0.6$ claims per contract per year. The mean severity is $(1{,}800+900+2{,}400)/3=1{,}700$ dollars. The mean cost per contract is $5{,}100/5=1{,}020$ dollars, and we do find $0.6\times1{,}700=1{,}020$: **the mean cost is the product of the mean frequency and the mean severity**. This equality, proved below, is the foundation of all pricing.

Let us look at our data. Each row of `pol` is a contract over one year, with its **exposure** (the fraction of the year during which the contract was in force: 0.5 for a contract canceled at the end of June).

```python
summary = pol.groupby("year").agg(contracts=("policy_id", "size"), exposure=("exposure", "sum"),
                                  claims=("n_claims", "sum"))
summary["frequency"] = summary["claims"] / summary["exposure"]     # claims per year of exposure
print(summary.round(3))
```
<!--output-->
```text
      contracts   exposure  claims  frequency
year                                         
2022      30244  26199.870    1679      0.064
2023      32741  28320.718    1907      0.067
2024      37015  32080.943    2136      0.067
```

The exposure grows from one year to the next (the portfolio is expanding), and the frequency stays close to 6.6%: this is what we expect from a stable portfolio.

### 2.1.2 Counting claims: Poisson and exposure

The reference model for a number of claims is the **Poisson distribution**:
$$P(N=k)=e^{-\mu}\frac{\mu^k}{k!},\qquad E[N]=\mathrm{Var}(N)=\mu.$$
It has a justification: if claims occur independently of each other, at a constant rate, the number of claims over a given duration follows a Poisson distribution. For a contract with exposure $e_i$ and **annual rate** $\lambda$, we therefore set $N_i\sim\mathrm{Poisson}(e_i\lambda)$: a contract covered for six months expects half as many claims as a one-year contract. The exposure enters the model as an **offset**: $\ln\mu_i=\ln e_i+\ln\lambda$, that is, an explanatory variable whose coefficient is forced to equal 1.

> 📐 **Estimator of the rate.** The log-likelihood of $n$ contracts is $\ell(\lambda)=\sum_i\bigl[N_i\ln(e_i\lambda)-e_i\lambda-\ln N_i!\bigr]$. Differentiating, $\ell'(\lambda)=\sum_i N_i/\lambda-\sum_i e_i=0$, hence
> $$\hat\lambda=\frac{\sum_i N_i}{\sum_i e_i}.$$
> The estimated rate is the **total number of claims divided by the total exposure**, not by the number of contracts. The Fisher information is $\sum_i e_i/\lambda$, so $\mathrm{Var}(\hat\lambda)\approx\lambda/\sum_i e_i$: for a given rate, the uncertainty depends only on the total exposure.

On our data, $\hat\lambda=6.61$% per year of exposure, with a standard error of 0.09 points (for a total exposure of 86,602 years). If we had divided by the number of contracts instead of the exposure, we would have obtained 5.72%, a rate **underestimated** by 13% because incomplete contracts count as a full year: a classic, silent mistake, and one that distorts the price.

> ⚠️ **Exposure or number of contracts?** The denominator of a frequency is the duration of coverage, not the number of rows. A tariff built with "per contract" frequencies systematically underestimates the risk when the portfolio contains many incomplete contracts (new business during the year, cancellations).

### 2.1.3 When the variance exceeds the mean: the negative binomial

The Poisson distribution forces $\mathrm{Var}(N)=E[N]$. But in a real portfolio, two contracts with the same observable characteristics do not carry the same risk: one driver is careful, the other is not. This **unobserved** risk adds variability. Let us model it with a random factor $\Theta$ of mean 1: given $\Theta$, the number of claims is Poisson with mean $\mu\Theta$. If $\Theta$ follows a Gamma distribution with mean 1 and variance $\alpha$, the distribution of $N$ becomes a **negative binomial**, and we have
$$E[N]=\mu,\qquad \mathrm{Var}(N)=E[\mathrm{Var}(N\mid\Theta)]+\mathrm{Var}(E[N\mid\Theta])=\mu+\alpha\mu^2.$$

> 📐 **Poisson–Gamma = negative binomial.** Set $r=1/\alpha$; $\Theta\sim\mathrm{Gamma}(r,\text{rate } r)$. Then
> $$P(N=k)=\int_0^\infty e^{-\mu\theta}\frac{(\mu\theta)^k}{k!}\,\frac{r^r\theta^{r-1}e^{-r\theta}}{\Gamma(r)}\,d\theta=\frac{\Gamma(k+r)}{k!\,\Gamma(r)}\Bigl(\frac{r}{r+\mu}\Bigr)^{r}\Bigl(\frac{\mu}{r+\mu}\Bigr)^{k},$$
> the negative binomial distribution with parameters $r$ and $p=r/(r+\mu)$. When $\alpha\to0$ (no heterogeneity), we get the Poisson distribution back.

A numerical check is reassuring: when we simulate one million contracts with $\mu=1$ and $\alpha=0.5$, the empirical variance is 1.50, against a theoretical value of $\mu+\alpha\mu^2=1.5$.

How large is the phenomenon in our portfolio? Since the claim rate is low, the overdispersion is discreet: the variance-to-mean ratio of a contract is $1+\alpha\mu\approx1+0.4\times0.066$, or about $1.03$. A Poisson model with the explanatory variables gives a **Pearson dispersion** of 1.027; a negative binomial model estimates $\hat\alpha=0.47$ with a standard error of 0.09. The estimate is imprecise (the variance is a second-order moment), but it clearly rules out zero. The **programmed truth** is $\alpha=0.4$: the estimate is less than two standard errors away.

Why worry if the effect is so discreet? Because it is paid for in the **tails**: contracts with several claims are far more frequent than Poisson predicts.

```text
           observed  Poisson  negative binomial
0             94559  94471.3            94556.0
1              5168   5340.7             5180.0
2               265    183.1              250.9
3 or more         8      5.0               13.1
```


The table compares, among 100,000 contracts, the number of contracts with 0, 1, 2 or 3 or more claims with what each model predicts (using the means fitted contract by contract): Poisson predicts 183.1 contracts with two claims, the negative binomial 250.9, and we observe 265. For three claims or more: 5.0, 13.1 and 8 observed. The gaps are modest in absolute value but systematic: **Poisson underestimates the contracts with multiple claims**, and the negative binomial catches up with them.

> 🧪 **Excess zeros?** People sometimes think of "zero-inflated" models when there are many contracts without a claim. Here the table shows that the zeros are correctly predicted by both distributions (the mass at zero comes from the low claim rate, not from a population of "immune" contracts). A zero-inflated model would have added nothing. Keep it for the cases where the diagnosis justifies it (Volume II, section 2.6).

### 2.1.4 Severity: very asymmetric amounts

Let us move on to the amounts. The claims here are of two kinds: **property damage** (a car body) and **bodily injury** (an injured person). The table, in 2024 dollars, gives the count, the mean, the median and the maximum of each type.

```text
          count   mean  median  maximum
type                                   
bodily      576  55383   10315  2576725
property   5146   2733    2338    16694
```

Two sentences sum up the table. **For property damage**, the mean and the median are close (\$2,733 and \$2,338): the distribution is moderately asymmetric. **For bodily injury**, the mean (\$55,383) is **more than five times the median** (\$10,315): a few enormous claims pull the mean upward, up to \$2,576,725 for the largest one. In such a case, **the mean is unstable**: removing the costliest claim of a year moves it by several percent.


The **Gamma** distribution suits property damage claims well: it is positive and asymmetric, and with mean $\mu$ and shape $k$ its variance is $\mu^2/k$, hence a constant **coefficient of variation** $1/\sqrt k$. A Gamma whose mean depends on the variables is precisely the generalized linear model for severity (section 2.2). On the property damage claims, the estimated shape is $\hat k=2.34$ (coefficient of variation 0.65); the programmed shape is 2.5. The coefficient of power is 0.050 (programmed value: 0.05) and the estimated inflation reaches 4.4% per year (programmed value: 4%).

For bodily injury claims, no usual distribution holds from one end to the other: the body of the distribution looks like a lognormal, but the large amounts stretch much further than a lognormal allows. Two tools describe this behavior.

**The chart of the amounts on a logarithmic scale** shows the two populations: property damage claims concentrate between \$1,000 and \$10,000, bodily injury claims spread from a few dozen dollars to several million.

**The mean excess function** $e(u)=E[X-u\mid X>u]$ measures, for a threshold $u$, what we lose *on average beyond the threshold*. For a **light-tailed** distribution (exponential, Gamma), $e(u)$ becomes constant or decreases; for a **heavy-tailed** distribution of the Pareto type, $e(u)$ **increases with $u$**. The empirical version, computed on all claims, clearly increases: at $u=10{,}000$ dollars, a claim that exceeds this threshold exceeds it by \$88,264 on average; at $u=100{,}000$ dollars, by \$170,057.


![Left: density of the amounts (logarithmic scale) of property damage and bodily injury claims, in 2024 dollars. Right: empirical mean excess function; its growth indicates a heavy tail.](figures/ch02-severity.png)

### 2.1.5 The tail: threshold, generalized Pareto distribution and large claims

When large claims dominate, we model them separately. The **Pickands–Balkema–de Haan** theorem (Volume II, section 6.5) says that, for almost any distribution, the excesses over a high enough threshold $u$ approximately follow a **generalized Pareto distribution** (GPD):
$$P(X-u>y\mid X>u)=\Bigl(1+\xi\,\frac{y}{\sigma}\Bigr)^{-1/\xi},\qquad y>0,$$
with a **tail index** $\xi>0$ for a heavy tail. The index $\xi$ controls everything: moments of order $m$ exist only if $\xi<1/m$. With $\xi>0.5$, **the variance is infinite**; with $\xi>1$, so is the mean. The programmed severity contains a Pareto tail with exponent $\alpha=1.8$, that is $\xi=1/\alpha\approx0.56$: in theory, then, the variance of these claims is infinite. We know it here only because we programmed it ourselves.

It remains to choose **the threshold**, a classic compromise: too low, and the GPD model fits badly (bias); too high, and too few excesses are left (variance). So we fit the GPD for several thresholds and see whether $\hat\xi$ **stabilizes**.


```text
 threshold  excesses   xi     scale
     30000       167 0.47  77945.91
     50000       128 0.39  98897.00
     75000       101 0.40 107026.44
    100000        91 0.66  72867.30
    150000        48 0.40 156753.45
    200000        34 0.27 217089.33
```

![Estimated tail index of the generalized Pareto distribution by threshold, with its 95% confidence interval obtained by resampling; the dashed line gives the value of the programmed Pareto tail.](figures/ch02-gpd.png)

We read three things. First, $\hat\xi$ varies from 0.27 to 0.66 depending on the threshold: **it does not clearly stabilize**. Next, the confidence interval at \$100,000 (with only 91 excesses) goes from 0.35 to 0.93: it contains the programmed value of 0.56, but also values for which even the mean would be almost infinite. Finally, the reason for this instability is instructive: the programmed bodily injury severity is a **mixture** of a lognormal (with a moderate tail) and a Pareto tail, so low thresholds mix two behaviors. No simple distribution fits, and the tail figures are irreducibly **uncertain**.

> ⚠️ **Beware of a precise tail index.** A $\hat\xi$ with three decimals is an illusion with about a hundred observations in the tail. A pricing conclusion must not depend on the second decimal: test the sensitivity (thresholds, intervals), and stay cautious about extreme quantiles.

**Why the tail matters so much.** The 91 claims above \$100,000 are only 1.6% of the claims, but **53% of the total cost**. The ten largest alone weigh 20% of the cost, the fifty largest 43%. The cost of an auto portfolio therefore depends on a handful of claims, whose severity is hard to know.

**Capping.** The common practice is **not to let these claims add noise to the tariff**: we cap each claim at a threshold $c$ (here \$100,000), we estimate the models on the capped amounts $\min(X,c)$, and we add a **large-claims charge** common to all contracts:
$$E[X]=E[\min(X,c)]+E[(X-c)_+],\qquad\text{charge}=\frac{\text{sum of the excesses over } c}{\text{total exposure}}.$$
We spread the unpredictable part evenly (it is mostly chance) and keep the segmentation for the ordinary part. We will use this in section 2.2. Reinsurance (chapter 6) is the other answer: transferring this tail to a third party.

### 2.1.6 The collective risk model: the portfolio's annual claims cost

Let us now rebuild the total cost $S=\sum_{k=1}^N X_k$ of a portfolio. A conditioning argument gives, under the independence assumptions of section 2.1.1:
$$E[S]=E[N]\,E[X],\qquad \mathrm{Var}(S)=E[N]\,\mathrm{Var}(X)+\mathrm{Var}(N)\,E[X]^2.$$

> 📐 **Proof.** Given $N=n$, $E[S\mid N=n]=nE[X]$ and $\mathrm{Var}(S\mid N=n)=n\mathrm{Var}(X)$. So $E[S]=E\bigl[E[S\mid N]\bigr]=E[N]E[X]$ and, by the law of total variance, $\mathrm{Var}(S)=E[N]\mathrm{Var}(X)+\mathrm{Var}(N)E[X]^2$. For a Poisson number, $\mathrm{Var}(N)=E[N]$ and $\mathrm{Var}(S)=E[N]\,E[X^2]$.

The first relation is the **pure premium equality** announced above: the mean cost is the product of the mean frequency and the mean severity (proved here, used in section 2.2). The second says that **the variance of the claims cost comes from two sources**: the variability of the amounts and that of the number of claims.

**Application to the year 2024.** The 2024 exposure is 32,081 years. With the estimated rate, the expected number of claims is 2,120. For the severity, we resample the observed amounts (restated in 2024 dollars). We simulate 2,000 years: the number of claims drawn from a Poisson, the amounts drawn with replacement.


![Distribution of the portfolio's annual claims cost obtained by simulating 2,000 years (Poisson number of claims, amounts drawn from the history); the red line is the 99.5% quantile, the dashed orange line the claims cost actually observed in 2024.](figures/ch02-annual-cost.png)

The simulation gives a mean claims cost of \$17.1M and a standard deviation of \$2.43M; the closed-form formulas give \$17.0M and \$2.43M, an agreement that validates both. The **99.5% quantile** of the annual claims cost is \$23.9M, or \$6.8M above the mean (2.8 standard deviations). This is exactly the kind of figure that Solvency regulation asks for (chapter 4, section 4.2).

The claims cost actually observed in 2024 is \$13.7M (in current dollars): 1.4 standard deviations **below** the simulated mean. This is not necessarily a model error: it is a year when the tail hardly showed up. The table compares, year by year, the claims cost expected with the mean rate and the mean severity (all in 2024 dollars) and the observed one.

```text
 year  expected (million, 2024 $)  observed (million, 2024 $)
 2022                        13.9                        15.3
 2023                        15.0                        17.0
 2024                        17.0                        13.7
```

The first two years exceed the expected cost, the last one is well below it, and over the three years the gaps cancel out exactly: \$46.0M observed for \$46.0M expected. This equality validates nothing, it holds **by construction** (the mean rate and the mean severity are computed on these same three years). What the table does show is a **highly variable** annual claims cost, which the standard deviation of \$2.4M already told us.

> ⚠️ **What this simulation assumes.** Three things, all debatable: (1) the amounts are drawn from the 5,722 observed claims, so **the tail beyond the observed maximum does not exist** in the simulation (and that is precisely where the extreme quantiles live); (2) the number of claims is pure Poisson, without the overdispersion of section 2.1.3 or any correlation between contracts (a storm, an epidemic); (3) the amounts are independent of the number. The 99.5% quantile estimated here is therefore a **plausible floor**, not a figure that is reliable to the nearest dollar.

### 2.1.7 The programmed parameters, revealed at last

| Quantity | Programmed truth | Estimate |
|---|---|---|
| Mean annual frequency | about 6.5% | 6.61% |
| Variance of the heterogeneity $\alpha$ | 0.4 | 0.47 (standard error 0.09) |
| Gamma shape (property damage) | 2.5 | 2.34 |
| Effect of power on severity | 0.05 | 0.050 |
| Annual cost inflation | 4% | 4.4% |
| Bodily injury tail index | 0.56 | 0.66 at \$100,000 (from 0.35 to 0.93) |

Everything is recovered up to estimation error, **except what is fragile by nature**: the heterogeneity and the tail index. This is a lesson in method: the parameters of the core of a distribution are easy to recover with little data; those of a tail or of an unobserved variance need much more.

> ✅ **Key takeaways.**
> - The cost of a contract is $S=\sum_{k\le N}X_k$; its mean is the product of the **mean frequency** and the **mean severity**.
> - Frequency is estimated by **claims over exposure**; the denominator is never the number of contracts.
> - The Poisson distribution forces $\mathrm{Var}=\text{mean}$; unobserved heterogeneity gives a **negative binomial** ($\mathrm{Var}=\mu+\alpha\mu^2$), visible mostly in the tails.
> - Severity is asymmetric: property damage claims are described by a **Gamma**, large claims by a **generalized Pareto distribution** whose tail index is **uncertain**; we **cap** the claims and add a large-claims charge.
> - The **collective risk model** rebuilds the annual claims cost; its 99.5% quantile is the figure the regulation expects, and it is fragile.

> 📒 **Practice.** Workbook, chapter 2: applications 2.1 to 2.3 and exercises 2.1 to 2.3 (counting and exposure, negative binomial, tail and capping, collective risk model).


## 2.2 Pricing and building the tariff

Pricing means answering a question that looks simple: **how much should we charge this contract so that, on average, the mutual insurer covers its claims, its expenses and its margin?** The difficulty is that "this contract" has never existed before: we only know similar contracts, observed in the past. This section builds a tariff in three steps: a **pure premium** (the expected mean cost), the **loadings** that turn it into a price, then a **validation** on a year that the models have not seen.

### 2.2.1 The pure premium

The **pure premium** of a contract with characteristics $x$ is the expected value of its annual cost: $\pi(x)=E[S\mid x]$. Taking the result of section 2.1.6 *for a given $x$*, and assuming that frequency and amounts are independent given $x$,
$$\pi(x)=\underbrace{E[N\mid x]}_{\text{frequency}}\times\underbrace{E[X\mid x]}_{\text{mean severity}}.$$

**Worked by hand.** Two segments with equal exposure.

| Segment | Annual frequency | Mean severity (\$) | Pure premium (\$) |
|---|---|---|---|
| Young drivers | 10% | 2,500 | $0.10\times2{,}500=250$ |
| Other drivers | 5% | 2,400 | $0.05\times2{,}400=120$ |

The young segment costs more than twice as much, **almost entirely because of the frequency**; its severity is barely higher. This decomposition is precious: it says *why* a segment is expensive, and therefore which explanatory variable does what. The price of a contract is thus a **multiplicative mechanism**: we start from a base cost and multiply it by **relativities** (young: ×1.9; expensive zone: ×1.4; and so on). This is exactly the structure of a generalized linear model with a log link.

> ⚠️ **Frequency–severity independence is an assumption.** It holds fairly well for auto property damage; it holds less well when the same factors act on both (high power increases both the number and the seriousness of accidents), which we handle by putting the variables in both models. For coverages where one claim leads to others (natural catastrophes), it is plainly false.

### 2.2.2 Two generalized linear models, one tariff


**Frequency.** We fit a Poisson model with a log link and the exposure as an offset (Volume II, section 2.3), on the years 2022 and 2023:

```python
formula = ("n_claims ~ C(age_class, Treatment('40-49')) + power + C(zone, Treatment('Zone C'))"
           " + bonus_malus + C(use) + C(fuel) + vehicle_age")
freq = smf.glm(formula, tr, family=sm.families.Poisson(), offset=np.log(tr["exposure"])).fit()
```

The coefficients, once exponentiated, are **relativities**: $e^{\beta}=1.35$ for zone F, for example, would mean that, all else being equal, a zone F contract produces 35% more claims than a zone C contract (the reference). Since the truth is known, let us compare them (the interval is at 95%):


```text
                            estimate    low   high  truth
relativity                                               
zone A (ref.: zone C)          0.891  0.787  1.008  0.819
zone D                         1.096  0.993  1.210  1.083
zone E                         1.338  1.206  1.485  1.197
zone F                         1.377  1.223  1.549  1.350
age 18-24 (ref.: 40-49)        1.923  1.703  2.171  1.733
power, per level               1.058  1.039  1.078  1.041
bonus-malus, per 10 points     1.067  1.041  1.092  1.062
professional use               1.153  1.054  1.261  1.105
```

Out of 8 relativities compared, 7 have their programmed value inside the 95% confidence interval, which is about what we expect (one in twenty can fall outside by chance). The one furthest off is zone E (1.34 estimated, 1.20 programmed). But a tariff is not a collection of separate coefficients: the variables are **correlated** (young drivers have a higher bonus-malus), and the coefficients only make sense when read together.

**Severity.** Property damage and bodily injury claims do not have the same factors, so we separate them. For **property damage**, a Gamma GLM with a log link; for **bodily injury**, too few (362 over 2022–2023) and too scattered to be segmented, we use a single mean after capping at \$100,000. The **mean severity** of a contract is then the mixture
$$E[X\mid x]=(1-q)\,\mu_{\text{prop}}(x)+q\,m_{\text{bod}},$$
where $q=10.1$% is the share of bodily injury claims and $m_{\text{bod}}=29{,}686$ dollars their capped mean. To this we add the **large-claims charge** of section 2.1.5: \$234 per year of exposure, the same for everyone.

```python
prop_tr = st[st["type"] == "property"]                    # property damage claims of 2022-2023, in 2024 dollars
sev = smf.glm("adj ~ power + C(zone, Treatment('Zone C'))", prop_tr,
              family=sm.families.Gamma(sm.families.links.Log())).fit(scale="X2")
```


For power, the estimated severity coefficient is 0.050 per level (0.05 programmed), and the zone relativities of severity are, for the expensive zones, **weaker** than those of frequency: the zone acts mostly on the probability of having a claim, less on its cost.

On the 2024 contracts, the predicted annual pure premium is \$591 on average. It goes from \$446 (5th percentile) to \$855 (95th percentile), a ratio of 1.9 between the most expensive 5% of contracts and the cheapest 5%.


### 2.2.3 A single model: the Tweedie distribution

We can also model the cost per unit of exposure **directly**. The **Tweedie** distribution with parameter $p\in(1,2)$ is that of a **compound Poisson with Gamma amounts**: a mass at zero (no claim), then a continuous positive part. Its variance is $\mathrm{Var}(Y)=\phi\,\mu^{p}$, and for a Poisson frequency with Gamma amounts of shape $k$, it can be shown that $p=(k+2)/(k+1)$: the more dispersed the amounts (small shape), the closer $p$ is to 2. This is the subject of section 2.6 of Volume II. On our capped data, the coefficient of variation of the amounts corresponds to $p\approx1.87$.

```python
cost = cost_by_policy(tr, st[["policy_id"]].assign(amount=st["adj_cap"].values))      # capped cost per policy
cost["pp"] = cost["cost"] / cost["exposure"]
tw = smf.glm(formula.replace("n_claims", "pp"), cost, family=sm.families.Tweedie(var_power=1.5, link=sm.families.links.Log()),
             freq_weights=cost["exposure"]).fit()
```


The two approaches are **different models of the same object**: one decomposes (two GLMs, two readable sets of relativities), the other is direct (a single set of relativities, fewer parameters). On 2024, their pure premiums have a correlation of 0.871 and their ranking powers are equivalent (Gini indices of section 2.2.5). In practice we prefer the **decomposition**, because it lets us understand, explain to a regulator or a broker, and correct the frequency trend and the severity trend separately (section 2.2.7).

> 🧪 **Choosing $p$.** $p$ is chosen by profile likelihood or by validation. A sensitivity test on $p\in\{1.3,\,1.5,\,1.7\}$ shows that the ranking of the contracts varies very little: what counts is the **form** of the mean (the relativities), not the exact form of the variance.

### 2.2.4 From the pure tariff to the commercial tariff

The pure premium only pays for the claims. The price must also cover **fixed expenses per contract** $F$ (administration, underwriting), **expenses proportional to the price** (distribution commissions, taxes, a fraction $\tau$ of the premium) and a **margin** for risk and profit ($m$, also proportional). The commercial price $P$ satisfies
$$P=\pi+F+\tau P+mP\quad\Longrightarrow\quad P=\frac{\pi+F}{1-\tau-m}.$$
With a mean pure premium $\pi=591.4$ dollars, fixed expenses of \$45, 12% of commissions and taxes and a 4% margin, the mean price is $P=(591.4+45)/(1-0.16)\approx758$ dollars. The expected **loss ratio** is then $\pi/P\approx78$%; the rest pays for the expenses and the margin. A tariff whose loss ratio drifts upward, year after year, is a tariff in trouble, even if the result stays positive.


Here are three profiles, from the riskiest to the least risky, priced with the two models:

```text
                 profile  frequency  severity ($)  pure premium ($)  price ($)
 young, zone F, powerful      0.184        5894.0            1319.0       1625
age 45, zone C, standard      0.051        5393.0             508.0        660
  age 72, zone A, hybrid      0.046        4901.0             460.0        600
```

The young driver's price is \$1,624 and that of the 72-year-old driver in zone A \$601 (before rounding): a ratio of 2.7. This ratio comes from the **product of several relativities**: it is the subject of every commercial discussion.


**The structure of the tariff.** A commercial tariff is not the raw output of the model: we **round** (to the nearest \$5), we **smooth** the relativities so that they are monotonic and readable, we **cap** some of them (a young driver will not officially pay 1.9 times as much as a reference driver if the market will not bear it) and we **rebalance** to keep the same mean premium. Each constraint has a cost, often somewhere other than where we look for it. For example, capping the relativity of the 18-24 age class at 1.5 (it is estimated at 1.92) leaves the ranking power almost intact (the pricing Gini goes from 0.178 to 0.177), but forces us to raise all prices by 2.0% to keep the same premium income. This class is only 8% of the exposure: the other drivers **subsidize** the young ones. It is a legitimate commercial choice, but it is a **choice**, whose price can be measured, and which exposes the insurer to adverse selection (section 2.2.6): a competitor that does not cap will attract the overcharged 45-year-old drivers.

### 2.2.5 Validating a tariff out of time

A tariff is judged on contracts and a year that it **has not seen**. We estimated on 2022–2023; we look at 2024. Two tools, linked to what Volume III presented for discrimination and calibration (Volume III, sections 5.1 and 5.2).

**The ordered Lorenz curve and the pricing Gini index.** We sort the contracts from the cheapest to the most expensive according to the tariff, then plot the cumulative share of the **cost actually observed** against the cumulative share of the exposure. A tariff with no ranking power gives the diagonal (the cheapest 50% cost 50% of the total); a good tariff gives a curve below the diagonal (the cheapest 50% cost only, say, 35% of the total). The Gini index is twice the area between the diagonal and the curve: 0 for a blind tariff, larger and larger as the tariff ranks better.


![Left: ordered Lorenz curves of three tariffs on 2024 (the lower the curve, the better the tariff ranks the contracts). Right: predicted and observed capped cost by tenth of the exposure, for the full tariff.](figures/ch02-lorenz.png)

The 2024 Gini indices are 0.02 for the flat tariff, 0.10 for the under-segmented tariff (no age, no zone), 0.18 for the full tariff and 0.17 for the Tweedie. But **a Gini is a noisy statistic**, and this is the point people forget most often: a **random** tariff has a Gini of zero *on average*, with a standard deviation of 0.036 from one draw to the next on these 37,000 contracts. The difference between the full tariff and the flat tariff is 0.16 (0.19 on average over the resamples), with a 95% confidence interval from 0.08 to 0.28 (resampling the contracts): it is **real**. Between the full tariff and the Tweedie, on the other hand, the difference is smaller than the noise: a single year cannot separate them.

**Reading by tenths.** The chart on the right compares, for each tenth of the exposure, the predicted capped cost and the observed cost. The cheapest tenth is predicted at \$208 per year of exposure against \$247 observed; the most expensive at \$675 against \$653. The **ranking** is good (the observed cost grows roughly with the predicted cost). The overall **level** is well calibrated on the capped part: \$343 observed per year of exposure against \$357 predicted, a gap of 4%, within the noise of one year. The gap lies elsewhere: the part of the claims above \$100,000 cost only \$85 per year of exposure in 2024, against a planned charge of \$234. This is the same mild year as in section 2.1.6.

> ⚠️ **One year does not validate a tariff.** With a single test year, the frequency has a standard error of about 2%, and the severity of 10% to 20% because of the tail. Actuaries therefore validate over several rolling years, look at the **ranking** (Gini, tenths) more than at the **level** (which is reset every year with an overall adjustment factor), and keep a history of the gaps between expected and observed.

### 2.2.6 Adverse selection: what a tariff that is too coarse costs

Why look for a finer tariff, if the flat tariff "balances" on average? Because **the market competes with you**: if an insurer offers a finer tariff, it charges the good risks less, they move to it, and it leaves the first insurer with the bad risks and a mean premium that has become insufficient. This is **adverse selection** (the vocabulary is Akerlof's): the selection we suffer because we do not do it ourselves.

Let us simulate it on 2024. A competitor applies the **full tariff**; our mutual insurer applies either a flat tariff or the under-segmented one. **A policyholder stays with us if our price is lower than or equal to the competitor's**, and leaves otherwise (this is an extreme rule: there is no inertia and no loyalty). We set the large-claims charge at its planned level, to measure only the effect of the segmentation.


```text
                           tariff  share kept  loss ratio before  loss ratio after
                      flat tariff       0.375              0.975             1.145
under-segmented (no age, no zone)       0.398              0.980             1.164
```

With the flat tariff, the mutual insurer keeps only 38% of its exposure (the riskiest contracts, for which the competitor is more expensive than we are) and its loss ratio goes from 97% to 114%: **it loses money on the contracts it keeps, taken together**. The under-segmented tariff does no better: 40% of the exposure kept and a ratio of 116%. The mechanism is a vicious circle: prices would have to go up, which drives away more good risks, until only the bad ones are left.

> ⚠️ **The limits of the simulation.** The competitor here applies a tariff estimated *on the same data* (so it knows the same relativities: this is the least favorable case); policyholders do not compare every price; in practice, inertia and switching costs protect a large part of the portfolio. The order of magnitude is nevertheless the one found in very competitive markets (online comparison sites). The lesson remains: **a tariff coarser than the market's is not neutral.**

### 2.2.7 Inflation, fairness and limits

**The trend.** We price for the *coming* year with data from the past, so we must **project** the frequency and the severity. The cost inflation, estimated above at 4.4% per year (programmed: 4%), means that a tariff built on 2022–2023 underestimates 2025 by about 2.5 years of trend (from the middle of the observation period to the middle of 2025), or about 11% if we do not correct it. Hence the systematic restatement of the amounts and the adjustment of the tariff by a **trend factor**; for the frequency, the trend can also be read over time (here, stable around 6.6%).


**Fairness.** A pricing variable is **justified** when it explains the risk, but it can also *stand in* for a characteristic that the law forbids using or that society finds unacceptable (in several countries, variables such as sex or certain origins cannot be used in a tariff). The **zone** can thus hide a socio-economic factor; **age** is sometimes limited by law. Two principles to know. First, **removing the variable does not remove the discrimination** if other correlated variables rebuild it. Second, the difference in price must be **based on a demonstrable and proportionate difference in risk**. Volume III (section 5.4) gives the measuring tools; the decision itself belongs to the insurer, its regulator and the law. The rules vary from one country to another: this chapter does not say what is allowed, it says what must be checked.

**The limits of what we have done.** Three years of simulated data; a single portfolio; no **lapses** (a tariff changes the portfolio that pays it); no **reinsurance** (chapter 6); no **safety margin** for parameter uncertainty; a segmentation by GLM, which section 2.4 compares with boosting. A real tariff is a project of several months; this one is its framework.

> ✅ **Key takeaways.**
> - The **pure premium** is $E[N\mid x]\times E[X\mid x]$; the commercial price is $(\pi+F)/(1-\tau-m)$.
> - We model **frequency** (Poisson, exposure as an offset) and **severity** (Gamma on the capped amounts, large-claims charge) separately, or the cost directly (**Tweedie**); we prefer the decomposition, which is more readable.
> - A tariff is **validated out of time** with the ordered Lorenz curve, the pricing Gini and the reading by tenths; **a Gini alone is meaningless without its interval**.
> - A tariff that is too coarse suffers **adverse selection**: the better-segmented competitor leaves it the bad risks.
> - Capping, rounding and rebalancing have a **measurable cost**; sensitive variables and their proxies call for thinking about fairness.

> 📒 **Practice.** Workbook, chapter 2: applications 2.4 and 2.5 and exercises 2.4 to 2.6 (frequency and severity GLMs, pure premium, loadings, validation by Gini and adverse selection).


## 2.3 Claims reserving

Pricing sets the price of a risk *before* it materializes. Reserving deals with what has **already** happened but is not yet fully paid: a December accident, reported in January, settled over three years after expert reports and appeals. At the end of each financial year, the mutual insurer must record among its liabilities an estimate of these future payments, the **claims reserve** (or outstanding claims provision). It is often the largest item on its balance sheet, and the one with the greatest uncertainty.

### 2.3.1 Why reserve, and what do we reserve for?

A claim goes through several states: it occurs, it is **reported** (sometimes months later), it is assessed by a claims handler (a **case reserve**), then paid in one or several installments, sometimes after being reopened. At a given date, the claims that have occurred fall into three groups:

- claims **reported and open** (we know they exist, not their final cost);
- claims **incurred but not reported** (**IBNR**);
- claims **reported whose final cost will turn out higher or lower than the case estimate** (the "IBNER", *incurred but not enough reported*).

The reserve covers all three. It is not an accounting fact that we would simply record: it is an **estimate**. Under-reserving gives flattering results today that are paid for tomorrow (and sometimes makes insurers disappear); over-reserving ties up capital and distorts prices. Hence the importance of measuring it **with its uncertainty** (section 2.5) and of judging it **in hindsight**: the day the claims are settled, we know whether the reserve was sufficient (favorable or adverse development).

### 2.3.2 The development triangle

We group the claims by **accident year** and follow their cumulative payments year after year: the **development delay** $j$ is 0 in the accident year, 1 the following year, and so on. The data form a **triangle**: at the end of 2024, the 2015 claims have ten years of history (delays 0 to 9), those of 2024 only one (delay 0). The part of the square below the diagonal is **the future**: that is what we have to estimate.

We write $C_{i,j}$ for the **cumulative payment** of accident year $i$ at delay $j$. Here is our liability triangle (a coverage that develops slowly), in millions of dollars:


```text
        0     1     2     3     4     5     6     7     8     9
2015  5.6  14.2  22.6  29.6  35.7  40.3  43.7  45.3  46.9  47.7
2016  6.5  15.7  25.7  34.0  41.4  46.6  50.4  52.7  54.7      
2017  6.9  17.5  28.3  36.2  43.3  48.4  53.2  55.7            
2018  5.6  15.6  26.0  33.7  40.6  46.2  50.1                  
2019  7.0  18.2  29.1  37.7  45.1  51.2                        
2020  9.2  22.3  35.2  45.8  55.6                              
2021  8.1  19.9  32.7  43.2                                    
2022  8.1  20.3  32.2                                          
2023  9.7  24.2                                                
2024  9.1                                                      
```

Each row reads from left to right: for the year 2015, \$5.6M was paid in the first year, then a cumulative \$14.2M after two years, and so on up to \$47.7M. The **upper triangle** is known; the **lower triangle** is empty, and it is what makes up the reserve to be set aside.


> ⚠️ **Reading the diagonals.** A diagonal of the triangle is a **calendar year**: the lowest diagonal contains the 2024 payments, all accident years together. An event that affects all the payments of one year (an upward revision of compensation, a faster settlement process) shows up on **a diagonal**, not on a row or a column. This point will be crucial in section 2.5.

### 2.3.3 The chain ladder method

The most widespread method is the *chain ladder*. Its idea fits in one sentence: **past years show how payments accumulate from one delay to the next, and recent years will follow the same pattern.**

For each delay $j$, we measure the **development factor**: the ratio of the sum of the cumulative payments at delay $j+1$ to the sum at delay $j$, computed over the years where both are known:
$$\hat f_j=\frac{\sum_{i}C_{i,j+1}}{\sum_{i}C_{i,j}}.$$
Then we **extend** each row by multiplying its last known cumulative payment by the remaining factors: $\hat C_{i,J}=C_{i,\,I-i}\prod_{j=I-i}^{J-1}\hat f_j$. The reserve of year $i$ is the **estimated ultimate** minus the cumulative amount already paid.

> 📐 **Why this average?** Mack (1993) formulates the chain ladder with three assumptions: (1) the accident years are independent; (2) $E[C_{i,j+1}\mid C_{i,0},\dots,C_{i,j}]=f_j\,C_{i,j}$; (3) $\mathrm{Var}(C_{i,j+1}\mid\cdot)=\sigma_j^2\,C_{i,j}$. Under these assumptions, the estimator $\hat f_j$ above is the **weighted least squares** solution: it minimizes $\sum_i C_{i,j}\bigl(C_{i,j+1}/C_{i,j}-f\bigr)^2$. Differentiating, $\sum_i C_{i,j}\bigl(C_{i,j+1}/C_{i,j}-f\bigr)=\sum_i C_{i,j+1}-f\sum_iC_{i,j}=0$, hence $f=\sum_iC_{i,j+1}/\sum_iC_{i,j}$. The average is **weighted by volume**: large years count more than small ones.

**Worked by hand.** A triangle with four years, in thousands of dollars.

| Year | Delay 0 | Delay 1 | Delay 2 | Delay 3 |
|---|---|---|---|---|
| 1 | 100 | 150 | 165 | 170 |
| 2 | 110 | 168 | 185 | |
| 3 | 120 | 185 | | |
| 4 | 130 | | | |

Factors: $\hat f_0=(150+168+185)/(100+110+120)=503/330=1.524$; $\hat f_1=(165+185)/(150+168)=350/318=1.101$; $\hat f_2=170/165=1.030$. Year 4, paid 130 at delay 0, is extended to $130\times1.524\times1.101\times1.030=224.7$; its reserve is therefore $224.7-130=94.7$. Year 3 is extended from 185 to $209.8$ (reserve 24.8), year 2 from 185 to $190.6$ (reserve 5.6). The total reserve is 125.1 thousand dollars, three quarters of which comes from the last year: **recent years, which have developed little, carry almost all the uncertainty**.


Let us apply it to the liability triangle. One call is enough:

```python
f = chain_ladder_factors(C_li)              # development factors f_0, ..., f_8
Cp, ult = project(C_li, f)                  # completed triangle, ultimate of each year
```


The factors go from $\hat f_0=2.52$ (between the first and the second delay, payments are multiplied by 2.52) to $\hat f_8=1.017$ (between the ninth and the tenth, they grow by less than 2%). Their product, 8.6, says that an accident year is paid only about 12% of its ultimate at the end of its first year. The estimated ultimate of the last year is therefore 8.6 times its initial payment. The total estimated reserve is **\$230.2M**, of which 56% is for the last two accident years: compared with a total of \$423.7M paid to date, the reserve amounts to 54%.


### 2.3.4 The development tail

Our triangle stops at delay 9, but liability claims are still being settled well after ten years: a small percentage remains to be paid for **every** year, even the oldest. The chain ladder "as is" gives a **zero** reserve for the year 2015, which is wrong: the triangle simply does not contain the information about what happens after delay 9. We add a **tail factor** $f_{\text{tail}}$ that multiplies all the ultimates. It cannot be read in the data; it has to be **chosen**.

There are three ways to do so. (1) **Add nothing** ($f_{\text{tail}}=1$), valid only for a coverage that develops quickly. (2) **Extrapolate** the decay of the factors: we observe that $\hat f_j-1$ decreases roughly geometrically with $j$, we fit $\ln(\hat f_j-1)=a+bj$ on the last delays and extend it. (3) **Import** a value from an external source (a longer triangle, a market benchmark, an industry study).


Extrapolation (2) gives a tail factor of 1.029 here, with $\hat f_j-1$ multiplied by 0.61 from one delay to the next. With this factor, the reserve goes from \$230.2M (no tail) to \$249.3M. **The difference, \$19.2M, is several times larger than the statistical estimation error of the triangle** (about \$5.4M, section 2.5). A change of one percentage point in the tail factor moves the reserve by \$6.5M: this is typically where the actuary's judgment comes in, and where a "cautious" and an "optimistic" actuary differ the most.


### 2.3.5 Judging reserves in hindsight

Since the triangle is simulated, we have what reality refuses: **the actual future payments** (the full square). So we can do what every insurer does, ten years late: compare the reserve that was set aside with what was paid.


```text
        paid  CL reserve  CL reserve + tail  actually due
2015    47.7         0.0                1.4           0.7
2016    54.7         0.9                2.5           2.1
2017    55.7         3.1                4.8           4.3
2018    50.1         5.0                6.6           6.1
2019    51.2        10.0               11.8          11.8
2020    55.6        19.5               21.7          22.3
2021    43.2        27.2               29.3          26.2
2022    32.2        36.2               38.2          36.2
2023    24.2        58.6               61.0          60.3
2024     9.1        69.6               71.9          72.1
total  423.7       230.2              249.3         242.1
```

![Left: share of the ultimate already paid by delay, estimated by chain ladder and programmed. Right: reserve by accident year, with and without a tail factor, compared with the payments actually made later.](figures/ch02-reserve.png)

Three observations. **The chain ladder without a tail underestimates the reserve by 5%** (\$230.2M against \$242.1M actually paid). **With the extrapolated tail, it overestimates it** by 3% (\$249.3M), because the decay estimated on a few noisy delays is slower than the real decay. **With the right tail factor** (the one we can only know here: 1.017), we would get \$241.3M, within 0.3% of reality. The lesson is clear: **on this triangle, the chain ladder estimates the dynamics of the observed delays very well; what makes the difference is what it does not see.**


**A coverage that develops quickly.** The property triangle (claims settled almost entirely within three years) behaves quite differently. The chain ladder without a tail gives \$31.9M against \$32.3M actually paid: a gap of −1.2%. When the tail is negligible, **the method works remarkably well**, and the tail problem disappears. This is why actuaries separate their triangles by **coverage** and never mix slow and fast development.

> ⚠️ **What the chain ladder assumes.** A development pattern that is **stable** over time and independent of the level of the accident year; no change in claims handling, no sudden revision of compensation, no change in the mix of coverages. Each of these assumptions breaks in real life, and each break creates a bias that applies to the *whole* reserve. Section 2.5 gives the tools to diagnose these breaks, estimate the uncertainty, and complete the method with prior information.

> ✅ **Key takeaways.**
> - A reserve is an **estimate of future payments** for claims that have already occurred; it is measured with its uncertainty and judged in hindsight.
> - The **triangle** arranges the payments by accident year and delay; the **diagonals** are calendar years.
> - The **chain ladder** multiplies the last cumulative payment of each year by the mean **development factors** (weighted by volume); recent years carry most of the uncertainty.
> - The **tail** is not in the triangle: it has to be chosen, and it is often the largest source of error.
> - For a coverage that develops quickly, the chain ladder works very well; for a long one, everything is in the tail.

> 📒 **Practice.** Workbook, chapter 2: application 2.6 and exercises 2.7 to 2.8 (chain ladder by hand, development tail, comparison with reality).


## 2.4 ➕ Going further: pricing GLMs and credibility theory

> 🧭 **Optional section.** It opens the hood of the GLM of section 2.2 (deviance, tests, shapes of the continuous variables, regularization), presents **credibility theory**, the actuary's historical tool for balancing *own data* and *prior information*, then compares the GLM with boosting. It assumes Volume II, chapter 2 (GLMs) and Volume III, chapter 2 (boosting).

### 2.4.1 Under the hood of the GLM: deviance and tests

A count GLM describes $E[N_i]=\mu_i=e_i\exp(x_i^\top\beta)$. We fit it by maximizing the likelihood, and we compare models by their **deviance**, which measures the distance to a perfect model (one parameter per observation):
$$D=2\sum_i\Bigl[N_i\ln\frac{N_i}{\hat\mu_i}-(N_i-\hat\mu_i)\Bigr]\qquad(\text{with } 0\ln0=0).$$
It is twice the difference of the log-likelihoods, and it is **the equivalent, for a Poisson model, of the residual sum of squares**. For three contracts with $N=(0,1,0)$ and $\hat\mu=(0.10,\,0.20,\,0.05)$: $D=2\bigl[0.10+(\ln5-0.8)+0.05\bigr]=1.919$.

> 📐 **Likelihood ratio test.** If the model $M_0$ (with $p_0$ parameters) is contained in the model $M_1$ (with $p_1>p_0$), then, under $M_0$, $D_0-D_1\sim\chi^2_{p_1-p_0}$ approximately: adding variables always lowers the deviance, and the test says whether the drop exceeds what chance would give. We use it to decide whether a variable (or a block of levels) deserves its place.

Let us build the model step by step on 2022–2023:


```text
                                 parameters deviance      AIC drop in deviance  p-value
model                                                                                  
overall rate                              1  20633.5  27555.0                          
+ zone                                    6  20554.8  27486.2             78.7  1.5e-15
+ age (7 classes)                        12  20347.2  27290.6            207.6  4.5e-42
+ bonus-malus                            13  20319.4  27264.8             27.8  1.4e-07
+ power, use, fuel, vehicle age          18  20256.2  27211.6             63.2  2.6e-12
```

Each step lowers the deviance (from 20,634 to 20,256), and we can measure the contributions: the zone removes 79 (for 5 parameters), age 208 (6 parameters), the bonus-malus 28 (1 parameter), the rest 63. All these drops are much larger than what chance would give (a $\chi^2$ with 5 degrees of freedom rarely exceeds 11). **The deviance is a sum over 63,000 contracts and can only be read by comparison**: its absolute value says nothing.

> ⚠️ **The residuals of a count model are unreadable contract by contract.** With a mean of 0.06 claims per contract, deviance residuals fall into two or three separate clumps, one per number of claims. So we check the goodness of fit by **grouping** the contracts (by tenth of the tariff, by age class, by zone) and comparing observed and predicted claims in each group, as with the calibration curve of Volume III (section 5.2).

### 2.4.2 Continuous variables: classes, splines, interactions

The driver's age is continuous, but its effect is not a straight line: the risk is high before 25, then almost flat. There are three ways to code it: a **linear variable** (a single coefficient: $\ln\mu$ varies with a constant slope), **classes** (one relativity per band, as in our tariff) or a **spline** (a smooth curve with a few degrees of freedom). We decide between them on the following year, with the **out-of-time** deviance (2024):


```text
                                 parameters  AIC (2022-2023)  2024 deviance
linear age                               13          27312.4        12110.9
age in 7 classes                         18          27211.6        12054.3
age as a spline (5 d.f.)                 17          27232.0        12067.7
classes + age × use interaction          24          27218.5        12053.9
```

The **linear** variable is clearly worse (a 2024 deviance of 12,111 against 12,054 for the seven classes): the model imposes a continuous slope where the effect is a **jump** for young drivers. The **spline** does better than the linear term but not as well as the classes (12,068): here the programmed truth is a step function (under 25, over 70), which classes match better than a smooth curve. On real data, with a more gradual effect, the conclusion could be reversed; we test. Finally, the age × use **interaction** adds nothing (a drop in deviance of 5.1 for 6 parameters, $p=0.53$): **the test says not to keep it**, and the programmed truth contains none. A model without the interaction is a tariff that is more readable, more stable and easier to justify.

### 2.4.3 Regularization: when there are too many cells

Now imagine a finer tariff: one relativity per **combination** of zone × power × age class, that is more than 300 cells. Several are almost empty, and there the maximum likelihood estimator says anything at all (a cell with 8 years of exposure and one claim "has" a frequency of 12.5%). **Regularization** (Volume II, section 1.5) penalizes large coefficients. For a Poisson model, with a ridge penalty of strength $\alpha$, we minimize $D(\beta)/(2n)+\tfrac{\alpha}{2}\lVert\beta\rVert_2^2$.


```python
from sklearn.linear_model import PoissonRegressor
reg = PoissonRegressor(alpha=1e-4, max_iter=500)              # alpha = strength of the (ridge) penalty
reg.fit(X_cell_tr, y_tr, sample_weight=e_tr)                  # frequency per unit of exposure, weighted by exposure
```

```text
          2024 deviance
alpha                  
0.000001        12265.1
0.000010        12234.6
0.000100        12130.9
0.001000        12057.7
0.010000        12076.8
```

On the 378 cells, the 2024 deviance is bad when the penalty is too weak (12,265 for $\alpha=10^{-6}$: the model learns the noise of the empty cells), improves up to an optimum (12,058 for $\alpha=1.0\times10^{-3}$), then gets worse when the penalty crushes the relativities (12,077 for $\alpha=10^{-2}$, while the flat tariff is at 12,226). Like any hyperparameter, $\alpha$ is tuned **out of time** or by cross-validation with blocks of years (Volume III, section 1.5). Even at its optimum, the model with cells does no better than the GLM without cells (12,054): the fineness of a tariff pays only if it is tamed, and it does not always pay.

### 2.4.4 Credibility theory

Credibility answers a question we ask every time a segment is small: **how far should we believe a group's own experience, compared with the portfolio average?** If zone F had only 40 years of exposure and 6 claims (15%), the portfolio average of 6.6% would be more reliable than the observed 15%. Conversely, a segment with 10,000 years of exposure should be believed.

The credibility estimator is a weighted average:
$$\hat\lambda_g=Z_g\,\bar x_g+(1-Z_g)\,\mu,\qquad Z_g=\frac{w_g}{w_g+k},$$
where $\bar x_g$ is the observed frequency of group $g$, $\mu$ the overall mean, $w_g$ the exposure of the group and $k$ a constant, **the 50% credibility point**: a group with exposure $k$ has $Z=1/2$. The coefficient $Z_g$ grows from 0 to 1 with the volume.

**Worked by hand.** With $\mu=6.6$% and $k=500$ years of exposure: a group of 1,000 years at 5.0% gets $Z=1{,}000/1{,}500=0.667$, hence $0.667\times5.0+0.333\times6.6=5.5$%; a group of 50 years at 12% gets $Z=50/550=0.091$, hence $0.091\times12+0.909\times6.6=7.1$%. The first is largely believed (we remove a third of its gap to the mean), the second is pulled almost entirely back to the mean.

> 📐 **Why this form, and where does $k$ come from?** The **Bühlmann–Straub** model assumes that each group has a "true" rate $\Lambda_g$ drawn from a distribution with mean $\mu$ and variance $a$ (the **heterogeneity between groups**), and that, given $\Lambda_g$, the frequency observed over an exposure $w$ has variance $s^2/w$ on average (the **process variance**). Among all the linear estimators of $\Lambda_g$, the best in the least squares sense is the weighted average above, with $k=s^2/a$. We estimate $s^2$ by the within-group variance (between years, for the same group) and $a$ by the between-group variance corrected for the process noise. **The credibility point is the noise-to-signal ratio.**
>
> In the case of frequency, with the Poisson–Gamma distribution of section 2.1.3 (rate $\lambda\Theta$, $\Theta$ with mean 1 and variance $\alpha$), credibility is **exact**: the posterior mean of $\lambda\Theta$ given $N$ claims over an exposure $e$ is $\lambda\,(r+N)/(r+\lambda e)$ with $r=1/\alpha$, that is $Z\,(N/e)+(1-Z)\lambda$ with $Z=e/(e+k)$ and $k=1/(\alpha\lambda)$. For an individual contract, $k=1/(0.4\times0.066)\approx38$ years of exposure.

Let us apply it to a real problem: **pricing cells** zone × power × use ($6\times9\times2=108$ cells, of very unequal size). We estimate the frequency of each cell on 2022 and 2023, apply Bühlmann–Straub credibility (years as periods of the same group), then judge these estimates on **2024**, against the raw experience and against the overall mean.


![Annual frequency of each pricing cell, raw (gray) and after credibility (blue), by exposure; the orange line is the portfolio mean. The small cells, very scattered, are pulled back toward the mean.](figures/ch02-credibility.png)

The estimation gives a mean of 6.6%, a credibility point of $k\approx503$ years of exposure (much more than the 38 of an individual contract, because the cells gather hundreds of contracts whose *residual* heterogeneity is small) and a median credibility of 33% for a median cell of 242 years of exposure. On 2024, the deviance of the cell frequencies is 277 for the raw experience, 195 for the overall mean and **141 for the credibility estimator**: it beats both, because it follows the data where they are plentiful and is conservative elsewhere.

> 🧪 **Credibility and GLMs.** Both meet the same need with different tools. The **GLM** shares information between cells *through the structure* (one zone relativity and one power relativity hold for all the cells: an additive model on the logarithmic scale); **credibility** shares it *through the mean* (a cell is pulled toward the group). In practice, we combine them: the GLM gives the prior mean of each cell, and credibility doses the gap between the cell's experience and this prior. The theory of random-effects models (Volume II, section 1.7) is its modern form.

### 2.4.5 GLM or boosting?

Volume III showed how often **gradient boosting** wins on tabular data. For pricing, the question is: what is the point of a GLM, which is more rigid? Let us compare them on the frequency, with a Poisson objective, 200 shallow trees (eight leaves), validated out of time:


```text
                                    2024 deviance
flat tariff                               12226.3
GLM (age in classes)                      12054.3
boosting, 200 trees                       12072.3
boosting, monotonicity constraints        12072.7
boosting, 600 trees                       12109.9
```

The GLM gets 12,054; boosting 12,072 with 200 trees, 12,073 with monotonicity constraints on power and the bonus-malus, and 12,110 with 600 trees (it drifts: more trees mean more overfitting). **Boosting does no better than the GLM here**, and this is no accident: the programmed truth is **multiplicative and without interactions**, exactly the form of a GLM. Boosting has nothing to discover that the GLM does not already know, and it pays for its flexibility in variance.

On real data, where interactions and nonlinearities exist, boosting sometimes wins; insurers then use it in three ways. (1) **As a reference**: if boosting clearly beats the GLM, there is a structure that the GLM misses, and it is worth looking for. (2) **As a source of variables**: we spot the important interactions (with SHAP, Volume III, section 5.3) and add them to the GLM. (3) **In production**, with monotonicity constraints and explainability, when the regulator and the market accept it. What counts is not the algorithm: it is the **readability** of the tariff, the **stability** of its relativities from one year to the next, and the ability to **justify** every difference in price.

> ✅ **Key takeaways.**
> - We compare GLMs by their **deviance** and with a likelihood ratio test; the absolute value of the deviance means nothing.
> - The shape of a continuous variable (linear, classes, spline) is chosen **out of time**; an interaction is kept only if it clearly improves the deviance.
> - **Regularization** tames cells that are too fine; its strength is tuned out of time.
> - **Credibility** $Z=w/(w+k)$ weighs own experience against the mean; $k$ is the ratio of the process variance to the heterogeneity between groups. It beats both the raw experience and the overall mean on unequal cells.
> - Boosting does not beat a GLM when the true structure is multiplicative and without interactions; it is above all a yardstick, not a replacement.

> 📒 **Practice.** Workbook, chapter 2: application 2.7 and exercises 2.9 to 2.10 (deviance and test, Bühlmann–Straub credibility, GLM versus boosting).


## 2.5 ➕ Going further: chain ladder, Bornhuetter–Ferguson, Mack and bootstrap

> 🧭 **Optional section.** It extends section 2.3: we are now looking not for *a* reserve, but for **a reserve with its uncertainty**; we complete it with prior information, and we examine what makes the chain ladder fail. It assumes section 2.3.

### 2.5.1 The assumptions to check

Mack's chain ladder rests on three assumptions (section 2.3.3), of which the second, a **stable development pattern**, is the most exposed: the factors $f_j$ must be the same for all accident years and all calendar years. In reality, three kinds of events break it:

- a **change in claims handling** (the insurer settles its files faster: all the payments of a diagonal are brought forward);
- a **sudden revaluation** (a court decision or a reform increases the compensation for all the years not yet settled);
- a **change in the portfolio** (a new distribution channel, a new coverage: recent years no longer look like the old ones).

The first two affect **a diagonal** (a calendar year); the third affects **the last rows**. The diagnosis therefore consists in looking, in the residuals, for a structure along a diagonal or a row. We will do so in 2.5.5.

### 2.5.2 Cape Cod and Bornhuetter–Ferguson: adding prior information

The chain ladder has a flaw: it **extrapolates** the last observed cumulative payment of each year. For the last accident year (\$9M paid after a single delay), the reserve is $(\prod_j\hat f_j-1)$ times \$9M: everything rests on a single noisy figure, multiplied by 8.6. If the first payment of the year is exceptionally low or high, so is the reserve, in the same proportion.

The **Bornhuetter–Ferguson** (BF) method replaces this extrapolation with **prior information**: an expected loss ratio $\rho_i$ (from pricing, experience, judgment), applied to the earned premium $P_i$. The expected ultimate is $P_i\rho_i$, and we keep only the **part not yet paid**:
$$\widehat R_i^{\text{BF}}=P_i\,\rho_i\,\bigl(1-\hat p_i\bigr),\qquad \hat p_i=\frac{1}{\prod_{j\ge I-i}\hat f_j},$$
where $\hat p_i$ is the **expected share already paid** at the delay reached by year $i$. The BF reserve does not depend on the payment observed for year $i$: that payment is simply added to the reserve to give the ultimate. The chain ladder, on the other hand, estimates the ultimate by $C_{i,I-i}/\hat p_i$.

> 📐 **BF as a weighted average (credibility).** The BF ultimate is $\hat U^{\text{BF}}_i=C_i+P_i\rho_i(1-\hat p_i)$, and the CL ultimate $\hat U^{\text{CL}}_i=C_i/\hat p_i$. We deduce
> $$\hat U_i^{\text{BF}}=\hat p_i\,\hat U^{\text{CL}}_i+(1-\hat p_i)\,P_i\rho_i.$$
> **The more developed the year ($\hat p_i$ close to 1), the more BF believes the data; the younger the year ($\hat p_i$ close to 0), the more it believes the prior.** This is credibility (section 2.4.4) with the share paid as the weight. The choice of the prior ratio therefore matters mostly for recent years, the ones that carry the reserve.

The **Cape Cod** variant estimates the prior **from the data** instead of fixing it: $\hat\rho=\sum_iC_i\big/\sum_iP_i\hat p_i$ (the mean loss ratio, brought to ultimate), then applies BF.


Let us take a **planning** prior of 80% for both coverages, a value that is reasonable *a priori* but has never been checked against actual results. The ratios actually programmed are, on average, 92% for liability (the inflation of compensation pulls it above the pricing assumption) and 61% for property. Cape Cod finds them: 92% and 61%.

The result, compared with the actual payments:

- **Liability** (actual reserve: \$242.1M): BF with the 80% prior gives \$207.4M (−14%), Cape Cod \$238.3M (−2%). The prior, which is too low, **drags BF down**, especially on recent years: for 2024, BF gives \$60.6M against \$71.9M for the chain ladder (and \$72.1M actually paid).
- **Property** (actual reserve: \$32.3M): BF with 80% gives \$41.6M (+29%), because the prior is **too high** here; Cape Cod, which learns the ratio from the data, gives \$32.0M (−1.0%).

**So BF is not "better" than the chain ladder: it is better when the prior is good and the data are noisy, worse when the prior is wrong.** Its advantage is that it is **stable**: a drift in the first payment does not carry the reserve away with it. Cape Cod keeps this stability while getting rid of the risk of a badly chosen prior, at the cost of an assumption (the same ratio for all years, which is not strictly true here because of inflation).

### 2.5.3 Mack's prediction error

A reserve is the **mean** of a distribution; its uncertainty is what the **mean squared error of prediction** (MSEP) measures, and the square root of the MSEP is the standard error of the reserve. Under his assumptions, Mack (1993) obtained an explicit formula for the MSEP of the ultimate of an accident year $i$ that has reached delay $d_i$:
$$\widehat{\mathrm{MSEP}}(\hat U_i)=\hat U_i^{\,2}\sum_{k=d_i}^{J-1}\frac{\hat\sigma_k^2}{\hat f_k^{\,2}}\Bigl(\frac{1}{\hat C_{i,k}}+\frac{1}{\sum_{j}C_{j,k}}\Bigr),$$
$$\hat\sigma_k^2=\frac{1}{n_k-1}\sum_jC_{j,k}\Bigl(\frac{C_{j,k+1}}{C_{j,k}}-\hat f_k\Bigr)^2,$$
where $n_k$ is the number of years available at delay $k$ and the sums over $j$ run over the years used to estimate $\hat f_k$. Two terms, two sources of uncertainty: $1/\hat C_{i,k}$ is the **process variance** (the pure chance of the future payments, stronger when the amount is small) and $1/\sum_jC_{j,k}$ the **estimation variance** (the factors are estimated with limited precision). For the **total** of all years, we must add the covariances between years, which exist because **the same estimated factors** are used for all the rows.


```text
       reserve  standard error  coefficient of variation
2017     3.063           0.203                     0.066
2018     5.022           0.372                     0.074
2019    10.042           0.587                     0.058
2020    19.522           0.824                     0.042
2021    27.200           0.972                     0.036
2022    36.233           1.256                     0.035
2023    58.579           2.103                     0.036
2024    69.589           3.554                     0.051
total  230.159           5.359                     0.023
```

(Amounts in millions of dollars. The years 2015 and 2016, whose reserve is almost zero, are left out of the table.) For liability, the standard error of the total reserve is **\$5.4M**, or 2.3% of the reserve: a reassuring figure. By year, the coefficient of variation goes from 3% to 7% (years 2017 to 2024); the last year alone has a standard error of \$3.6M. For the coverage that develops quickly, the standard error is \$1.3M for a reserve of \$31.9M (4%).

Now for the comparison with reality, which gives this figure its proper meaning: the actual reserve exceeds that of the chain ladder without a tail by **2.2 Mack standard errors**. In other words, **the error actually made is well beyond what the stated standard error suggests**, because Mack's formula covers only the randomness of the payments and the estimation of the factors **under the assumption that the observed pattern continues**: it covers neither the tail nor breaks in the pattern. With the extrapolated tail, the gap falls to 1.3 standard errors.

> ⚠️ **Mack's error is a floor.** It measures the *statistical uncertainty conditional on the model*. The **model** uncertainty (tail, break in the pattern, choice of method) is generally much larger. Risk departments take it into account by widening these intervals or by comparing several methods (section 2.5.6).

### 2.5.4 The "overdispersed Poisson" bootstrap

Mack gives a standard deviation, not a distribution. To obtain **all the quantiles** (the 75th percentile for a prudent reserve, the 99.5th for the regulation, chapter 4), we simulate. The **England and Verrall bootstrap** rests on the fact that the chain ladder is exactly the estimation of an overdispersed Poisson (ODP) model for the **incremental** payments: $E[Y_{ij}]=\exp(a_i+b_j)=\mu_{ij}$, $\mathrm{Var}(Y_{ij})=\phi\,\mu_{ij}$. The Poisson GLM with a row effect and a column effect gives the same reserve as the chain ladder.

The algorithm has five steps: (1) fit the GLM on the observed triangle and get the $\hat\mu_{ij}$; (2) compute the **Pearson residuals** $r_{ij}=(y_{ij}-\hat\mu_{ij})/\sqrt{\hat\mu_{ij}}$, corrected for the number of parameters; (3) **resample** these residuals with replacement and deduce a pseudo-observed triangle $y^*_{ij}=\hat\mu_{ij}+r^*_{ij}\sqrt{\hat\mu_{ij}}$; (4) **refit** the model on $y^*$ (estimation uncertainty); (5) **simulate** the future payments from an overdispersed Poisson distribution with mean $\hat\mu^*_{ij}$ (process uncertainty), and add them up. We repeat 1,000 times.


![Distribution of the total liability reserve obtained with the overdispersed Poisson bootstrap (1,000 simulations); black line: chain ladder reserve; red line: 99.5% quantile; dashed orange line: reserve actually paid later.](figures/ch02-bootstrap.png)

The central reserve of the ODP model is \$230.2M, **identical to that of the chain ladder** (a gap of 0.000%), which confirms the equivalence announced above. The standard deviation of the simulated distribution is \$5.6M (against \$5.4M for Mack: the two methods measure the same thing and agree). The estimated dispersion is $\hat\phi\approx17{,}906$ dollars (the program had set it at \$20,000). The quantiles are: median \$230.4M, 75th percentile \$234.1M, 95th \$239.4M, 99.5th \$245.3M. The **reserve actually paid** (\$242.1M) sits at the 98th percentile of this distribution: it is within the range, but far from the center, which is consistent with what we know (the tail is not in the triangle).


> 🧪 **What are the quantiles of a reserve for?** Three things: (1) setting a **prudent** reserve (at the 75th percentile, for example); (2) measuring the **reserving risk** that Solvency II requires insurers to cover with capital (the difference between the 99.5th percentile and the mean, chapter 4, section 4.2); (3) comparing coverages or methods. A well-made bootstrap on a ten-year triangle remains a **rough** tool: a single pattern of residuals, years assumed independent, a fixed tail.

### 2.5.5 When the calendar assumption fails: the "shock" triangle

The third triangle was made with a **shock of +12%** on all the payments of calendar year 2022 (an entire diagonal), on top of the usual inflation. This is exactly the type of event that violates Mack's assumption. How can we detect it?

**Residuals by calendar year.** We fit the ODP model, compute the Pearson residuals of each cell, and arrange them **by diagonal**. If the pattern is stable, the residuals of a diagonal have no reason to share the same sign.


![Pearson residuals of the ODP model, cell by cell, for the stable triangle (left) and for the triangle with a calendar shock (right); red: payment above the model, blue: below. The shock diagonal (calendar year 2022, marked with black dots) appears as a reddish band.](figures/ch02-residuals.png)

On the stable triangle, the mean residual of a diagonal does not exceed 0.73 in absolute value; on the "shock" triangle, the 2022 diagonal has a mean residual of **1.41**, and no other exceeds 0.60. **The shock can be seen in one picture, well before it shows in the reserve.** Second symptom: Mack's error for the total goes from \$5.4M (stable triangle) to \$8.2M (shock triangle): the model perceives a disorder in the factors without locating it.

**And the reserve?** Without a tail, the chain ladder gives \$242.2M against \$243.5M actually paid: almost right. This is a **compensation** effect: the 2022 shock inflated the factors and the cumulative payments, which pushes the reserve up, while the missing tail pulls it down; the two effects almost cancel out. The proof that the method is not what is good here: as soon as we add the extrapolated tail, which amplifies the inflated factors, the reserve rises to \$262.6M, 8% too much (against 3% on the stable triangle). And, year by year, the gaps reach 26%. A compensation of this kind is **luck**, not a property of the method.

To see the damage when the luck runs out, let us move the shock to **the last diagonal** of the stable triangle (the payments of the current year are increased by 12%, and nothing happens afterwards):


The chain ladder reserve goes to \$280.0M, 16% **more** than the reserve actually paid: the model took a calendar accident for a trend and spread it over the whole reserve. Corrected for the shock (if we know about it and deflate the diagonal), it comes back to \$249.3M (a gap of 3%). **What is at stake is not the method but knowledge of the portfolio**: knowing that a diagonal is abnormal is worth more than any amount of sophistication. The remedies all belong to the same family: excluding or deflating the doubtful diagonal in the factors, adding a **calendar effect** to the GLM (and accepting that it must be extended), or changing method (BF, which is less sensitive because it relies less on the last cumulative payment).

### 2.5.6 Comparing the methods with the actual payments

Let us sum up what each method gives, for the three triangles, with the gap to the reserve actually paid (in %):


```text
                                     liability     property         shock
method ($ million)                                                       
CL without tail                    230.2 (-5%)   31.9 (-1%)   242.2 (-1%)
CL with tail                       249.3 (+3%)   31.9 (-1%)   262.6 (+8%)
Bornhuetter-Ferguson              207.4 (-14%)  41.6 (+29%)  212.2 (-13%)
Cape Cod                           238.3 (-2%)   32.0 (-1%)   249.3 (+2%)
ODP bootstrap median (liability)   230.4 (-5%)                           
reserve actually paid                    242.1         32.3         243.5
```

Three lessons. **Cape Cod is the most consistent here** (gaps of −2%, −1% and +2%): its assumption (the same loss ratio for all years) is almost true in these data, and although it uses the same extrapolated tail as the chain ladder, it does not simply multiply the last cumulative payment of each year; in a portfolio whose ratio changes from one year to the next, it would lose this advantage. **The chain ladder** is excellent when the tail is short (property: −1%) and depends entirely on the tail when it is not: from −5% without a tail to +3% with the extrapolated tail for liability, and +8% on the shock triangle. **BF with a wrong prior is the worst of the methods** (−14%, +29% and −13%): it is stable, but it is stable around the wrong figure.

The practical conclusion is not "use Cape Cod": it is that **the largest gaps come from the assumptions (tail, prior, stability of the calendar), not from the estimators**. Hence the discipline: apply **several methods**, explain their differences, look at the residuals, then set the reserve with documented judgment. This is what actuaries call a *best estimate*, and it is also what Solvency II asks for (chapter 4, section 4.2).

> ✅ **Key takeaways.**
> - **BF** replaces the extrapolation of the last cumulative payment with a prior; it is an average of the chain ladder and the prior, weighted by the share paid. A wrong prior gives a wrong reserve; **Cape Cod** learns the prior from the data.
> - **Mack's** formula gives the prediction error of the chain ladder (process + estimation); it is a **floor**: it ignores the tail and breaks in the pattern.
> - The **ODP bootstrap** gives back the chain ladder reserve and its full **distribution**; its quantiles serve prudence and capital.
> - A **calendar shock** (diagonal) shows up in the residuals by diagonal; it can cancel out in the total and be paid for elsewhere. Knowledge of the portfolio comes before the method.
> - Good practice is to compare several methods and explain their differences, not to choose a single one.

> 📒 **Practice.** Workbook, chapter 2: application 2.8 and exercises 2.11 to 2.13 (Bornhuetter–Ferguson, Mack's error, bootstrap, diagnosis of a calendar shock).


## 2.6 ➕ Going further: health insurance

> 🧭 **Optional section.** Health insurance reuses the pricing toolbox (GLM, Gamma/Tweedie, out-of-time validation), but it raises problems of another kind: the cost is **continuous and almost always positive** (we all use some health care), it is **concentrated** on a minority of sick people, and **the choice of the coverage level depends on the health of the member**. The data are those of `health_members.csv` (simulated).

### 2.6.1 What does health care cost?

The file has 39,112 *member-year* rows (2022 to 2024) for 15,884 different people, that is 35,792 years of exposure. The mean annual cost is \$1,412 per year of exposure. It is made up of four items.


```text
consultations    22%
hospital         59%
pharmacy         11%
dental            8%
```

**Hospital care** accounts for 59% of the cost, consultations 22%, pharmacy 11%, dental care 8%. Above all, the cost is **highly concentrated**: the costliest 5% of member-years represent 46% of the total cost, the costliest 10% represent 62%, and the costliest 1% alone 17%. This concentration is less extreme than that of auto claims (section 2.1.5), but it dominates risk management: **the cost of a health portfolio is decided by a few sick people**.

![Left: concentration curve of the cost (the further it is from the diagonal, the more the cost is concentrated on few members). Right: annual cost per year of exposure by age band, with and without a chronic condition; the points with a chronic condition at the extreme ages rest on few members.](figures/ch02-health.png)

Two factors dominate. **Age**: from \$904 for ages 18 to 29 to \$2,280 for ages 75 and over. And a **chronic condition** (a long-term illness): it affects 17% of the rows and multiplies the cost by about 3.5. Unlike in auto insurance, **the share of members without any cost is almost zero** (0.003% of the rows): everyone uses at least some pharmacy products. "Zero-inflated" or "two-part" models (the probability of having a cost, then the amount) are therefore of no use here.

### 2.6.2 Modeling the annual cost

Since the cost per year of exposure is positive and asymmetric, we model it with a **Gamma GLM with a log link**, weighted by the exposure (a row covering three months weighs a quarter of a one-year row). We compare four tariffs, from the simplest to the finest, on 2022–2023 for estimation and on 2024 for judgment:

```python
tr_h = health[health["year"] <= 2023]
model = smf.glm("cpe ~ age + I(age ** 2) + chronic + C(level) + C(sex)", tr_h,
                family=sm.families.Gamma(sm.families.links.Log()), freq_weights=tr_h["exposure"]).fit()
```


```text
                             2024 Gini  predicted / observed
tariff                                                      
flat                            -0.002                 0.974
age                              0.143                 0.997
age + chronic                    0.304                 0.998
age + chronic + level + sex      0.321                 0.999
```

The Gini index goes from about 0 for the flat tariff to 0.14 with age alone, 0.30 when we add the chronic condition and 0.32 with the coverage level and sex (noise of a random tariff: 0.011). The **chronic condition** brings the largest gain: it is information that the insurer knows (from declarations and past reimbursements) and that separates the costs sharply. The coverage level still adds something, but for a reason that is not at all the one people think of: this is the subject of the next section. The full tariff is calibrated at 100% of the cost observed in 2024 (predicted over observed).

### 2.6.3 Adverse selection and moral hazard

Let us look at the cost by coverage level (basic, comfort, premium):


```text
         cost per year of exposure  chronic share (%)  mean age
level                                                          
basic                       1052.0                9.5      44.4
comfort                     1423.0               17.3      45.0
premium                     2246.0               35.9      46.2
```

The "premium" level costs 2.1 times as much as the "basic" level (1.35 times for "comfort"). It would be wrong to see this as the consequence of better coverage alone. Two very different mechanisms are mixed together here:

- **adverse selection**: sick people choose the best coverage more often (the share of members with a chronic condition goes from 10% in basic to 36% in premium); the mean age, on the other hand, is almost the same (44.4 and 46.2 years);
- **moral hazard**: more generous coverage **changes behavior** (people see the doctor more often, they use dental care).

To separate them, we fit a model on age, the chronic condition and sex: the adjusted "level" effect is then **1.48** for premium (95% interval from 1.38 to 1.59) and 1.18 for comfort. The decomposition is multiplicative: the ratio of 2.20 (close to the raw ratio, but computed with the fitted values of the model) equals 1.48 of **selection** (what they would cost with the "basic" behavior, relative to the cost of the basic members) times 1.48 of **moral hazard**. The two effects carry equal weight.

> ⚠️ **Why this is a pricing problem.** If we price the difference between levels on the raw ratio (2.1), we charge the member for a difference in behavior that is in reality, for half of it, a difference in health: the price of the premium level becomes prohibitive for those who have no chronic condition, who then leave that level, which raises the mean cost of those who remain even further. This is the classic **adverse selection spiral**. The insurer must price the level on the **actual composition** of its members (and monitor it), and protect itself with waiting periods, medical underwriting or an openly accepted **pooling** of risks.

### 2.6.4 Morbidity table and risk pooling

A **morbidity table** gives, by age, the frequency and the mean cost of health events. Here we read it by age band: the number of hospital stays per 1,000 years of exposure, the mean cost of a stay, the annual number of consultations and the annual cost.


```text
       stays / 1000 years  mean cost of a stay ($)  consultations / year  annual cost ($)  exposure (years)
band                                                                                                       
0-17                 84.0                   5775.4                   4.1            852.9            1036.3
18-29                98.7                   4692.9                   5.2            904.5            6098.4
30-44               142.3                   4944.1                   6.5           1227.7           12162.4
45-59               195.3                   5080.9                   8.2           1617.9            9356.8
60-74               218.7                   5010.1                   9.8           1805.7            4659.3
75+                 278.4                   5100.5                  11.8           2280.5            2478.7
```

Three regularities. Hospital stays increase with age: from 84 per 1,000 years of exposure for ages 0 to 17 to 278 for ages 75 and over. So do consultations (from 4.1 to 11.8 per year). By contrast, **the mean cost of a stay varies little and without a clear trend** (\$4,693 to \$5,775 depending on the age band): it is the *frequency*, not the severity, that increases with age. We find again the frequency × severity decomposition of section 2.2.

**Pool the risk, or price by age?** A mutual insurer can apply a **single premium** (pooling) or a premium by age. With a single premium equal to the mean cost (\$1,412), members under 30 (who represent 20% of the exposure) pay 57% **more** than their cost (\$897 per year), and subsidize the others. This is a choice of solidarity, and it has a price: if 30% of the under-30s leave (because a competitor offers them a lower price), the break-even premium of those who remain rises to \$1,445, or **2.3% more**, which encourages other good risks to leave in turn. Solidarity is sustainable only if it is **regulated** (compulsory insurance, pricing rules common to the whole market) or compensated (risk adjustment between insurers).

### 2.6.5 Medical inflation, large risks and risk adjustment

**Trend.** Health costs grow with prices, but also with how often people use care. A model that controls for age, chronic condition, level and sex, and adds the year, estimates the annual trend of the cost per unit of exposure.


The estimate is 2.0% per year (95% interval from −1.0% to 5.2%). The programmed truth is an inflation of 3% on the unit cost of consultations and hospital stays, and zero on the other items: the overall result therefore naturally sits a little below 3%. **A trend must be projected to the year being priced**: without an adjustment, a tariff built on past years is late from the start.

**Large risks.** The 899 rows with an annual cost above \$10,000 are only 2.3% of the rows, but 30% of the cost. As in auto insurance (section 2.1.5), we treat them separately: we **cap** the individual cost in the tariff and share the cost beyond the cap (a **pooling of large risks** between insurers, or reinsurance: chapter 6).

**Risk adjustment.** When several insurers share the same compulsory market with a common premium, the one that attracts the sick is penalized. This is corrected by a **risk adjustment**: each insurer pays or receives a compensation that depends on the profile of its members (age, sex, chronic condition), computed from a cost model like that of section 2.6.2. It is the most direct application of what we have done, with a political stake: what is compensated (age, chronic condition) and what is not (behavior) is decided by law.

> ✅ **Key takeaways.**
> - Health cost is **almost always positive** (a Gamma GLM is suitable, no zero-inflated model needed) and **highly concentrated** on a few members.
> - The dominant factors are **age** and a **chronic condition**; the cost of a stay varies little with age, it is the **frequency** that grows.
> - The raw effect of the coverage level mixes **adverse selection** and **moral hazard**; an adjusted model lets us separate them (here, in equal parts).
> - A **single** premium subsidizes older members at the expense of the young; if the young leave, the break-even premium of those who remain rises (adverse selection spiral): solidarity needs a framework.
> - Large risks are capped and pooled; **risk adjustment** compensates for differences in profile between insurers.

> 📒 **Practice.** Workbook, chapter 2: application 2.9 and exercise 2.14 (health cost, adverse selection and moral hazard, morbidity table).


## Chapter 2 summary

You can now:

- **decompose** the cost of a contract into a frequency and a severity, estimate a frequency **on the exposure** (and not on the number of contracts), recognize **overdispersion** and model it with a negative binomial (Poisson–Gamma);
- **describe** asymmetric amounts (Gamma for the body, generalized Pareto for the tail), measure the weight of large claims, **cap** them and pool their cost, and rebuild the **annual claims cost** of a portfolio with the collective risk model;
- **build a tariff**: pure premium $=E[N\mid x]\,E[X\mid x]$ with two GLMs (or one Tweedie), loadings $(\pi+F)/(1-\tau-m)$, readable relativities, then **validate it out of time** (ordered Lorenz curve, Gini and its interval, reading by tenths) and measure the price of a tariff that is too coarse (**adverse selection**);
- **set reserves** with a triangle and the *chain ladder*, choose a **tail**, and **judge** a reserve **in hindsight** against the actual payments;
- (optional) read the **deviance** and the tests of a GLM, choose the shape of the variables, **regularize**, balance experience and prior with Bühlmann–Straub **credibility**, compare a GLM with boosting;
- (optional) estimate a reserve **with its uncertainty** (Bornhuetter–Ferguson, Cape Cod, Mack, ODP bootstrap), diagnose a **calendar shock** with the residuals by diagonal;
- (optional) analyze a **health** portfolio: concentration of costs, adverse selection and moral hazard, morbidity table, risk pooling.

The following table sums up **what we measured**, with the programmed truth when we know it:

| Question | Measured result | Truth or reference |
|---|---|---|
| Annual frequency (auto) | 6.61% | about 6.5% |
| Heterogeneity $\alpha$ (negative binomial) | 0.47 ± 0.09 | 0.4 |
| Share of the cost due to claims > \$100,000 | 53% for 1.6% of the claims | programmed Pareto tail |
| 99.5% quantile of the annual claims cost | \$23.9M (mean \$17.1M) | plausible floor |
| Gini of the full tariff, 2024 | 0.18 (flat: 0.02) | noise of a random tariff: ± 0.04 |
| Loss ratio of a flat tariff after adverse selection | 114% | 97% before |
| Liability reserve by chain ladder, without tail | \$230.2M | actual: \$242.1M |
| Liability reserve by chain ladder, with extrapolated tail | \$249.3M | actual: \$242.1M |
| Mack's error on the total reserve (liability) | \$5.4M | the actual error is much larger |
| Property reserve (quick development) | \$31.9M | actual: \$32.3M |
| "Premium" level against "basic" (health) | raw ×2.1, adjusted ×1.48 | selection and moral hazard in equal parts |

Three ideas reach beyond this chapter. **First, the quality of an insurance model is decided in the tails and the assumptions**, not in the likelihood: the annual claims cost depends on a few claims, the reserve on the tail of the triangle. **Second, a risk figure always comes with its uncertainty and an out-of-time validation**: a Gini without an interval, a reserve without a prediction error, a 99.5% quantile without a word about its fragility are not results. **Finally, a tariff and a reserve are decisions**: they commit money, create subsidies between policyholders, expose the insurer to adverse selection, and their "right" value is known only years later.

> 📒 **Practice.** Workbook, chapter 2: applications 2.1 to 2.9 (counting and exposure, negative binomial, Pareto tail, collective risk model, frequency and severity GLMs, validation and adverse selection, chain ladder, Bornhuetter–Ferguson/Mack/bootstrap, health) and exercises 2.1 to 2.14.

Chapter 3 takes up the **annual claims cost** and its tails from another angle: that of **risk measures** (value at risk, expected loss beyond the threshold) and **stress tests**, which serve a bank just as well as a mutual insurer.


---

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


A first look is enough to see what is at stake: the standard deviation of the portfolio's daily loss is \$0.57M in the calm regime and \$1.56M in the stress regime, 2.7 times more, although stress days are only 7.0% of the 4,000 days observed. Almost all the difficulty of the chapter lies in this asymmetry: **the tail of the distribution is made by a minority of days that do not look like the others**.


## 3.1 VaR and expected shortfall

This section answers a question that looks simple: *how much can we lose?* It will show that there is not **one** figure but a family of figures, each with a precise definition, assumptions and an uncertainty. We start from the loss of a portfolio, summarize it with the **value at risk** (VaR) and the **expected shortfall** (ES), compute these two measures in four different ways, then prove that the VaR has a fundamental flaw that the ES does not have.

### 3.1.1 From the position to the loss

Market or portfolio risk is measured on a **loss**: the change in value, with its sign reversed so that a loss is positive. If the value of the portfolio is $V$ and its return over the period is $R$, the loss is $L=-V\,R$. A portfolio of $n$ assets with weights $w_1,\dots,w_n$ (positive, summing to 1) has the return $R=\sum_i w_iR_i$: **the loss of the portfolio is a linear combination of the losses of the assets**, which will give us a simple formula for its variance later on.

Our example portfolio is worth \$100M and is split as follows.

| Asset | Weight | Amount |
|---|---|---|
| Equities A | 35% | \$35M |
| Equities B | 15% | \$15M |
| Bonds | 30% | \$30M |
| Listed real estate | 10% | \$10M |
| Commodities | 10% | \$10M |

Over the 4,000 days observed, the mean daily loss is −0.016 million dollars (on average, the portfolio made money), its standard deviation is \$0.69M, the worst day cost \$5.98M and the best one earned \$10.45M. The excess *kurtosis* is 20.3, whereas it would be zero for a normal distribution: extreme days are **far more frequent** than a bell curve with the same standard deviation would predict. (The largest move observed is in fact a *gain*; it pulls the kurtosis up, but the VaR only looks at the loss side, where the tail is heavy too, as we are about to see.)


Let us count the days when the loss exceeds the mean by more than three standard deviations: there are 40 of them in our data, against 5.4 expected if the distribution were normal. This is our starting point: we are going to look for numbers that summarize **those** days well.

### 3.1.2 Value at risk: a quantile of the loss

> 📐 **Definition.** Let $L$ be the loss over a given horizon and $\alpha\in(0,1)$ a confidence level (95%, 99%…). The **value at risk** at level $\alpha$ is
> $$\mathrm{VaR}_\alpha(L)=\inf\{x:\ P(L\le x)\ge\alpha\},$$
> that is, the **quantile** of order $\alpha$ of the loss: the loss exceeds it only with probability $1-\alpha$.

So a VaR only has meaning when it comes with **three details**: the level $\alpha$, the **horizon** (one day, ten days, one year) and the **sign convention** (here: a loss is positive). "One-day VaR at 99% of \$2M" means: *on 99 days out of 100, the loss of the day does not exceed \$2M*. It means **neither** "the maximum loss" **nor** "what we lose on bad days": the days when the VaR is exceeded may cost barely more, or three times more, and the VaR will never know.

Here is an example by hand, on ten fictional daily losses (in \$ million), sorted from smallest to largest: $-0.7$; $-0.4$; $-0.1$; $0.2$; $0.3$; $0.5$; $0.9$; $1.4$; $2.6$; $4.1$. For $\alpha=90\%$ and ten observations, the smallest $x$ such that at least 90% of the losses are less than or equal to $x$ is the **ninth** value: the VaR at 90% is \$2.6M. For $\alpha=80\%$, it is the eighth: \$1.4M. Remember the rule: with $n$ observations, the empirical VaR is the value of rank $\lceil\alpha n\rceil$.


On our 4,000 days, the historical VaR takes one line. The option `method="inverted_cdf"` gives exactly the definition above.

```python
levels = [0.95, 0.99, 0.999]
print(dict(zip(levels, np.quantile(L, levels, method="inverted_cdf").round(2).tolist())))
```
<!--output-->
```text
{0.95: 0.92, 0.99: 2.04, 0.999: 3.87}
```


So the \$100M portfolio lost more than \$0.92M one day in twenty, more than \$2.04M one day in a hundred and more than \$3.87M one day in a thousand. These three numbers are **measurements**: they depend on the observation period, on the portfolio and on the level chosen.

> 🧭 **In practice.** The confidence level is a convention, not a law of nature: regulatory frameworks use high levels (99%, 99.9%) because they aim at survival, whereas internal management often uses 95% to follow day-to-day risk. The higher the level, **the fewer observations there are to estimate it**: at 99.9% on 4,000 days, there are only four (section 3.1.9).

> 📒 **Practice.** Workbook, chapter 3: exercise 3.1.

### 3.1.3 The normal VaR in closed form

If we assume that the loss follows a normal distribution $\mathcal N(\mu,\sigma^2)$, the VaR can be written without any simulation.

> 📐 **Proof.** $P(L\le x)=\Phi\!\left(\dfrac{x-\mu}{\sigma}\right)$, where $\Phi$ is the cumulative distribution function of the standard normal distribution. It is greater than or equal to $\alpha$ if and only if $\dfrac{x-\mu}{\sigma}\ge z_\alpha:=\Phi^{-1}(\alpha)$. The smallest value of $x$ is therefore
> $$\boxed{\mathrm{VaR}_\alpha=\mu+\sigma\,z_\alpha}.$$
> The useful quantiles are $z_{95\%}\approx1.645$, $z_{99\%}\approx2.326$ and $z_{99.9\%}\approx3.090$.

For a portfolio, with $\mu_i$ now denoting the mean loss of asset $i$ per dollar invested, $\mu=V\sum_iw_i\mu_i$ and the variance is that of a linear combination: $\sigma^2=V^2\,w^\top\Sigma w$, where $\Sigma$ is the covariance matrix of the returns. This is the **variance-covariance method**, historically the first one used on trading floors because all it asks for is an $n\times n$ matrix. It also brings out the diversification effect: $\sigma\le V\sum_iw_i\sigma_i$, with equality if and only if all the assets are perfectly correlated.

Let us apply it to our portfolio with the observed mean and standard deviation (−0.016 and 0.69 million dollars). At 95%, we find \$1.12M (historical: 0.92); at 99%, \$1.59M (historical: 2.04); at 99.9%, \$2.12M (historical: 3.87).


The verdict is clear, and central to the whole chapter: **at 95%, the normal distribution is a little cautious; at 99%, it clearly underestimates the historical VaR; and at 99.9%, it cuts it almost in half.** A bell curve fitted to the standard deviation does not see that our portfolio has heavy tails: the standard deviation is mostly made by ordinary days, whereas the VaR at 99.9% looks only at exceptional ones.

> 📒 **Practice.** Workbook, chapter 3: exercise 3.2, application 3.1.

### 3.1.4 Historical VaR and VaR by simulation

The **historical VaR** invents no distribution: it takes the last $N$ observed market moves, applies them to today's portfolio and reads the empirical quantile, as we did above. Its strengths: no assumption about shape, and the real correlations and tails are preserved. Its weaknesses: it only knows the past (a type of crisis never seen before is not in it), and it depends on the **choice of the window**. On our data, the VaR at 99% computed on the last 250 days is \$2.04M, on the last 500 days \$2.23M, on the last 1,000 days \$1.84M and on all 4,000 days \$2.04M. A short window reacts quickly but forgets crises; a long window remembers but reacts late.

It also has a quieter flaw, the **ghost effect**: when an extreme day leaves the window, the VaR drops all at once although the risk has not changed. On a rolling window of 500 days, the VaR at 99% has fallen by as much as \$0.52M from one day to the next while the portfolio was unchanged.


**VaR by Monte Carlo simulation** chooses a model, draws many scenarios of returns from that model, revalues the portfolio in each of them and reads the quantile. Its advantage is that it adapts to nonlinear portfolios (options, complex products) that the covariance matrix cannot handle. But its result is **never better than the model**: with a multivariate normal distribution that has the same means and covariances, our 200,000 scenarios give back the VaR at 99% of the closed-form formula, \$1.59M; with a multivariate Student distribution with 4 degrees of freedom and the same covariance matrix, we get \$1.81M. The gap between the two does not come from the simulation, it comes from the **choice of the distribution**.


> 💡 **Intuition.** The three methods do not compete, they complete each other: the closed-form formula is fast and readable, the historical method is honest about what happened, the simulation is flexible. A risk manager compares them: a large gap between them is a piece of **information** (the tail is not normal, or the window is too short), not an error to correct.

> 📒 **Practice.** Workbook, chapter 3: application 3.3.

### 3.1.5 When volatility changes: EWMA and GARCH

So far we have assumed that the standard deviation was constant. Yet what we observed at the start of the chapter showed the opposite: bad days come **in clusters**. The next chart shows the rolling volatility over 60 days; the shaded areas are the market's stress periods (which the simulator knows, but which the analyst does not see).

![Rolling 60-day volatility of the portfolio loss (\$ million). The shaded bands are the periods of stress regime; volatility soars there, then falls back.](figures/ch03-volatility-regimes.png)


The market went through 8 stress episodes, lasting 35 days on average. Notice that volatility keeps rising, or falls back slowly, after an episode, and that it also has peaks outside any stress regime: this is the signature of a GARCH-type volatility model, in which one shock calls for others. A VaR calibrated on the whole history is too low during these episodes and too high the rest of the time: it measures an average risk that never exists. Two families of models follow the volatility of the moment.

**EWMA** (*exponentially weighted moving average*) updates the variance every day by giving more weight to the recent past:
$$\sigma_t^2=\lambda\,\sigma_{t-1}^2+(1-\lambda)\,L_{t-1}^2 ,$$
with $\lambda=0.94$ for daily data, a value made popular by the RiskMetrics methodology. It has a single parameter, set by convention, and a memory of about $1/(1-\lambda)\approx17$ days.

**GARCH(1,1)** (Volume II, section 4.4) estimates its parameters by maximum likelihood:
$$\sigma_t^2=\omega+\alpha\,L_{t-1}^2+\beta\,\sigma_{t-1}^2 .$$
It is stationary if $\alpha+\beta<1$, and its long-run variance is $\omega/(1-\alpha-\beta)$. The sum $\alpha+\beta$, called the **persistence**, tells us how long a volatility shock lasts. Fitted on the first 2,000 days with Student innovations (for the heavy tails), it gives the following result.

```python
from arch import arch_model
training, test = L[:2000], L[2000:]
model = arch_model(training, mean="Zero", vol="GARCH", p=1, q=1, dist="t").fit(disp="off")
print(model.params.round(3))
```
<!--output-->
```text
omega       0.012
alpha[1]    0.099
beta[1]     0.870
nu          5.054
Name: params, dtype: float64
```


We read $\hat\alpha$ = 0.099 and $\hat\beta$ = 0.870, hence a persistence of 0.969 (very close to 1: volatility shocks die out slowly), and $\hat\nu$ = 5.1 degrees of freedom (much heavier tails than the normal distribution; the simulator used 5). To keep the comparison fair, **the parameters are frozen on the first 2,000 days** and we then *filter* the volatility over the next 2,000 days: each morning, the model only knows what happened up to the day before. Three one-day VaRs at 99% are compared: the historical VaR and the normal VaR, calibrated once and for all on the first 2,000 days, and the GARCH-Student VaR, which adjusts every day. The table gives the **exception rate** (days when the loss exceeds the VaR); it should be 1%.

| Method | All days | Calm regime | Stress regime |
|---|---|---|---|
| Historical (fixed) | 1.7% | 0.6% | 10.4% |
| Normal (fixed) | 2.2% | 1.0% | 12.8% |
| GARCH-Student (filtered) | 1.1% | 0.9% | 3.3% |


The two fixed methods are exceeded too often, and **most of the exceptions fall in the stress regime** (211 days out of 2,000), where the rate climbs above 10%: on the day you need the VaR most, it is wrong by a factor of ten. The GARCH VaR, which adapts, stays much closer to 1%, without reaching it under stress (3.3% on 211 stress days): the model reacts after the fact, it does not **predict** the regime switches. A volatility model greatly improves the coverage, it does not make it perfect.

> ⚠️ **Pitfall.** A "historical" VaR on a calm window is the VaR of a calm era. Computing over a period without a crisis and then announcing that "the risk is low" is the most frequent mistake, and the most expensive one.

> 📒 **Practice.** Workbook, chapter 3: application 3.2.

### 3.1.6 From one day to ten: the square-root rule

Regulatory frameworks often ask for a horizon of several days (the period during which positions cannot be unwound). Rather than estimating again, we **scale up** with the square-root-of-time rule.

> 📐 **Proof.** If the daily losses $L_1,\dots,L_h$ are independent and identically distributed, with mean zero and standard deviation $\sigma$, then $\mathrm{Var}(L_1+\dots+L_h)=h\sigma^2$, so the standard deviation over $h$ days is $\sigma\sqrt h$. If in addition the distribution is normal, the sum is normal too and $\mathrm{VaR}_\alpha^{(h)}=\sqrt h\ \mathrm{VaR}_\alpha^{(1)}$. With a nonzero mean $\mu$, the mean term grows like $h$, not like $\sqrt h$.

For ten days, the daily historical VaR at 99% of \$2.04M gives \$6.46M. Now let us measure the VaR on the **sums of ten consecutive losses, without overlap** (400 observations): \$6.56M, a gap of only 2%. On our data, **the rule works remarkably well**, and for a good reason: losses have no memory from one day to the next (their correlation is −0.005), which is the central condition of the proof. It also works inside each regime: the ratio between the observed ten-day VaR and $\sqrt{10}$ times the one-day VaR is 0.93 for the windows that start in a calm regime and 1.09 for those that start under stress.

This good result should not reassure you too much: it is due to our simulation, where returns have no autocorrelation. The rule breaks down as soon as losses have a **memory**: portfolios of illiquid products whose valuations are smoothed (losses spread over several days, the correlation is positive and the ten-day risk is well above $\sqrt{10}$ times the one-day risk), or markets that change regime *during* the window (the correlation between the squared losses of two consecutive days is 0.11 here: this is the signature of volatility clusters).


> ⚠️ **Pitfall.** The square-root rule is a convenient approximation, not a theorem about your data: it assumes that losses are **independent** (and, to move on to the VaR, normal). Check the autocorrelation before applying it, and remember that the horizon is an **economic assumption** (the time it takes to get out of a position) before it is a statistical parameter: regulatory frameworks do in fact use different horizons depending on the liquidity of the positions (values to be checked in the texts in force).

> 📒 **Practice.** Workbook, chapter 3: exercise 3.5.

### 3.1.7 Expected shortfall

The VaR tells us *from which loss* we enter the tail, but not *how much* we lose there. **Expected shortfall** (ES, also called *conditional tail expectation*, or CVaR) answers the second question.

> 📐 **Definition.** For a loss $L$ with a finite mean,
> $$\mathrm{ES}_\alpha(L)=\frac{1}{1-\alpha}\int_\alpha^1\mathrm{VaR}_u(L)\,du ,$$
> and when the distribution is continuous, $\mathrm{ES}_\alpha=\mathbb E\,[L\mid L\ge\mathrm{VaR}_\alpha]$: the **average loss on the days when the VaR is exceeded**.

On our ten fictional losses, at 90%, the VaR is \$2.6M and the ES is the mean of the losses greater than or equal to it, $(2.6+4.1)/2$, that is, \$3.35M. On the example portfolio, the historical ES at 99% is \$2.94M, against a VaR of \$2.04M: the ES/VaR ratio is 1.44. For a normal distribution, the ES at 99% is only 1.15 times the VaR; a clearly higher ratio reveals a **heavy tail**: when the VaR is crossed, it is crossed by a wide margin.

> 📐 **ES of a normal distribution.** If $L\sim\mathcal N(\mu,\sigma^2)$, then $L=\mu+\sigma Z$ with $Z$ standard normal, and $\mathrm{VaR}_\alpha=\mu+\sigma z_\alpha$. Since $\int_z^\infty u\,\varphi(u)\,du=\varphi(z)$ (because $\varphi'(u)=-u\varphi(u)$),
> $$\mathrm{ES}_\alpha=\mu+\sigma\,\mathbb E[Z\mid Z\ge z_\alpha]=\mu+\sigma\,\frac{\varphi(z_\alpha)}{1-\alpha}.$$
> For $\alpha=99\%$: $\varphi(2.326)/0.01\approx2.665$, so $\mathrm{ES}_{99\%}\approx\mu+2.665\,\sigma$, to be compared with $\mu+2.326\,\sigma$ for the VaR.

With the observed parameters, the normal ES at 99% is \$1.82M, far below the historical ES (\$2.94M): like the VaR, it is fooled by the tail. A useful property links the two measures: for a normal distribution, the ES at **97.5%** is $\mu+2.338\,\sigma$, almost the VaR at 99% ($\mu+2.326\,\sigma$). This is one of the reasons why some regulatory frameworks for market risk have replaced the VaR at 99% with the ES at 97.5% (level to be checked in the texts in force): on normal data this changes almost nothing; with heavy tails, the ES takes into account what the VaR ignores.


> 📒 **Practice.** Workbook, chapter 3: exercise 3.3.

### 3.1.8 Coherence: why the VaR does not always diversify

In 1999, Artzner, Delbaen, Eber and Heath proposed four properties that a "reasonable" risk measure $\rho$ should have, and called **coherent** the measures that satisfy them all: **monotonicity** (a position that always loses more has a higher risk), **translation invariance** (adding cash reduces the risk by the same amount), **positive homogeneity** (doubling the position doubles the risk) and **subadditivity**, $\rho(L_1+L_2)\le\rho(L_1)+\rho(L_2)$: *merging two portfolios does not create risk*, which is the mathematical translation of diversification. The ES satisfies all four. The VaR satisfies the first three but, in general, **not subadditivity**.

One counterexample by hand is enough. Two independent loans of \$1M each have a default probability of 4% and a loss of \$1M in case of default (no loss otherwise). We work at the 95% level.

- **Each loan alone.** The loss is 1 with probability 0.04 and 0 with probability 0.96. Since $P(L\le0)=0.96\ge0.95$, we have $\mathrm{VaR}_{95\%}=0$. The sum of the two VaRs is therefore **0**.
- **The two loans together.** The probability that neither defaults is $0.96^2=0.9216<0.95$. So the total loss is 1 or more with probability $1-0.9216=7.84\%>5\%$: the $\mathrm{VaR}_{95\%}$ is \$1M.

The VaR of the portfolio (1) **exceeds** the sum of the VaRs (0): according to the VaR, putting two loans together *increases* the risk, which contradicts any intuition of diversification. Now take the ES at 95%. For one loan alone, $\mathrm{VaR}_u=0$ for $u\le0.96$ and 1 beyond, so $\mathrm{ES}=(0.04\times1)/0.05$, that is, \$0.80M for each loan and \$1.60M for both. For the two together, $P(L=0)=0.9216$, $P(L=1)=0.0768$ and $P(L=2)=0.0016$, and the ES is
$$\frac{(0.9984-0.95)\times1+(1-0.9984)\times2}{0.05}=1.032,$$
that is, \$1.032M, **less** than \$1.60M: the ES respects diversification.


> ⚠️ **Pitfall.** The VaR is perfectly acceptable for normally distributed losses (it is then subadditive), and that is precisely what makes it dangerous: the counterexample mostly occurs when losses are **discontinuous and concentrated**, as in credit, where you lose all or nothing. In a loan portfolio, the VaR can discourage diversification; the ES cannot.

> 📒 **Practice.** Workbook, chapter 3: exercise 3.4.

### 3.1.9 How much is a tail figure worth?

A VaR at 99% on 4,000 days rests on the **40 worst days**; at 99.9%, on **four**. Before discussing the method, let us ask how *stable* the figure is. The **bootstrap** estimates the VaR again on many samples drawn with replacement from the 4,000 losses, and the quantiles of these estimates give a confidence interval. (It assumes independent losses, which is false here because of the volatility clusters: the interval is therefore *optimistic*.)

| Measure | Estimate | 95% interval | Relative width |
|---|---|---|---|
| VaR 99% | \$2.04M | [1.74, 2.38] | 31% |
| ES 99% | \$2.94M | [2.57, 3.33] | 26% |
| VaR 99.9% | \$3.87M | [3.36, 4.84] | 38% |


Even with this optimistic interval, the VaR at 99% is only known to within ±15%, and the VaR at 99.9% to within ±19%: in absolute terms, the interval is 2.3 times wider at the 99.9% level. The ES at 99% is a little more stable here than the VaR at the same level, because it averages the 40 worst days instead of reading a single rank, but it remains sensitive to the few largest losses of the sample. **A tail figure given without an interval is a figure whose precision is unknown.** The techniques of extreme value theory (Volume II, section 6.5) fit a distribution to the tail in order to extrapolate beyond the data, at the price of extra assumptions; we will meet them again in 3.3 for operational losses.

> 📒 **Practice.** Workbook, chapter 3: application 3.4.


> ✅ **Key takeaways.**
> - The **VaR** at level $\alpha$ is the $\alpha$-quantile of the loss; it is read with its level, its horizon and its sign convention, and it says nothing about what happens beyond.
> - The **normal VaR** $\mu+\sigma z_\alpha$ is fast but underestimates heavy tails; the **historical** VaR is honest but depends on the window; the simulation is never better than its model.
> - Changing volatility (EWMA, GARCH) greatly improves the coverage, especially under stress, without predicting the switches.
> - The square-root rule assumes independent, normal losses; it holds well here, but underestimates the risk as soon as losses have a positive memory.
> - The **ES** is the average loss beyond the VaR; it is **coherent** (subadditive), whereas the VaR is not in general.
> - A tail figure without an interval is a figure whose precision is unknown.


## 3.2 Stress tests and scenarios

The previous section measured risk **from the observed distribution** of losses. A stress test asks another question: *what happens if… ?* If unemployment rises by two points, if rates gain two points, if markets behave as they did during the worst episode on record. A stress test gives **no probability**: it describes a plausible but severe situation and puts numbers on its consequences. The VaR answers "what is the loss on an ordinary bad day?"; the stress test answers "what would be the loss on a day that is not ordinary?".

### 3.2.1 Why stress, when we have a VaR?

There are three reasons, all of which we have already glimpsed. First, the historical VaR **only knows what has happened**: an event that is absent from the window does not exist for it. Second, the VaR is a quantile: it measures nothing beyond, whereas the survival of an institution is decided precisely beyond. Third, the relations estimated in calm periods (volatilities, correlations) **change** in a crisis, as the volatility chart of the previous section shows. Supervisors and risk departments therefore ask for both: a statistical measure for day-to-day monitoring, scenarios for resistance to shocks.

A good scenario meets four criteria: it is **plausible** (we can tell the story of how it would happen), **severe** (it hurts), **coherent** (its variables move together in a realistic way: a stock market crash with no effect on credit is suspicious), and **relevant** for the portfolio being tested (a shock to a commodity that we do not hold tells us nothing).

### 3.2.2 Sensitivities: one shock, one factor

The simplest form of stress is **sensitivity analysis**: we move **a single** risk factor and measure the loss. For our \$100M portfolio, the loss for a 10% fall in each asset taken alone is proportional to its weight: \$3.5M for equities A, \$1.5M for equities B, \$3M for bonds, \$1M for real estate and \$1M for commodities. The result can be read in a second, which is its appeal, but it is **not coherent**: in reality, assets do not move one by one.

A *hypothetical* scenario built by hand moves all the factors together. Let us take an "equity crash": equities A −30%, equities B −35%, listed real estate −20%, commodities −25%, and bonds that **rise** by 3% (flight to quality). The loss is the weighted sum of the shocks:

| Asset | Amount | Shock | Loss (\$ million) |
|---|---|---|---|
| Equities A | \$35M | −30% | 10.50 |
| Equities B | \$15M | −35% | 5.25 |
| Bonds | \$30M | +3% | −0.90 |
| Listed real estate | \$10M | −20% | 2.00 |
| Commodities | \$10M | −25% | 2.50 |
| **Total** | **\$100M** | | **19.35** |

The total loss is \$19.35M, or 19.4% of the portfolio: about 9 times the one-day historical VaR at 99% (\$2.04M). This ratio is neither alarming nor reassuring in itself: it reminds us that the VaR and the scenario do not measure the same thing, one being a severe but ordinary day, the other a crisis.


### 3.2.3 Historical scenarios

A **historical scenario** replays a real episode on the current portfolio. It has the immense advantage of coherence (the shocks really did happen together) and of credibility ("this has happened"). In our data, the worst episode is the window of **ten consecutive days** with the largest cumulative loss: \$17.8M, reached in the window that ends on June 30, 2020. For comparison, the ten-day VaR at 99% obtained with the square-root rule (section 3.1.6) is \$6.46M: the worst episode observed costs **2.8 times** more. There is nothing abnormal here: this episode falls in the stress regime, which the VaR calibrated on the whole history dilutes.


A historical scenario has two limits. It assumes that **today's portfolio** reacts like yesterday's (although its composition has changed), and it is a **prisoner of the past**: the next crisis will not look like the last one. Hence the need to combine it with hypothetical scenarios, which explore situations never observed.

### 3.2.4 From macroeconomic variables to credit defaults

For the bank, the most important stress test links the **economy** to the **defaults** in its loan portfolio. The standard approach has three steps: estimate a statistical model between the macroeconomic variables and the default rate, build macroeconomic paths (baseline, adverse, severe), then deduce the losses.

Our data give 80 quarters of GDP growth, unemployment, change in house prices and the annualized default rate of the portfolio, with a recession between quarters 49 and 55. A default rate is a proportion, between 0 and 1: so we model its **logit transform**, $\ln\dfrac{p}{1-p}$, with a linear regression on the three variables (as in logistic regression, Volume II, section 2.2). One call is enough.

```python
import statsmodels.api as sm
t = pd.read_csv("data/macro_default_rates.csv")
y = np.log(t["default_rate"] / (1 - t["default_rate"]))
X = sm.add_constant(t[["gdp_growth", "unemployment", "housing_change"]])
macro = sm.OLS(y, X).fit()
print(macro.params.round(3).to_dict(), round(macro.rsquared, 3))
```
<!--output-->
```text
{'const': -5.03, 'gdp_growth': -0.401, 'unemployment': 0.245, 'housing_change': -0.063} 0.989
```


Each extra point of growth **multiplies** the odds of default by 0.67 (so it reduces them), each extra point of unemployment multiplies them by 1.28, and the model explains a share of 0.989 of the variance of the logit. The fit is spectacular, too good to be true: it comes from the fact that the data are simulated with a relation of this type. So we must put the model through the test that reality would impose: **did it predict the crisis before seeing it?** Let us estimate the model again on the first 44 quarters only (calm ones) and compare its prediction with the rate actually observed during the recession.

![Default rate observed (solid curve) and predicted by the model estimated on the first 44 quarters only (dashed). The shaded area is the recession.](figures/ch03-macro-model.png)


The model learned **before** the crisis announces a peak of 12.0% against 12.8% observed, with a root mean squared error of 0.23 points over the following 36 quarters. This is a very good result, and it must be read with suspicion: in our data, the macro-default relation is **stable** by construction. In reality, three obstacles stand in the way: the sample is short (a few dozen quarters, one or two recessions), the macroeconomic variables are correlated with each other (the individual coefficients are unstable), and above all the relation **changes** when the behavior of borrowers or the lending policy changes. A model that "predicted" a past crisis well has not proved that it will predict the next one.

> ⚠️ **Pitfall.** An excellent $R^2$ on 80 points and three explanatory variables that sound economic is proof of neither causality nor stability. Stress test models are often estimated on very few crises: we test their **robustness** (change the period, remove a variable) more than we celebrate their fit.

### 3.2.5 From the scenario to credit losses

It remains to define the scenarios and to turn default rates into losses. We take a loan portfolio with **\$500M** outstanding (EAD) and a loss given default (LGD) equal to the mean of the losses observed on our past defaults, 45.9% (file `recoveries.csv`, chapter 1). The expected annual loss is the mean default rate of the year multiplied by the exposure and by the LGD. We compare three paths of four quarters. The **baseline scenario** extends the mean of the last four quarters (growth of 1.3%, unemployment of 8.2%). The **adverse scenario** reproduces a recession comparable to the worst one observed (growth of −1.5%, unemployment rising to 9.5%, house prices −3% per quarter). The **severe scenario** goes beyond anything our 80 quarters have known (growth of −3%, unemployment at 11%, house prices −6%).

| Scenario | Growth | Unemployment (end) | House prices | Mean default rate | Annual loss | As % of exposure |
|---|---|---|---|---|---|---|
| Baseline | 1.3% | 8.2% | −0.2% | 2.8% | \$6.5M | 1.3% |
| Adverse | −1.5% | 9.5% | −3.0% | 11.7% | \$26.8M | 5.4% |
| Severe | −3.0% | 11.0% | −6.0% | 27.0% | \$61.8M | 12.4% |


The annual loss goes from \$6.5M in the baseline to \$26.8M in the adverse scenario (a factor of 4.1), then to \$61.8M in the severe one. Two remarks. First, the **nonlinearity**: a recession on the scale of the worst one observed multiplies the loss by 4.1, because the logit turns a sum of small effects into an explosion of the rate. Second, the severe scenario leads to a default rate of 27.0%, more than twice the maximum ever observed in the sample (12.8%): the model **extrapolates** far from its data, and its result is no longer as reliable as that of the adverse scenario. The more extreme a stress figure is, the less certain it is. Supervisors know this, and it is why results are always presented with their assumptions.

Finally, the credit loss is only part of the picture. A real stress test also moves the **interest margins**, the **collateral values** (hence the LGD, which increases when house prices fall), the **provisions** and the **cost of risk**, then consolidates everything into a path for the **capital ratio** (chapter 4). Let us keep the principle in mind: we chain *macro scenario → risk variables → losses → capital*.

> 📒 **Practice.** Workbook, chapter 3: application 3.5, exercise 3.6.

### 3.2.6 The interest rate shock

A bank, and even more so a mutual insurer, holds many bonds: their value depends on the yield curve. A bond with coupon $c$, face value 100 and maturity $T$ has the price $P=\sum_{t=1}^{T}\dfrac{\text{flow}_t}{(1+y_t)^t}$, where $y_t$ is the discount rate for maturity $t$ read on the curve. When rates rise, the price falls, and the longer the maturity, the more it falls.

> 📐 **Duration and convexity.** By a Taylor expansion of the price as a function of a parallel shift $\Delta y$ of the curve,
> $$\dfrac{\Delta P}{P}\approx-D\,\Delta y+\dfrac12\,C\,(\Delta y)^2,$$
> where $D=-\dfrac{1}{P}\dfrac{dP}{dy}$ is the **modified duration** and $C=\dfrac1P\dfrac{d^2P}{dy^2}$ the **convexity**. Duration is the first-order sensitivity; convexity corrects for the curvature (the price falls less than the straight line predicts when rates rise, and rises more when they fall).

Let us take three bonds (2 years at 2%, 5 years at 3%, 10 years at 3.5%) discounted on the curve of the last month of our data, and measure the effect of a parallel shock of +100, +200 and +300 basis points (bp) on the 10-year bond, whose duration is 8.5 and convexity 86.

| Shock | Exact price | Duration only | Duration + convexity |
|---|---|---|---|
| +100 bp | −8.1% | −8.5% | −8.0% |
| +200 bp | −15.3% | −16.9% | −15.2% |
| +300 bp | −21.9% | −25.4% | −21.5% |

Duration alone overestimates the fall (it does not see that the price curve flattens out) and the error grows with the shock; adding convexity brings the gap down to 0.4 points at +300 bp. For a small shock, the approximation is excellent; for a stress, we **fully revalue** the portfolio (this is what the "exact price" column does).

![Change in the price of the 10-year bond with the parallel rate shock: exact revaluation (solid line), approximation by duration (dashed) and by duration and convexity (dotted).](figures/ch03-rates-duration.png)


A parallel shock is too simple: real curves **change shape** (steepening, flattening). A *historical rate scenario* applies to the current curve the deformation observed between two dates. Between months 60 and 90 of our data (the cycle of rising rates), rates rose by 120 bp at 3 months, by 127 bp at 1 year and by as much as 177 bp at 30 years. Applied to three bonds of \$10M each, this deformation costs \$2.19M (7.3% of the bond portfolio), against \$1.44M for a parallel shock of +100 bp: the shock is larger, and it is largest at the long maturities, the most sensitive ones. The shape of the shock counts, not only its size.


> 📒 **Practice.** Workbook, chapter 3: application 3.6, exercise 3.7.

### 3.2.7 The reverse stress test

An ordinary stress test starts from a scenario and computes the loss. The **reverse stress test** goes the other way: it starts from an **unacceptable outcome** (the capital is used up, the ratio falls below the threshold) and looks for *the scenario that leads there*, then asks whether it is plausible. The exercise is healthy because it forces us to look at the vulnerabilities that "reasonable" scenarios never touch.

Suppose that the capital available to absorb credit losses is **\$25M** (5% of the exposure). Let us parametrize a family of scenarios that goes continuously from the baseline scenario ($s=0$) to the severe scenario ($s=1$), and look for the intensity $s$ at which the annual loss reaches \$25M. We find $s$ = 56% of the distance between baseline and severe, which corresponds to a growth of −1.1% and an unemployment rate of 9.8% at the end of the year. Neither of these two values goes beyond **the extremes already observed** in the sample (minimum growth of −1.6%, maximum unemployment of 10.2%). What makes the scenario harsher than the past recession is its length: growth stays negative for four quarters in a row. The four worst consecutive quarters of the sample have a mean default rate of 10.0%, which is a loss of \$23.0M: the \$25M cushion would have withstood them, but only just, and a recession barely longer would use it up. Neither the VaR nor a "reasonable" scenario would have brought out this conclusion.


Reverse reasoning is valuable precisely because it avoids the trap of the "comfortable" scenario: it does not say whether the bank is sound, it says **what it would take for it not to be**, and lets management judge whether that is credible.

### 3.2.8 When correlations rise

One last point, and an essential one: diversification **disappears when we need it most**. The chart compares the correlations estimated on the calm days and on the stress days of our data.

![Correlations of daily returns between assets, estimated on calm days (left) and on stress days (right). Equities, real estate and commodities move closer together; bonds stay almost independent.](figures/ch03-correlations-regimes.png)


The correlation between equities A and equities B goes from 0.57 to 0.89, the one between equities A and real estate from 0.43 to 0.87, while the one with bonds stays close to zero (−0.08, then 0.01). Let us measure the diversification effect by the ratio between the standard deviation of the portfolio and the weighted sum of the standard deviations of the assets (1 = no diversification, 0 = total diversification): it is 0.70 on calm days, but 0.83 on stress days. **Diversification lost a large part of its effect at the very moment it was needed.** The normal VaR at 99% is \$1.33M with the characteristics of calm days and \$3.63M with those of stress days: the change of regime alone multiplies the risk by 2.7.


This is why stress scenarios **do not use average correlations**: they apply crisis correlations (often close to 1 for risky assets) or, as in our "crash" scenario of 3.2.2, simultaneous shocks.

> 📒 **Practice.** Workbook, chapter 3: exercise 3.8 (on the reverse stress test).

### 3.2.9 Governance and limits of stress tests

A stress test is only useful if it leads to a decision. Three precautions sum up the practice. **Governance**: the scenarios are proposed by the risk management function, **discussed** by management, **revised** regularly, and the results are linked to **actions** (reduce an exposure, raise capital, prepare a funding plan). **Limits**: a scenario is one story among others; there is a risk of focusing on the past crisis (the "last war"), of ignoring second-round effects (a forced sale pushes prices down, which triggers other sales), and of believing in the precision of the figures (see the macro model, which extrapolates). **Complementarity**: the stress test does not replace the VaR, it completes it. The VaR says how day-to-day risk is spread, the stress says where we break.

> ✅ **Key takeaways.**
> - A stress test answers "what if?"; it gives **no probability**, but a loss conditional on a plausible and severe scenario.
> - We distinguish sensitivities (one factor), historical scenarios (coherent, but prisoners of the past) and hypothetical scenarios (constructed, freer).
> - A macroeconomic scenario links the economy to defaults through a statistical model: *macro → default rate → loss → capital*. Relations extrapolated beyond the data are less reliable.
> - A rate shock is measured with duration and convexity for small shocks, by full revaluation for large ones; the **shape** of the shock counts.
> - The **reverse** stress test starts from an unacceptable outcome and looks for the scenario that leads to it.
> - Correlations rise in a crisis: the diversification measured in a calm period is a mirage at the moment we need it.


## 3.3 ➕ Going further: operational, market, and liquidity risk

> 🧭 **Optional section.** Sections 3.1 and 3.2 are enough for the rest of the volume. This one applies the same ideas to three other families of risks: **operational incidents** (where heavy tails dominate everything), the **risk contributions** of a market portfolio, and **liquidity** (where what we lack is not value, but time).

### 3.3.1 Operational risk and the loss distribution

**Operational risk** is the risk of loss resulting from inadequate or failed processes, people or systems, or from external events: a fraud, an execution error, an IT failure, a faulty sales practice. Regulatory frameworks traditionally divide it into seven event categories; our dataset keeps five of them. One feature sets it apart from market and credit risk: we do not **take** it to earn a return. We suffer it.

The reference method for measuring it is the **loss distribution approach** (LDA). The annual loss is the sum of a random number of incidents, each with a random amount:
$$S=\sum_{i=1}^{N}X_i ,\qquad N\sim\text{Poisson}(\lambda),\quad X_i\ \text{independent, identically distributed}.$$
So we model the **frequency** $N$ and the **severity** $X$ separately, as in insurance (chapter 2), then combine the two by simulation. From it we get the **expected loss** $\mathbb E[S]$ and the **unexpected loss** $\mathrm{VaR}_\alpha(S)-\mathbb E[S]$, the one that capital is supposed to cover.

### 3.3.2 Fitting the frequency and the severity

Our file contains 1,802 incidents over ten years. Their annual number ranges from 158 to 214, with a mean of 180.2. For a Poisson distribution, the variance equals the mean; here the variance-to-mean ratio is 2.4. The gap comes mostly from a **trend**: the number of incidents grows by 3.1% a year on average. In what follows we keep a constant frequency of 180.2 incidents a year so as not to overload the example, knowing that a serious estimate would let it grow.

The **severity** is the real issue. The median net loss is \$2,358 and the mean is \$14,238: the mean is several times the median, the sign of a heavy tail. The largest incident cost \$1.8M. A single model does not fit the whole well: we cut it in two. The **body** (losses below \$100,000) is fitted with a lognormal distribution. The **tail** (the 53 incidents above \$100,000, 2.9% of the cases) is fitted with a **generalized Pareto distribution** (GPD), which extreme value theory (Volume II, section 6.5) singles out as the limit distribution of the excesses over a high threshold. Its parameter $\xi$ decides everything: it measures how heavy the tail is. If $\xi<1$, the mean loss is finite; if $\xi\ge1$, the mean **does not exist** (it is infinite), and the more data we collect, the larger the observed mean becomes.

```python
from scipy import stats
net = pd.read_csv("data/operational_losses.csv")["net_loss"].values
excess = net[net > 100000] - 100000
xi, _, scale = stats.genpareto.fit(excess, floc=0)
print(len(excess), round(xi, 2), round(scale))
```
<!--output-->
```text
53 0.99 57811
```


We read $\hat\xi$ = 0.99 with a scale of about \$58,000, from only 53 observations. A $\hat\xi$ close to 1 means an extremely heavy tail; but **53 points are not enough to decide**: we will measure the uncertainty of this estimate below. Notice also a subtlety of method: the **net** losses (after recoveries and insurance) are 5.7% lower than the **gross** losses (per year: \$2.57M net against \$2.72M gross). Depending on the approach, we model gross or net losses; the difference reflects what insurance and legal recourse cover, which is never guaranteed in advance.

### 3.3.3 The aggregate loss and the instability of the 99.9% level

We simulate 20,000 years: for each one, we draw the number of incidents (Poisson distribution with mean 180.2), then the loss of each incident in the fitted model (truncated lognormal body, GPD tail), and we add them up. Here is what the same simulation gives with three different seeds.

| Seed | Mean annual loss | VaR 99% | VaR 99.9% |
|---|---|---|---|
| 1 | \$10.6M | \$32M | \$264M |
| 2 | \$4.8M | \$29M | \$206M |
| 3 | \$6.6M | \$33M | \$365M |
| *Observed over ten years* | *\$2.57M* | *worst year \$6.7M* | |

There are three lessons, from the mildest to the most serious. **The VaR at 99%** is fairly stable from one seed to another (\$29M to \$33M) but stays far above the worst year observed in ten years (\$6.7M): a model fitted on ten years cannot be contradicted by ten years of data at the 99% level. **The simulated mean loss** is on the order of \$5M to \$11M depending on the seed, against \$2.57M observed: with $\hat\xi$ close to 1, the mean is unstable because a single colossal loss tips the whole year. **The VaR at 99.9%** ranges from \$206M to \$365M depending on the seed: a factor of 1.8 between the smallest and the largest, although nothing has changed except the random generator. This is not a flaw of the simulation (we already have 20,000 years): it is the signature of a tail with infinite variance.

There remains the uncertainty about the **parameter** itself. Let us resample the 1,802 incidents with replacement, refit the GPD and recompute the VaR at 99.9% (100 resamples, 5,000 simulated years each). The parameter $\hat\xi$ ranges from 0.49 to 1.55 (95% interval) and exceeds 1 in 31% of the cases; the median VaR at 99.9% is \$179M, and its lower bound \$10M. **The upper bound makes no economic sense** (several billion dollars): when $\hat\xi$ exceeds 1, the model predicts losses that no institution could suffer without disappearing.

![Left: probability that an incident exceeds an amount (logarithmic scales), observed (dots) and fitted by the GPD above \$100,000 (line). Right: VaR at 99.9% (logarithmic scale) for 100 resamples of the data; the vertical line marks the worst annual total observed in ten years.](figures/ch03-operational.png)


> ⚠️ **Pitfall.** A VaR at 99.9% computed on ten years of operational data is an extrapolation to *a thousand* years. It requires a modeled tail, a chosen threshold, a parameter estimated on a few dozen points: each of these choices can multiply the result by ten. Practitioners therefore bound the losses (a maximum plausible loss per event), combine internal data with external data and **expert scenarios**, and present the figure with its range of uncertainty. With a cap of \$50M per incident, the VaR at 99.9% of the same model falls to \$55M: the cap *is* the assumption that decides.


> 📒 **Practice.** Workbook, chapter 3: application 3.7, exercise 3.10.

### 3.3.4 Market risk: sensitivities and contributions

Market risk is the one we dealt with in 3.1 and 3.2: the loss comes from changes in asset prices, interest rates, exchange rates. Two notions and one tool complete the VaR for day-to-day management.

The **sensitivity** to a factor is the loss for a given change in that factor (1 basis point of rates, 1% of an index). For a linear position, it is the amount multiplied by the change; for an option, we need the "Greeks" (*delta*, *gamma*, *vega*), which are outside the scope of this volume.

The **holding period** is the time needed to unwind or hedge a position; it sets the horizon of the measure (section 3.1.6). Illiquid assets (unlisted real estate, bonds from thinly traded issuers) have a longer period, hence a higher risk *for the same measure*.

The **risk contribution** answers the question "who, in my portfolio, makes the risk?". The answer is not the weight: the standard deviation of the portfolio $\sigma_p=\sqrt{w^\top\Sigma w}$ is a homogeneous function of degree 1 of the weights, so, by Euler's theorem,
$$\sigma_p=\sum_i w_i\,\frac{\partial\sigma_p}{\partial w_i},\qquad \frac{\partial\sigma_p}{\partial w_i}=\frac{(\Sigma w)_i}{\sigma_p},$$
and the **contribution** of asset $i$ is $w_i(\Sigma w)_i/\sigma_p$, whose sum over the assets gives back $\sigma_p$. The share of each asset in the total risk is then its weight multiplied by its covariance with the portfolio, divided by the variance of the portfolio.

| Asset | Weight | Share of risk (calm days) | Share of risk (stress days) |
|---|---|---|---|
| Equities A | 35% | 57.2% | 51.8% |
| Equities B | 15% | 25.7% | 25.6% |
| Bonds | 30% | 0.5% | 1.0% |
| Listed real estate | 10% | 7.5% | 8.6% |
| Commodities | 10% | 9.0% | 12.9% |

Bonds make up 30% of the portfolio and contribute almost nothing to the risk (0.5% on calm days): they are not very volatile and hardly correlated with the rest. Conversely, equities A (35% of the capital) supply more than half of the risk. In the stress regime, the share of commodities goes from 9.0% to 12.9%, because their correlation with equities increases: **the structure of the risk, not only its level, depends on the regime**. A manager who cuts a position to "reduce the risk" must look at its contribution, not its weight.


> 📒 **Practice.** Workbook, chapter 3: exercise 3.9.

### 3.3.5 Liquidity risk: the cushion and the clock

**Liquidity risk** is the risk of not being able to meet one's commitments on time, even when solvent. A bank funds long-term loans with demand deposits: **maturity transformation** is its business and its fragility. We distinguish **funding liquidity** risk (lenders no longer roll over) from **market liquidity** risk (an asset can only be sold at a steep discount).

Here is an example with numbers. A fictional bank has the following balance sheet (in \$ million). Assets: 60 of reserves at the central bank, 90 of government securities, 700 of loans, 50 of other assets. Liabilities: 540 of retail deposits, 220 of short-term market funding, 80 of long-term debt, 60 of equity. A **simplified liquidity ratio** compares the cushion of liquid assets with the cash outflows over thirty days in a stress scenario:
$$\text{ratio}=\dfrac{\text{high-quality liquid assets}}{\text{net outflows over 30 days}}.$$
(Regulatory ratios exist in this form, with withdrawal rates and haircuts set by the texts; the values below are **illustrative**.)

- **Cushion**: 60 of reserves plus 90 of government securities with a 10% haircut if sold, that is, \$141M.
- **Moderate scenario**: 8% of retail deposits and 40% of market funding leave. The outflows are $540\times8\%+220\times40\%=131.2$ million dollars and the ratio is 107%: the cushion only just covers them.
- **Severe scenario**: 15% and 70%. The outflows reach \$235M and the ratio falls to 60%: the bank would have to sell loans (which cannot be sold in thirty days) or turn to the central bank.

Reverse reasoning applies here too: if the same fraction $f$ of all the unstable funding ($540+220=760$ million dollars) ran away, the cushion would be used up at $f=141/760$, that is, 18.6%. This figure says **how fast confidence can vanish** before the bank can no longer pay: a perfectly solvent bank can thus fail for lack of liquidity, which the market VaR does not see.


> ✅ **Key takeaways.**
> - **Operational** risk is measured by frequency × severity (LDA); its tail is heavy, and a parameter $\xi$ close to or above 1 makes the mean and the extreme quantiles **unstable**.
> - A quantile at 99.9% on ten years of data is an extrapolation: we bound it, complete it with expert scenarios, and publish it with its range of uncertainty.
> - The **contribution** of an asset to the risk (Euler) is not its weight; it changes with the regime.
> - A solvent bank can run out of **liquidity**: we compare a cushion with stressed outflows, and look for the withdrawal rate that uses it up.


## 3.4 ➕ Going further: backtesting and model validation

> 🧭 **Optional section.** A risk model is a promise ("the loss will exceed this amount one day in a hundred") that we can **check**: every day, reality answers. This section teaches you to read the answer with the Kupiec and Christoffersen tests, to see their limits, and then to place the backtest within the broader process of model **validation**.

### 3.4.1 The principle of the backtest

A **backtest** compares, day after day, the forecast VaR with the realized loss. On date $t$, we know the forecast $\mathrm{VaR}_t$ (computed with the information of the day before) and we observe the loss $L_t$. The **exception** (also called *breach* or *violation*) is the indicator $I_t=\mathbf 1\{L_t>\mathrm{VaR}_t\}$. If the model is good at level $\alpha$, the sequence of the $I_t$ must have two properties:

1. **Unconditional coverage**: the probability of an exception is $p=1-\alpha$ (1% for a VaR at 99%). If the exceptions are also independent, their number over $n$ days follows a binomial distribution with parameters $n$ and $p$.
2. **Independence**: an exception today does not make an exception tomorrow more likely. **Clustered** exceptions point to a model that reacts too slowly to regime changes: even if their total number is right, they fall precisely on the days when caution was needed.

Each of the two tests that follow checks one of these properties. Together, they form **conditional coverage**.

> 💡 **Intuition.** This is not a test of the size of the losses but of the **frequency and spread of the surprises**. A VaR can almost never be exceeded and still be useless: one that always announces a huge loss costs capital for nothing. The backtest measures honesty, not usefulness.

### 3.4.2 The Kupiec test

If $x$ is the number of exceptions over $n$ days, the natural estimate of the probability of an exception is $\hat\pi=x/n$. **Kupiec's likelihood ratio test** (the proportion of failures test, POF) compares the binomial likelihood under the hypothesis $\pi=p$ with the one obtained with $\hat\pi$.

> 📐 **Kupiec's statistic.** The likelihood of a series of $n$ Bernoulli trials containing $x$ successes is $\pi^x(1-\pi)^{n-x}$. The statistic
> $$\mathrm{LR}_{\mathrm{POF}}=-2\ln\frac{(1-p)^{\,n-x}\,p^{\,x}}{(1-x/n)^{\,n-x}\,(x/n)^{\,x}}$$
> asymptotically follows, under the null hypothesis, a $\chi^2$ distribution with **one** degree of freedom; we reject at the 5% level if it exceeds 3.84.

An example by hand: for $n=250$ days, a level of 99% ($p=0.01$) and $x=6$ exceptions (when 2.5 are expected), the statistic is 3.56, which gives a p-value of 0.059: at 5%, we do not reject, but only just. With 7 exceptions, the statistic would climb to 5.50 and we would reject. The border is thin: one day more or less changes the verdict.


### 3.4.3 The Christoffersen test

Christoffersen's **independence** test looks at the sequence: after a day without an exception, what is the probability $\pi_{01}$ of having one the next day? After a day with an exception, what is the probability $\pi_{11}$ of having another? Under independence, $\pi_{01}=\pi_{11}$. We count the four types of transitions $n_{00},n_{01},n_{10},n_{11}$, we estimate $\hat\pi_{01}=\dfrac{n_{01}}{n_{00}+n_{01}}$ and $\hat\pi_{11}=\dfrac{n_{11}}{n_{10}+n_{11}}$, and the likelihood ratio statistic follows a $\chi^2$ with one degree of freedom. Adding the two statistics gives a **joint** test of conditional coverage, with a $\chi^2$ distribution with two degrees of freedom:
$$\mathrm{LR}_{\mathrm{CC}}=\mathrm{LR}_{\mathrm{POF}}+\mathrm{LR}_{\mathrm{IND}}.$$

### 3.4.4 The backtest of four methods

Let us move on to data. For each day from the 1,001st on, four methods forecast the VaR at 99% from the information of the day before: the **historical** method (500-day window), the **normal** method (mean and standard deviation of the same window), **EWMA** ($\lambda=0.94$) and **GARCH-Student** (parameters estimated again every 250 days on the last 1,000 days). The 3,000 test days give, for each method, the number of exceptions (1% expected, that is, 30), the p-values of the two tests, the exception rate by regime (invisible to the analyst but known to the simulator) and the mean **pinball loss** (multiplied by 100 in the table): it scores the forecast of a quantile, and the lower it is, the better the forecast.

| Method | Exceptions | Rate | Kupiec (p) | Christoffersen (p) | Calm rate | Stress rate | Pinball loss |
|-----------------|--------------|---------|----------|----------------|----------|----------|-------------|
| Historical (500 d) | 44 | 1.47% | 0.016 | 0.029 | 0.7% | 9.8% | 3.25 |
| Normal (500 d) | 62 | 2.07% | < 0.001 | 0.184 | 1.1% | 12.1% | 3.20 |
| EWMA | 56 | 1.87% | < 0.001 | 0.144 | 1.6% | 4.5% | 2.59 |
| GARCH-Student | 36 | 1.20% | 0.286 | 0.350 | 1.0% | 3.8% | 2.50 |

![Daily loss of the portfolio (gray dots), VaR at 99% from the historical method (orange) and from GARCH-Student (blue), with the exceptions of each method marked (crosses) over the 3,000 test days. The shaded bands are the stress periods.](figures/ch03-backtest.png)

This table has a lot to teach. The **normal** method and **EWMA** are exceeded far too often (62 and 56 exceptions for 30 expected): the Kupiec test rejects them without hesitation. The **historical** method comes closer but is still rejected (44 exceptions, Kupiec p-value of 0.016), and it is exceeded almost 15 times more often under stress than in calm periods. **GARCH-Student** is the only one of the four whose overall rate (1.20%) is compatible with 1% in the sense of the test (p-value of 0.286), and it is also the one with the lowest pinball loss. But look at the stress column: even the best model is exceeded **3.8%** of the time in the stress regime (instead of 1%). Under stress, most of the GARCH exceptions fall at the beginning of the episodes: the model follows volatility, it does not **predict** that it is about to change.

As for independence, no method is rejected at the 1% level; the historical method is at 5% (p-value of 0.029): its exceptions come in clusters, as we might expect from a window that is slow to take in recent volatility.


> ⚠️ **Pitfall.** "The model passed the backtest" does not mean "the model is right". It means "over this period, at this level, we could not prove that it was wrong". The next section shows how short-sighted a 250-day test is.

> 📒 **Practice.** Workbook, chapter 3: application 3.8, exercise 3.11.

### 3.4.5 A test with poor eyesight: power

A statistical test has a **significance level** (the probability of wrongly rejecting a good model) and a **power** (the probability of rejecting a bad model). Let us compute it exactly for the Kupiec test, by summing the binomial distribution over the numbers of exceptions that lead to rejection. Suppose a model whose true exception rate is 2% instead of 1%, that is, a VaR that **underestimates the probability of the tail by a factor of two**.

| Sample size | Power for a true rate of 1.5% | Power for 2% |
|---|---|---|
| 250 days (one year) | 11% | 24% |
| 1,000 days | 34% | 78% |
| 3,000 days | 69% | 99% |

Over one year, a model whose true exception rate is **double** the one announced is detected only 24 times in 100. Even after 3,000 days, about twelve years, a rate of 1.5% is spotted only about 69 times in 100. **A 250-day backtest can tell almost nothing apart**: this is why regulatory frameworks settle for broad thresholds (the "traffic light" below) and why a model is not validated by the backtest alone.


### 3.4.6 The traffic light

Rather than testing, we can **classify**. The zone in which the number of exceptions over 250 days falls, for a VaR at 99%, is determined by the binomial distribution $B(250,\,0.01)$: we are in the **green** zone as long as the cumulative probability of the observed number stays below 95%, in the **yellow** (or orange) zone up to 99.99%, and in the **red** zone beyond. Computing these probabilities gives back the usual thresholds: at most 4 exceptions for green, 5 to 9 for yellow, 10 or more for red.

| Exceptions over 250 days | 0 | 2 | 4 | 5 | 7 | 9 | 10 |
|---|---|---|---|---|---|---|---|
| Cumulative probability (%) | 8.11 | 54.32 | 89.22 | 95.88 | 99.60 | 99.97 | 99.99 |
| Zone | green | green | green | yellow | yellow | yellow | red |

In the market risk regulatory framework of the late 1990s, the yellow or red zone leads to an increase in the multiplier applied to the VaR to determine the capital (from a few tenths to a full point, values **to be checked in the texts in force**). Over the last 250 days of our sample, the historical VaR had 2 exceptions and the GARCH VaR 4: both are in the green zone, although the historical VaR was rejected by the Kupiec test over the 3,000 days. **Over a one-year window, nothing separates the good model from the bad one.**


### 3.4.7 Backtesting the expected shortfall

A VaR backtest looks only at the **frequency** of the exceptions; it ignores their **size**. Yet the role of the ES is to say how far beyond we go. Checking an ES is harder than checking a VaR: there are few exceptions (30 expected over 3,000 days), and the quantity to compare is a conditional mean. Several tests exist (the principle is due, among others, to Acerbi and Székely); here we settle for a **common-sense check**: on the days when the VaR is exceeded, compare the **mean realized** loss with the **mean forecast** ES on those days.

| Method | ES forecast on exception days (\$ million) | Mean realized loss (\$ million) | Gap |
|---|---|---|---|
| Historical | 2.22 | 2.49 | 11% |
| Normal | 1.69 | 2.24 | 25% |
| EWMA | 1.48 | 1.88 | 21% |
| GARCH-Student | 2.11 | 2.27 | 7% |

All the methods **underestimate** the mean loss on hard days, but not in the same way: the normal method and EWMA are far from reality (by construction, a normal tail does not see extreme losses), while GARCH-Student comes within 7% of it. This check is approximate (the number of exceptions differs from one method to another, and a small number of very large losses dominates the mean), but it illustrates the essential idea: **we can validate the frequency while ignoring the size**.


> 📒 **Practice.** Workbook, chapter 3: exercise 3.12.

### 3.4.8 Validating a model

The backtest is only one part of **validation**, the independent assessment of a model before and during its use. Institutions entrust it to a team **separate** from the one that built it, for the same reason that we do not grade our own exam. Five classic questions structure the review.

| Question | What we check | Example in this chapter |
|---|---|---|
| **Is the concept sound?** | Are the assumptions defensible, is the theory suited to the use? | Is normality reasonable for a portfolio whose kurtosis is 20.3? |
| **Are the data reliable?** | Quality, representativeness, estimation period | A calm window underestimates the VaR; a single recession in the macroeconomic data (3.2.4) |
| **Is the implementation correct?** | Does the code do what the documentation says? We run it again independently. | Sign convention, definition of the quantile (rank $\lceil\alpha n\rceil$), unit (\$ million) |
| **Do the results hold?** | Backtest, comparison with a competing model (*challenger*), sensitivity analysis | The table in 3.4.4, the power in 3.4.5 |
| **Is the use controlled?** | Domain of validity, limits, monitoring plan, periodic review | Figures beyond 99% are extrapolations (3.1.9, 3.3.3) |

A validation concludes with a **level of confidence** and with **limitations** or **conditions of use** (a prudence coefficient, a more frequent review, a ban on using it for a given product), never with a simple "validated" or "rejected".

### 3.4.9 Model risk

Every model simplifies, so every model is wrong. **Model risk** is the risk of losses or bad decisions caused by using a model that is wrong or wrongly used. This chapter has shown four of its faces. **Specification**: with the same data, the four methods give mean VaRs at 99% that differ by 30% between the lowest and the highest (the gap divided by their average). **Estimation**: a tail figure comes with a wide confidence interval (3.1.9), and a parameter such as $\xi$ can overturn the conclusion (3.3.3). **Implementation**: a reversed sign, a confused unit, a misaligned window give a figure that is wrong but plausible. **Use**: a default model estimated on calm periods and used for a severe scenario (3.2.4).

We do not eliminate model risk, we **manage** it: with an **inventory** of all the models, with their owner, their purpose and their level of importance; with a deeper validation for high-stakes models; with **competing** models (if two reasonable models diverge, the gap is a measure of model risk); with explicit **prudence margins**; and with documentation that allows a third party to redo the calculation. The first defense against model risk is still a clear head: **a risk figure is always conditional on a model**.

> ✅ **Key takeaways.**
> - The VaR backtest checks two properties of the exceptions: their **frequency** (Kupiec) and their **independence** (Christoffersen).
> - On our data, only GARCH-Student passes both tests; even it fails under stress (it is exceeded too often when the regime switches).
> - The **power** of the tests is low: one year of data cannot tell 1% from 2%; the traffic light classifies, it does not prove.
> - Backtesting the ES is more delicate than backtesting the VaR; a basic check shows that all the methods underestimate extreme losses.
> - **Validation** is an independent process in five questions (concept, data, implementation, results, use); **model risk** is managed with an inventory, competing models, prudence margins and documentation.


## Chapter 3 summary

You can now:

- **define** a portfolio loss, a **VaR** (quantile at level $\alpha$, with its horizon and its sign convention) and an **expected shortfall** (average loss beyond the VaR), and **compute** them with the normal distribution ($\mu+\sigma z_\alpha$, proved), from history, by simulation and with changing volatility (EWMA, GARCH);
- **prove** that the VaR is not subadditive (two loans with a 4% default probability) whereas the ES is, and **measure the uncertainty** of a tail figure with the bootstrap;
- **scale** a horizon with the square-root rule, knowing its conditions (independent losses);
- **design** a stress test: sensitivities, historical and hypothetical scenarios, a macroeconomic scenario linked to defaults by a logit model, a rate shock (duration, convexity, full revaluation), a **reverse** stress test, and **explain** why correlations rise in a crisis;
- (optionally) **measure** an operational risk by frequency × severity, recognize the instability of a quantile at 99.9%, **allocate** the risk of a portfolio (Euler contributions), and read a **liquidity cushion**;
- (optionally) **backtest** a VaR (Kupiec, Christoffersen, traffic light), know the low power of these tests, roughly check an ES, and place the backtest within **validation** and **model risk**.

The following table summarizes **what we measured** on the simulated data of this chapter, for the \$100M portfolio:

| Question | Result | What to remember |
|---|---|---|
| One-day VaR at 99% | historical \$2.04M; normal \$1.59M; historical ES \$2.94M | the normal distribution underestimates the tail; the ES is 1.44 times the VaR |
| Exception rate under stress (fixed methods) | historical 10.4%, normal 12.8% | on the day we need the VaR, it is wrong by a factor of ten |
| Diversification | correlation of equities A–B 0.57 (calm), then 0.89 (stress) | it wears away when we need it most |
| Adverse macro scenario | credit loss of \$26.8M against \$6.5M in the baseline | a factor of 4.1 for a recession comparable to the one already observed |
| Reverse stress test | \$25M cushion used up by a growth of −1.1% | barely harsher than the worst recession of the sample (a \$23.0M loss) |
| Operational (➕) | VaR at 99.9% from \$206M to \$365M depending on the seed | a tail with $\xi$ close to 1 makes the extreme unstable |
| Backtest (➕) | only GARCH-Student passes Kupiec (36 exceptions for 30 expected) | still 3.8% of exceptions under stress |

The common thread of the chapter fits in one sentence: **a risk number is a conditional answer**, conditional on a level, a horizon, a method and an estimation period, and it comes with an uncertainty that must stay attached to it. The VaR describes ordinary days, the stress test the days that are not, the backtest checks that the model holds, validation asks whether we can rely on it; **none of these four approaches is enough on its own**.

> 🧭 **In practice: a list of questions to ask of any risk figure.**
> 1. At what level, over what horizon, with what sign convention?
> 2. Computed how (distribution, window, volatility) and over what period: calm, or crisis included?
> 3. With what uncertainty (interval, range between two methods)?
> 4. What does a stress scenario say about it, including a reverse one?
> 5. Does the backtest have enough power to say that it is good?
> 6. Who validated the model, with what limits of use?

> ⚠️ **An honest reminder.** The data of this chapter are **simulated**: the simulator knows the market regime, the macro-default relation and the loss distributions, which allowed us to judge the methods; in reality, this truth is never available. The macro model of 3.2 is stable by construction, the regulatory thresholds quoted (traffic light zones, ES level) are to be checked in the texts in force, and nothing here is financial or regulatory advice.

> 📒 **Practice.** Workbook, chapter 3: applications 3.1 to 3.8 (VaR and ES of the portfolio, EWMA and filtered GARCH, simulation and Student distribution, uncertainty by bootstrap, macro stress, rate shock, aggregate operational loss, complete backtest) and exercises 3.1 to 3.12.

Chapter 4 changes the point of view: these risk measures are no longer only management tools, they are **imposed** by regulatory frameworks (Basel for banks, Solvency for insurers). We will see how these texts turn a PD, an LGD or a VaR into a **capital requirement**, and what these conventions are worth.


---

# Chapter 4: Regulatory Frameworks

> "Capital is not a rainy-day reserve: it is the price of survival on the days when everything goes wrong."

The first three chapters taught you to **put a number on a risk**: a probability of default (chapter 1), an insurance price and an insurance reserve (chapter 2), an extreme loss at a given level (chapter 3). This chapter answers a question that every modeler in this field asks sooner or later: **who imposes these numbers, who checks them, and why?** A bank and a mutual insurer are not companies like any other. They hold other people's money, they promise to give it back or to pay a claim **years later**, and their failure costs a great deal to people who have no way of seeing it coming. The authorities therefore set rules: how much **capital** to hold against the risks taken, **how to measure** those risks, and **what to publish**.

The bank and the mutual insurer in this book are fictional: no entity, no regulator, and no particular country appears here. We study **international frameworks**, through their logic and their formulas: the Basel framework for banks, a Solvency II-type regime for insurers, the accounting standards IFRS 9 and IFRS 17, the principles of Takaful (insurance based on mutual sharing, compliant with Islamic finance), and the fight against money laundering. For each one the goal is the same: that you know **what the text measures, which assumptions it hides, how to compute it on an example, and what it deliberately leaves out**.

> ⚠️ **This chapter is not advice.** Nothing in this chapter is legal, accounting, or financial advice. Regulatory texts change, the way they are written into law varies from one country to another, and the numerical values we use (coefficients, thresholds, correlation matrices) are **illustrative values** or orders of magnitude, based on the state of the texts as we know it at the time of writing (2026). For any real decision, **read the text in force in your jurisdiction** and have your calculations validated by the people responsible. The same caution applies to the optional chapters.

## The path through this chapter

- **4.1 The Basel framework**: why there is regulatory capital, the three pillars, risk-weighted assets, and the **internal ratings-based formula**, proved from a one-factor model, checked by simulation, then applied to the loan portfolio of chapter 1.
- **4.2 The Solvency framework**: an insurer's "economic" balance sheet, the best estimate and the risk margin, the **solvency capital requirement** aggregated with a correlation matrix, and what this aggregation is worth.
- **4.3 Principles of Takaful**: insurance through mutual risk sharing, its two funds, its governance, and what changes (and does not change) for the modeler.
- ➕ **4.4 IFRS 17, finalized Basel III, and the national landscape**: how an insurance contract enters the accounts, a capital floor that limits internal models, and how to approach a national framework **without naming it**.
- ➕ **4.5 Takaful and Islamic finance**: the underwriting surplus, the wakala and mudaraba models compared on data, the deficit and the interest-free loan, and the usual contracts of Islamic finance.
- ➕ **4.6 Anti-money laundering and fraud analytics**: rules, graphs, anomaly detection, and supervised learning on simulated transactions, with the alert workload each one creates.

Each section can be read on its own for its main idea; the calculations reuse the models of the previous chapters without depending on them: **everything is recomputed here**.

> 📦 **Data for this chapter.** Three **simulated** sets of data, with a known truth (see the introduction to the volume): `consumer_loans.csv` (40,000 loans, 12-month default) and `recoveries.csv` (realized losses on 6,000 defaults) for bank capital; `takaful_funds.csv` (three funds followed over fifteen years: contributions, claims, management fees, investment return) for the Takaful section; `aml_transactions.csv` (110,000 transactions on 3,000 accounts), `aml_accounts.csv`, and `aml_truth.csv` for money laundering. The suspicious schemes in this last set are **programmed**, and so sharper than in reality: the performance we measure is **optimistic**, and the text says so each time.


## 4.1 The Basel framework

This section presents the international framework for supervising **banks**, known as "Basel" after the city that is home to the committee that writes it. We keep the essentials: the purpose of regulatory capital, the three-pillar structure, the way exposures are weighted, and above all **the internal ratings-based formula**, which we prove instead of taking it on trust. By the end, you will be able to compute the capital required for a loan portfolio from the **probabilities of default** (PD) of chapter 1 and the **losses given default** (LGD), and to say what that number guarantees... and what it does not.

### 4.1.1 Why regulatory capital

A bank lends money that it has borrowed, largely from its depositors. When a loan is not repaid, the loss is first absorbed by the bank's **capital** (the shareholders' money); once the capital is used up, it is the depositors and the creditors who lose. The shareholders, for their part, risk only their stake: they therefore have an interest in lending more, and with less capital, than is prudent for everyone else. **Regulatory capital corrects this incentive**: it imposes a minimum cushion, in proportion to the risks taken.

To set this cushion, we need to distinguish **two kinds of losses**.

> 💡 **Expected loss, unexpected loss.** On a loan portfolio, part of the loss is **predictable**: if 2% of the loans default each year on average, this cost is a **normal cost of doing business**, which the bank charges in the interest rate and sets aside in **provisions**. This is the **expected loss** (EL). An exceptional year does much worse than average: the gap between that year's loss and the expected loss is the **unexpected loss** (UL). Provisions cover the EL; **capital covers the UL**, up to a chosen confidence level.

An example worked by hand. A bank holds 1,000 loans of \$1,000 each. Each loan has a 2% probability of default over the year, and when a loan defaults, 50% of the exposure is lost on average. The expected loss is $1{,}000 \times 1{,}000 \times 0.02 \times 0.5 = 10{,}000$ dollars. But if the economy turns and 4% of the loans default, the loss is $1{,}000 \times 1{,}000 \times 0.04 \times 0.5 = 20{,}000$ dollars. The extra \$10,000 cannot be charged to customers after the fact: the bank must **already have it in reserve**. The regulator says how much: "the capital that is enough in 999 years out of 1,000", which is a quantile of the loss distribution, exactly the subject of section 3.1. The regulatory capital of banks is thus a **value at risk at 99.9% over one year, minus the expected loss**.

### 4.1.2 The three pillars and the ratios

The framework rests on three pillars.

- **Pillar 1: minimum capital requirements** for three risks: **credit** (borrowers do not repay), **market** (asset prices move), and **operational** (errors, fraud, outages; section 3.3). It sets formulas.
- **Pillar 2: supervisory review.** The bank assesses its own total capital need, **including the risks that Pillar 1 does not see** (concentration, interest rate risk in the banking book, model risk); the supervisor reviews this assessment and can ask for more.
- **Pillar 3: market discipline.** The bank **publishes** its exposures, its ratios, and its methods, so that creditors and analysts can judge.

The requirement is measured by a **ratio**: capital divided by **risk-weighted assets** (RWA). The table gives the orders of magnitude of the international framework; each country can make them stricter when it writes them into law.

| Item | Standard value | How to read it |
|----------------|----------------|--------------------------------|
| Common Equity Tier 1 (CET1) / RWA | at least 4.5% | shares and reserves: the best quality |
| Tier 1 capital / RWA | at least 6% | CET1 plus certain hybrid instruments |
| Total capital / RWA | at least 8% | plus lower-ranking instruments |
| Capital conservation buffer | 2.5% of RWA in CET1 | above the minimum; otherwise, restrictions on distributions |
| Countercyclical buffer | 0 to 2.5% of RWA, set by each country | built up when credit is booming |
| Leverage ratio | at least 3% (Tier 1 / total **unweighted** exposures) | a guardrail against overly optimistic models |
| Liquidity coverage ratio, 30 days (LCR) | at least 100% (liquid assets / net cash outflows over 30 days of stress) | survive a month of panic |
| Net stable funding ratio (NSFR) | at least 100% (available / required stable funding) | do not fund long with short |

With the conservation buffer, the bank must therefore aim for a CET1 of at least $4.5 + 2.5 = 7\%$ of its RWA, and a total of at least $8 + 2.5 = 10.5\%$. For \$100M of RWA, that makes \$10.5M of capital. The modeler's whole job is therefore to **compute the denominator**, the RWA, and to show that this calculation is right.

### 4.1.3 Risk-weighted assets

A claim of \$100 does not carry the same risk with every borrower. The framework multiplies the exposure by a **risk weight** to obtain the RWA. Two families of methods coexist.

**The standardized approach.** The weights are set by the text, by exposure class: for example a weight of **75%** for retail customers (an order of magnitude from the historical standardized approach), 100% for an unrated company, a lower weight for well-secured residential property. It is simple, and comparable from one bank to another, but **blind to the actual profile of the portfolio**: a very low-risk loan and a high-risk loan in the same class weigh the same.

**The internal ratings-based approach** (IRB). The bank estimates the risk parameters itself with its own models, after approval by the supervisor, and **the text supplies the formula** that turns them into capital. There are two levels: in the **foundation** approach, the bank estimates only the PD; in the **advanced** approach, it also estimates the LGD and the exposure at default (EAD; section 1.5). Here we meet again the three parameters of chapter 1, which become the inputs of a regulatory formula:

$$\text{RWA}=12.5\times K\times \text{EAD}, \qquad \text{minimum capital} = 8\%\times \text{RWA} = K\times\text{EAD}.$$

The factor 12.5 is simply the inverse of 8%. A risk weight of 100% therefore corresponds to $K=8\%$. It remains to find $K$.

### 4.1.4 The IRB formula, proved

The formula for $K$ is not arbitrary: it follows from a **one-factor model** due to Vasicek, which we now derive. Take a large portfolio of similar loans, with the same PD, the same LGD, and the same exposure.

> 📐 **Proof: from Vasicek to the IRB formula.**
> 1. Each borrower $i$ has a standardized "asset value" $X_i = \sqrt{\rho}\,Z + \sqrt{1-\rho}\,\varepsilon_i$, where $Z\sim\mathcal N(0,1)$ is a **systematic factor** common to all (the state of the economy) and the $\varepsilon_i\sim\mathcal N(0,1)$ are shocks **specific** to each borrower, all independent. The parameter $\rho$ is the **asset correlation**: the larger it is, the more defaults happen together.
> 2. Borrower $i$ defaults if $X_i \le c$, with $c=\Phi^{-1}(\mathrm{PD})$: this does give $P(X_i\le c)=\mathrm{PD}$.
> 3. **Conditionally** on $Z=z$, defaults are independent, with probability
> $$p(z)=P(X_i\le c\mid Z=z)=\Phi\!\left(\frac{\Phi^{-1}(\mathrm{PD})-\sqrt{\rho}\,z}{\sqrt{1-\rho}}\right).$$
> 4. For a **very granular** portfolio (many small loans), the law of large numbers, conditional on $Z$, says that the **proportion of defaults equals $p(Z)$**: only the systematic risk is left. The loss rate is $\text{LGD}\times p(Z)$.
> 5. The function $p$ is **decreasing** in $z$: the loss is large when $Z$ is small. The quantile of level $q$ of the loss therefore corresponds to $z=\Phi^{-1}(1-q)=-\Phi^{-1}(q)$:
> $$\text{loss}_q=\text{LGD}\;\Phi\!\left(\frac{\Phi^{-1}(\mathrm{PD})+\sqrt{\rho}\,\Phi^{-1}(q)}{\sqrt{1-\rho}}\right).$$
> 6. We subtract the expected loss $\text{LGD}\times\text{PD}$ (since $E[p(Z)]=\mathrm{PD}$), and with $q=99.9\%$ we obtain
> $$\boxed{K=\text{LGD}\left[\Phi\!\left(\frac{\Phi^{-1}(\mathrm{PD})+\sqrt{\rho}\,\Phi^{-1}(0.999)}{\sqrt{1-\rho}}\right)-\mathrm{PD}\right]}$$

The regulatory text imposes the value of $\rho$, which depends on the exposure class. For **other retail exposures**, the correlation goes from 16% (very low PD) to 3% (high PD) according to the formula $\rho=0.03\,w+0.16\,(1-w)$, with $w=(1-e^{-35\,\mathrm{PD}})/(1-e^{-35})$: very good borrowers are assumed to be more sensitive to the economy than borrowers who are already fragile, whose default is mostly due to individual causes. Residential mortgages have a fixed correlation of 15%, and revolving retail exposures 4%. For **corporates**, $\rho$ varies from 12% to 24% (with a constant of 50 instead of 35) and the formula adds a **maturity adjustment**: $K$ is multiplied by $\frac{1+(M-2.5)\,b}{1-1.5\,b}$ with $b=(0.11852-0.05478\ln \mathrm{PD})^2$, because a long claim is more exposed to a rating downgrade. There is no maturity adjustment for retail, and it is the **"other retail exposures"** formula that we will use for our consumer loans.

Let us check the proof instead of believing it. For a PD of 6%, the retail correlation is $\rho\approx 4.6\%$. We simulate 500,000 "years": in each one, a factor $Z$ is drawn, then the number of defaults among 50,000 loans. The loss rate (with an LGD of 100%, to isolate the mechanism) is then a random variable whose 99.9% quantile we can read.

```text
asset correlation rho       : 0.0459
simulated mean loss         : 0.06 (PD = 0.06 )
simulated 99.9% quantile    : 0.1823
99.9% quantile, by formula  : 0.1804
capital K, simulated/formula: 0.1223 / 0.1204
99.9% quantile by number of loans: {100: 0.22, 1000: 0.184, 10000: 0.181}
```

The simulation gives a quantile of 0.182 against 0.180 from the formula: the 1% gap comes from the **finite** size of the portfolio (50,000 loans, not infinitely many) and from simulation noise. The IRB formula is therefore exactly the quantile of an infinitely granular portfolio. This assumption has a cost: on a portfolio of 100 loans, the same quantile is about 0.220; it is 0.184 for 1,000 loans and 0.181 for 10,000. **The formula ignores concentration**: it assumes that the risk specific to each borrower is perfectly diluted. This is one of the reasons Pillar 2 exists.

![Simulated distribution of the loss rate of a homogeneous portfolio (PD 6%, asset correlation 4.6%). The expected loss is the mean of the distribution; the capital K covers the gap up to the 99.9% quantile.](figures/ch04-vasicek-loss.png)


> 📒 **Practice.** Workbook, chapter 4: application 4.2 (simulate the 99.9% quantile and play with granularity) and exercises 4.1 to 4.3 (the formula by hand).

### 4.1.5 Applying the formula to a loan portfolio

Let us go back to the 20,000 consumer loans of chapter 1 (one half of the sample, on which a logistic regression estimated on the other half predicted one PD per loan). The exposure at default is taken as 70% of the initial amount (an average balance), and the LGD is the average of the realized losses in `recoveries.csv`, that is 46%. A single call computes the capital of each loan:

```python
pf["k"] = k_retail(pf["pd"], LGD)             # capital per dollar of exposure, "other retail exposures" formula
pf["rwa"] = 12.5 * pf["k"] * pf["ead"]        # risk-weighted assets
```

The portfolio holds \$135.5M of exposure, with an average PD of 5.8%. Here is what the three measures say.

```text
exposure at default ($ million)               : 135.5
expected loss EL ($ million | % of EAD)       : 4.47 | 3.3
loss actually suffered ($ million)            : 4.3
IRB capital K x EAD ($ million | % of EAD)    : 7.44 | 5.49
IRB RWA ($ million | average weight)          : 93.0 | 68.6 %
standardized RWA at 75% ($ million)           : 101.6
capital at 8%: IRB / standardized ($ million) : 7.44 / 8.13
```

The expected loss is \$4.47M (3.3% of the exposure); on this portfolio, the loss actually suffered is \$4.30M, very close to the forecast (the model's PD is well calibrated, a point from chapter 1). **The IRB capital** is \$7.44M, or 5.5% of the exposure: this is the unexpected loss that the bank must be able to absorb on top. The average risk weight is 68.6%, **below** the 75% of the standardized approach: the RWA are \$93.0M instead of \$101.6M, and the capital at 8% is \$7.44M instead of \$8.13M. This 8.5% advantage is the **benefit of the internal model**: the bank has invested in measuring its risk, and the regulator rewards it, provided that it proves its PDs hold up (sections 1.3 and 3.4).

Three lessons stand out from the numbers.

1. **Expected loss and capital are not the same thing.** The expected loss (3.3%) is smaller than the capital (5.5%), but of the same order. Both have to be paid for: the first in the price of credit and the provisions, the second in the cost of capital.
2. **Capital rises with the PD, but much more slowly.** Multiplying all the PDs by 1.5 takes the expected loss from 3.3% to 4.95% (+50%) but the capital from 5.5% to 6.0% (+9%); with a factor of 2, the expected loss doubles (6.5%) while the capital gains only 15% (6.3%). This is the consequence of the correlation, which **decreases** with the PD: a riskier borrower is less correlated with the others. The sum "expected loss + capital" rises by 24%, then by 46%, and most of this increase comes from the expected loss: a deterioration of the portfolio is paid for mainly in provisions.
3. **The effect of the LGD is proportional.** Capital is 3.6% of the exposure with an LGD of 30%, 5.5% with 46%, and 7.2% with 60%: an error on the LGD is passed on in full. Hence the importance of recovery models and of the **requirement for a downturn LGD**: recovery losses are heavier **when** defaults are numerous, which the formula does not say.


Our heterogeneous portfolio (5.49% of capital) is very close to a "homogeneous" portfolio in which every loan has the average PD (5.52%). The shape of $K$, which rises quickly at very low PDs and then flattens, could have suggested a larger gap; here, the two effects (very safe loans with a high correlation, risky loans with a low correlation) almost cancel out.

![Risk weight (capital × 12.5) as a function of the PD, for an LGD of 45%. The corporate curve lies above the retail curve: a higher correlation, plus the maturity adjustment (M = 2.5 years).](figures/ch04-risk-weights.png)


> 📒 **Practice.** Workbook, chapter 4: application 4.1 (the IRB capital of a portfolio, from PD to risk weight) and exercises 4.4 to 4.5.

### 4.1.6 What the formula assumes, and where it goes wrong

IRB capital is a **very precise number resting on very strong assumptions**. Here they are, with the chapter that puts them to the test.

- **A single factor.** All correlations go through one factor $Z$. A real economy has different sectors, regions, and cycles; a portfolio concentrated in one sector is riskier than the formula says (Pillar 2).
- **An imposed correlation.** The text sets $\rho$; the true correlation of your portfolio is unknown, and it typically rises in a crisis (which is what the stress regime of the volume's simulated returns, `market_returns.csv`, does). A correlation of 4.6% instead of 8% does not give the same loss at the 99.9% quantile.
- **A "through-the-cycle" PD.** The formula assumes an average PD over the economic cycle; if your model predicts an **instantaneous** PD (*point in time*) that climbs in a recession, the capital required **rises just when capital is scarce**: this is **procyclicality**. The countercyclical buffer and smoothed PDs are responses to it. Application 4.3 of the workbook measures it on the 80 quarters of `macro_default_rates.csv`.
- **An infinitely granular portfolio.** We have seen that 100 loans change the quantile a lot.
- **A single horizon and a single level.** 99.9% over one year is a convention. A quantile says nothing about the loss **beyond** it: this is the limitation of value at risk that the expected shortfall of section 3.1 corrects.
- **Estimated parameters.** PD, LGD, and EAD are estimates with their own uncertainty; capital inherits it (a 20% error on the LGD is a 20% error on the capital). Their **validation** (PD calibration, backtesting) is a requirement of the framework: section 1.3 and section 3.4.

> 📒 **Practice.** Workbook, chapter 4: application 4.3 (the procyclicality of capital, measured over 80 quarters).

> ⚠️ **Pitfall.** Saying "our capital is \$7.4M, so we are 99.9% safe" is wrong. What it means is that **if the one-factor model is exact, with these PDs, these LGDs, and these correlations**, the loss will exceed the sum "expected loss + capital" in only one year out of a thousand. Each "if" is a source of model risk. The regulator knows this; that is why the framework adds **floors** (section 4.4), a **leverage ratio** that depends on no model, and Pillar 2.

> ✅ **Key takeaways.**
> - Capital covers the **unexpected loss** (99.9% quantile minus expected loss); provisions cover the expected loss.
> - $\text{RWA}=12.5\,K\,\text{EAD}$ and the minimum capital is 8% of the RWA (plus the buffers).
> - The IRB formula is the quantile of an infinitely granular portfolio in a **one-factor model**: $K=\text{LGD}\,[\Phi((\Phi^{-1}(\mathrm{PD})+\sqrt\rho\,\Phi^{-1}(0.999))/\sqrt{1-\rho}) - \mathrm{PD}]$; it can be proved, and checked by simulation.
> - On our loan portfolio: expected loss 3.3%, capital 5.5%, risk weight 68.6% against 75% in the standardized approach.
> - Capital rises more slowly than the PD, is proportional to the LGD, and depends on the imposed correlation: a precise number, strong assumptions.


## 4.2 The Solvency framework

An insurer is not a bank. It collects premiums **before** it knows the cost of what it has promised, and it pays some claims **ten years** later. Its debts are not deposits but **commitments to policyholders**, whose value depends on probability distributions (chapter 2). The regimes that supervise insurers take this difference into account. We take as our reference the so-called "Solvency II-type" regimes, originally designed for a large regional group of countries and used as a model elsewhere: they are **risk-based**, and it is their logic that we want to understand. By the end of this section, you will be able to build an **economic balance sheet**, compute a **risk margin** and a **solvency capital requirement** (SCR) by aggregating modules, and discuss what that aggregation is worth.

### 4.2.1 Three pillars, as for banks

The structure recalls that of the Basel framework (section 4.1), but the content is that of insurance.

- **Pillar 1: quantitative requirements.** How to value the **technical provisions**, which **own funds** are admissible, and how much is needed: a **solvency capital requirement** (SCR) and a lower threshold, the **minimum capital requirement** (MCR).
- **Pillar 2: governance and supervision.** A risk management system, four **key functions** (risk management, compliance, internal audit, actuarial function), and an internal assessment of risks and solvency, the **ORSA** (*own risk and solvency assessment*), which looks forward and includes stress scenarios (section 3.2).
- **Pillar 3: transparency.** **Reports** to the supervisor (periodic quantitative statements) and a public report on solvency and financial condition.

The founding principle is that of **economic valuation**: everything is valued **at market value or at a value consistent with the market**, commitments included, and risk is measured by the loss of **own funds** that is possible over one year.

### 4.2.2 The economic balance sheet

In the traditional accounting balance sheet, assets and reserves are recorded at prudent, often historical, values. In the **economic balance sheet**, assets are at market value and commitments at the **present value of expected future cash flows**, plus a margin for risk. Own funds are what is left:

$$\text{own funds} = \text{assets} - \text{technical provisions} - \text{other liabilities},$$

$$\text{technical provisions} = \text{best estimate} + \text{risk margin}.$$

For our fictional mutual insurer, suppose \$1,270M of assets, a best estimate of \$900M, and a risk margin that we compute below (\$36.5M); with no other liabilities, own funds amount to $1{,}270 - 900 - 36.5 = 333.5$ million dollars. The question of Pillar 1 is whether \$333.5M is **enough**.

Not all own funds are equal. The regime sorts them into three **tiers** according to their ability to absorb a loss, including in a winding-up: tier 1 (share capital, reserves: the best quality), tier 2 (long-term subordinated debt), tier 3 (for example deferred tax assets). **Quantitative limits** prevent the SCR from being covered with lower-quality items; we ignore them, and speak of "eligible own funds" without distinguishing the tiers.

### 4.2.3 Best estimate and risk margin

The **best estimate** is the **probability-weighted average** of future cash flows, discounted with a risk-free yield curve. Neither the central scenario nor a prudent scenario: the **expected value**. An example worked by hand, on a line of business in run-off. Three scenarios of claim payments over three years (in \$ million):

| Scenario | Probability | Year 1 | Year 2 | Year 3 |
|---|---|---|---|---|
| Favorable | 50% | 60 | 30 | 10 |
| Central | 30% | 70 | 40 | 15 |
| Adverse | 20% | 90 | 60 | 30 |
| **Expected cash flow** | | $0.5\cdot60+0.3\cdot70+0.2\cdot90=69$ | $39$ | $15.5$ |

With a discount rate of 2%, the best estimate is $69/1.02+39/1.02^2+15.5/1.02^3\approx 119.7$ million dollars, whereas the favorable scenario alone would give \$97.1M. This reserve is exactly what the methods of chapter 2 look for (chain ladder, Mack, bootstrap: section 2.5): chain ladder provides an **expected value** of future payments, the bootstrap their **dispersion**.

The **risk margin** pays a hypothetical buyer who would have to **carry the portfolio until it has run off**: the buyer must tie up capital while the commitments run off, and this capital has a cost. It is computed with the **cost of capital** method:

$$\text{RM}=c\sum_{t\ge0}\frac{\text{SCR}_t}{(1+r_{t+1})^{t+1}},$$

where $\text{SCR}_t$ is the capital required for the portfolio remaining at date $t$ and $c$ is the cost-of-capital rate, set by the text (6% in the regime's original calibration, a value that later revisions have lowered; to be checked in the text in force). Suppose the capital required for the mutual insurer's portfolio declines over five years as 100%, 70%, 45%, 25%, and 10% of its initial level (\$253.8M, computed just below), with discounting at 2%. The discounted sum is $253.8\times2.399\approx 608.9$, and the risk margin is $0.06\times608.9\approx 36.5$ million dollars. The more slowly the portfolio runs off, the larger the margin: **long-tail lines cost more in risk margin**.

### 4.2.4 The solvency capital requirement

The SCR is calibrated so that the insurer **survives, with a probability of 99.5%, a one-year shock**: it is the value at risk at 99.5% over one year of the own funds (section 3.1). Computing a quantile of the overall result would require a full internal model; the **standard formula** proceeds **module by module** and then aggregates.

Each module measures the loss of own funds that a calibrated shock would cause: **market** (equities, interest rates, property, credit spreads, currencies), **counterparty default** (reinsurers, banks), **life underwriting**, **health underwriting**, **non-life underwriting** (premiums and reserves, catastrophes). In our example, the charges are, in \$ million: market 110, default 20, life 30, health 45, non-life 140. Their sum is \$345M, but the modules are not **perfectly correlated**: a storm has nothing to do with a bad year on the stock market. We therefore aggregate them with a **correlation matrix** $R$:

$$\text{BSCR}=\sqrt{\sum_{i,j} R_{ij}\,\text{SCR}_i\,\text{SCR}_j}=\sqrt{c^\top R\,c}.$$

Here is the example matrix (values of the order of those in the standard formula, **given as an illustration**; for example, the original standard formula uses 0, not 0.5, between health and non-life, to be checked in the text in force):

| | market | default | life | health | non-life |
|---|---|---|---|---|---|
| market | 1 | 0.25 | 0.25 | 0.25 | 0.25 |
| default | 0.25 | 1 | 0.25 | 0.25 | 0.5 |
| life | 0.25 | 0.25 | 1 | 0.25 | 0 |
| health | 0.25 | 0.25 | 0.25 | 1 | 0.5 |
| non-life | 0.25 | 0.5 | 0 | 0.5 | 1 |

A calculation by hand on **two** modules makes the formula concrete: market (110) and non-life (140), correlation 0.25. We obtain

$$\sqrt{110^2+140^2+2\times0.25\times110\times140}=\sqrt{12{,}100+19{,}600+7{,}700}=\sqrt{39{,}400}\approx198.5$$

million dollars, against a sum of \$250M: **diversification** removes \$51.5M. With the five modules, the calculation takes one line.


```python
charges = np.array([110, 20, 30, 45, 140.])         # $ million: market, default, life, health, non-life
bscr = aggregate(charges, corr)                      # square root of c' R c
```

The result is a basic SCR of \$241.8M for a sum of \$345M: diversification removes **\$103.2M**, almost 30%. We add the capital for **operational risk** (\$12M here); the full text would also include an adjustment for the loss-absorbing capacity of technical provisions and deferred taxes, which we leave out: the **SCR is \$253.8M**. The **solvency ratio** is the ratio of eligible own funds to the SCR: $333.5/253.8 \approx 131.4\%$. Above 100%, the requirement is met; below, the supervisor asks for a recovery plan.

![From the total of the modules to the solvency capital requirement: diversification between modules removes about 30% of the sum of the charges; operational risk is added on top. The line marks the eligible own funds of the fictional mutual insurer.](figures/ch04-scr-waterfall.png)


> 📒 **Practice.** Workbook, chapter 4: application 4.4 (aggregate the modules and measure diversification) and exercise 4.6 (an SCR with three modules, by hand).

### 4.2.5 What is aggregation by correlations worth?

The square root of a quadratic form is not arbitrary: it is **exact** in one precise case.

> 📐 **When the aggregation formula is exact.** If the losses of the modules follow a **multivariate normal** distribution, with correlations $R$ and standard deviations $\sigma_i$, the total loss is normal, with standard deviation $\sqrt{\sigma^\top R\,\sigma}$. Its 99.5% quantile is $z\sqrt{\sigma^\top R\,\sigma}$ with $z=\Phi^{-1}(0.995)\approx2.576$. Now the charge of each module is its own 99.5% quantile: $\text{SCR}_i=z\,\sigma_i$. So the quantile of the total loss is $\sqrt{c^\top R\,c}$ with $c_i=z\sigma_i$, which is exactly the aggregation used in the standard formula.

But insurance risks are not normal. To measure the gap, we simulate the five modules under three assumptions, **forcing each one to have the same stand-alone charge** (the same 99.5% quantile, hence the same 110, 20, 30, 45, 140):

```text
standard formula (square root of c' R c)      : 241.8
normal margins, Gaussian copula               : 242.1
skewed margins, Gaussian copula               : 220.1
normal margins, Student t copula              : 260.9
```

Under the normal assumption, the simulation (\$242.1M) recovers the formula (\$241.8M), up to simulation error. With **skewed** margins (as claims are), the total loss at the 99.5% quantile is **smaller**: \$220.1M. The large losses of each module are rare and do not happen at the same time, and the formula would be **conservative**. But with **tail dependence** (a Student t copula with 4 degrees of freedom, which makes the modules **collapse together** in extreme situations), the loss rises to \$260.9M: the formula would be **too low**, by about 8%. The aggregation formula is **neither conservative nor imprudent by nature**; that depends on the tails and on tail dependence, which linear correlation does not measure (copulas: Volume II, section 6.6; subadditivity of value at risk: section 3.1).

> 📒 **Practice.** Workbook, chapter 4: exercise 4.8 (the total loss as a function of the copula's degrees of freedom).

This is precisely the reason for **internal models**: an insurer who believes that its portfolio has a profile very different from the one the standard formula was calibrated on can propose its own model, subject to the supervisor's approval and to validation requirements (section 3.4). An internal model is richer, but it carries additional **model risk**.

### 4.2.6 MCR, intervention levels, and ORSA

The **MCR** is a lower threshold: below it, the insurer's license is at stake. It is computed with a simpler linear formula, bounded by a corridor of **25% to 45% of the SCR** (and by an absolute floor), which here gives a range of \$63.5M to \$114.2M. The intervention levels are gradual:

| Situation | Typical consequence |
|----------------|----------------------------------------|
| Own funds ≥ SCR | normal situation, routine supervision |
| MCR ≤ own funds < SCR | recovery plan to be submitted to the supervisor within a short deadline |
| Own funds < MCR | the most severe measures: restrictions on business, withdrawal of the license if the situation does not recover |

Back to our mutual insurer. A market shock of \$100M on its assets brings own funds down to \$233.5M and the ratio to **92%**: the SCR is breached, the MCR is not. A shock of \$150M brings the ratio down to **72%** (own funds, \$183.5M, stay above the MCR corridor). The role of the **ORSA** is precisely **not to wait for the crisis**: the mutual insurer computes these shocks beforehand, with scenarios specific to its portfolio (section 3.2), tells the supervisor what it would do (reduce risk, raise capital, buy reinsurance: chapter 6), and checks that its actual risk profile is consistent with the assumptions of the standard formula.

> 📒 **Practice.** Workbook, chapter 4: application 4.5 (risk margin by run-off pattern, ratio after shocks) and exercise 4.7 (a risk margin by hand).

> ⚠️ **Pitfall: a ratio is a quotient.** A ratio of 131% can fall because own funds fall **or** because the SCR rises (the same market shock worsens both). Always track the two terms, and remember that own funds depend on a **best estimate** that chapter 2 showed to be uncertain: a reserve underestimated by 5% gives the ratio points it does not deserve.

> ✅ **Key takeaways.**
> - A Solvency II-type regime is based on an **economic balance sheet**: assets at market value, technical provisions = **best estimate** (discounted expected value) + **risk margin** (cost of capital on the future capital required).
> - The **SCR** is the loss of own funds at **99.5% over one year**; the standard formula computes modules and aggregates them with $\sqrt{c^\top R\,c}$ (here: \$345M in total, \$241.8M aggregated, \$253.8M with operational risk).
> - The aggregation is exact for **normal** losses; for skewed losses it can be conservative, for dependent tails it can fall short. An **internal model** or a margin of judgment answers this limitation, at the price of model risk.
> - The ratios have **intervention levels** (SCR, then MCR); the ORSA makes the insurer examine **before** the crisis what it would do.
> - Chapters 2 and 3 are the **inputs** of this framework: reserves (2.3, 2.5), risk measures (3.1), scenarios (3.2), validation (3.4).


## 4.3 Principles of Takaful

**Takaful** is a form of insurance designed to respect the principles of Islamic finance. The Arabic word means **mutual guarantee**: people commit to helping one another when a loss occurs, by means of a common fund. This section presents the principles, the two-fund structure, the governance, and what changes for the modeler. It requires no religious knowledge: we describe an **organization** and its financial consequences, as professional texts and operators describe them, while pointing out that **practices vary from one country, one school of law, and one supervisory board to another**.

### 4.3.1 Why a "different" insurance

Three prohibitions structure Islamic finance, and the first two bear directly on conventional insurance as specialists in this law understand it.

- ***Riba***: interest, that is, a gain drawn from the mere lending of money. A large part of a conventional insurer's investments (bonds, interest-bearing deposits) is therefore ruled out.
- ***Gharar***: excessive uncertainty about the object or the price of an exchange. In conventional insurance, the policyholder pays a certain premium against an uncertain compensation, which is analyzed as an exchange tainted by uncertainty.
- ***Maysir***: gambling, that is, a gain that depends only on luck.

Takaful responds by **changing the nature of the contract**. Participants do not **sell** a risk to a company; they **pay a contribution**, understood as a **donation** (*tabarru'*) to a common fund, meant to compensate those among them who suffer a loss. The uncertainty is no longer that of a commercial exchange but that of an **act of mutual help**; the company that manages the fund is not the insurer but an **operator** paid for its management. The money is invested in compliant assets (no interest, no prohibited activities).

### 4.3.2 Two funds, two logics

The whole mechanism rests on keeping two pools of assets separate.

![The two funds of Takaful. The participants' contributions feed the participants' fund, which pays the claims; the operator is paid for its management and, when there is a deficit, advances an interest-free loan.](figures/ch04-takaful-funds.png)


- The **participants' fund** receives the contributions, pays the claims, holds the technical reserve, and receives the income from its investments. **It belongs collectively to the participants**: the operator is neither its owner nor its debtor.
- The **operator's fund** (or shareholders' fund) holds the capital of the management company. The operator receives a **remuneration**: an agency fee (**wakala**, from the word for "mandate"), a share of the investment profit (**mudaraba**, a partnership in which one side brings the capital and the other the work), or a combination of the two (hybrid model). Section 4.5 details these models and computes them on data.

What happens when the participants' fund is no longer enough, that is, when claims exceed the contributions and the reserve? In the most common model, **participants are not called on to pay more** (other arrangements exist, depending on the operator): the operator advances the fund an **interest-free loan** (*qard hasan*), repaid out of future surpluses. And when the fund produces a surplus? It goes back **to the participants**, as a reduction in the contribution or as a distribution, or it is kept in reserve, according to the operator's rules as approved by its supervisory board; **never directly to the operator**, as it would to a commercial insurer that keeps the underwriting result.

A minimal calculation helps fix ideas. A fund receives 1,000 of contributions and pays 700 of claims. With a wakala model at 20%, the operator takes 200; the **underwriting surplus** is $1{,}000-700-200=100$ (before investments), shared between participants and reserve. If the claims had been 850, the deficit would be 50: the operator lends 50 to the fund, which will repay it out of its future surpluses.

### 4.3.3 Sharia governance and investments

For a product to be recognized as compliant, a **Sharia supervisory body** (a board of scholars in Islamic law) approves the **contracts**, the **marketing documents**, the **investment policy**, and the **rules for sharing the surplus**; an **audit** then checks that they are applied. Investments are **screened**: no interest-bearing debt, no excluded sectors (alcohol, gambling, weapons, depending on the standards adopted), with **thresholds** on the level of debt and the share of non-compliant income. These thresholds **vary with the standards** each operator follows: we quote none of them.

**Reinsurance** has its equivalent, **retakaful**: a Takaful operator protects itself with a retakaful operator, with the same sharing logic.

### 4.3.4 Comparing commercial insurance, mutual insurance, and Takaful

| | Commercial insurance | Mutual insurance | Takaful |
|---|---|---|---|
| Who bears the risk? | the company (shareholders) | all the members | all the participants (common fund) |
| Nature of the payment | premium (price of the risk transfer) | contribution (sometimes adjustable) | contribution (tabarru'), a donation to a fund |
| Underwriting result | goes to the shareholders | to the members (refunds, reserves) | to the participants (reduction, distribution, reserves) |
| Role of the management company | insurer | mutual insurer | operator paid for its management |
| Investments | all authorized types | all authorized types | compliant assets only |
| Specific governance | board, key functions | members' general meeting | + Sharia supervisory board and audit |
| Deficit | the insurer's capital | supplementary call or reserves | interest-free loan from the operator, repaid later |

> 💡 **What changes for the modeler, and what does not.** The **actuarial mathematics of chapter 2 applies unchanged**: we model frequency and severity, build a **pure premium**, set reserves with chain ladder, measure risk with a value at risk. What changes comes down to **three things**: *who owns the surplus* (and so who benefits from better pricing), *who bears the deficit* (and so how the operator's capital and the need for a loan are computed), and *which assets are allowed* (and so which yield curve feeds the discounting). Section 4.5 puts numbers on the first point and the second.

On the prudential side, Takaful operators are generally subject to a solvency regime, but **the way capital requirements are applied to the two funds** (does the participants' fund have its own capital? must the operator cover its deficit?) **depends on each jurisdiction**: we will say no more about it, and invite you to read the local text.

> ⚠️ **Pitfall: confusing the roles.** The operator does not own the contributions. In a simulation model, mixing the two funds (for example computing "the company's" result as contributions minus claims) amounts to describing commercial insurance. Keep **two separate accounts**, and never let the interest-free loan disappear: it is a debt of the fund to the operator.

> 📒 **Practice.** Workbook, chapter 4: exercise 4.10 (the fee level that balances the operator) and application 4.7 (compare the models on one fund).

> ✅ **Key takeaways.**
> - Takaful replaces the premium/compensation exchange with a **contribution to a common fund** (tabarru') managed by a **paid operator**; it rules out interest, excessive uncertainty, and gambling.
> - Two separate pools of assets: the **participants' fund** (contributions, claims, surplus) and the **operator's fund**; a deficit is filled by an **interest-free loan**, a surplus goes back to the participants or to the reserves.
> - A **Sharia body** approves contracts and investments; investments are screened.
> - For the modeler, the **actuarial technique is identical**; the difference lies in who owns the surplus, who covers the deficit, and which assets are allowed.
> - Actual practices vary: read the local text and the opinion of the local governance body.


## 4.4 ➕ Going further: IFRS 17, finalized Basel III, and the national landscape

> 🧭 **Optional section.** It extends sections 4.1 and 4.2 with three pieces of the landscape: how an insurance contract **enters the accounts** (IFRS 17, with its counterpart IFRS 9 for banks), the **capital floor** that bounds internal models (the finalization of Basel III, sometimes called "Basel IV"), and how to **find your way in a national framework** when nobody hands you the text. As everywhere in this chapter: orders of magnitude and logic, **to be checked in the texts in force**.

### 4.4.1 IFRS 17 on one page

For years, the international accounting standard on insurance contracts (IFRS 4) let each country keep its own practices: two insurers with identical contracts could publish results that could not be compared. **IFRS 17**, applied since 2023 in the countries that follow these standards, sets a single model. Its idea is simple to state:

> 💡 **The idea of IFRS 17.** An insurer does not earn its margin **on the day it sells** the contract, but **over the time during which it provides the coverage**. At the outset, we measure what the group of contracts should cost (discounted future cash flows, plus an adjustment for non-financial risk); if the premiums exceed this cost, the difference is not an immediate profit: it is stored in a **contractual service margin** (CSM), which is **released to profit as the service is provided**. If the cost exceeds the premiums, the contract is **onerous** and **the loss is recognized immediately**.

The ingredients, in order:

- The **fulfillment cash flows**: the present value of expected future cash flows (premiums, claims, expenses; this is the best estimate of section 4.2) plus a **risk adjustment**, which pays for non-financial uncertainty (it is not computed like the risk margin of section 4.2; each insurer chooses its method and must disclose the confidence level it implies).
- The **CSM**: premium received minus fulfillment cash flows at inception. It cannot be negative.
- The **release** of the CSM by **coverage units**: a share equal to the coverage provided over the period divided by the total coverage remaining.
- A **general model** (building blocks), a **simplified premium allocation approach** (allowed in particular for coverage of one year or less), and a **variable fee approach** for contracts with direct participation.
- A **presentation** of the income statement in two tiers: an **insurance service result** (insurance revenue minus service expenses) and a **financial result**.

**Worked by hand.** A group of contracts with three years of coverage collects 100 of premiums at the start. Expected claims have a present value of 70, and the risk adjustment is 8 (to keep the calculation readable, we take a zero discount rate, which the standard obviously does not allow). The fulfillment cash flows are therefore $70+8=78$ and the initial CSM is $100-78=22$. If coverage is constant, the CSM is released in thirds: $22/3\approx7.33$ per year. Each year, the **insurance revenue** is the sum of three items: the expected claims released ($70/3\approx23.33$), the risk adjustment released ($8/3\approx2.67$), and the CSM released ($7.33$), that is $33.33$: exactly one third of the premium, as in traditional accounting. If the year's claims are as expected (23.33), the service result is $33.33-23.33=10$ every year.

What changes is the treatment of **bad news**. Suppose that the claims of the first year are 28 instead of 23.33 (an experience variance of 4.67, which hits the result **immediately**), and that at the end of the year the present value of **future** claims is revised by 6. This second variance concerns **future** service: it **adjusts the CSM** (which goes from 14.67 to 8.67) instead of going through profit or loss, and will be released over the two remaining years. The table computed below traces it.

```text
initial CSM: 22.0 | release without surprises: 7.33 per year
insurance revenue per year (expected claims + adjustment + CSM): 33.33
 year  opening CSM (after adjustment)  CSM release
    1                           22.00         7.33
    2                            8.67         4.33
    3                            4.33         4.33
total CSM released: 16.0 = 22 - 6
onerous variant (expected claims 95): immediate loss of 3.0 ; CSM = 0
```

Year 1 takes the surprise of 4.67 straight to the result (revenue stays at 33.33 but claims expenses are 28), while the revision of 6 reduces the CSM and **spreads** its effect over years 2 and 3: the release is now only 4.33 per year instead of 7.33. Results are thus **smoothed** for future variances, but **never for past ones**. As for the onerous contract (expected claims of 95, hence fulfillment cash flows of 103 for a premium of 100), it produces a **loss of 3 on day one**, with no CSM.

> ⚠️ **Pitfall: the CSM is not a prudential reserve.** It is not there to absorb past bad news. It represents a **future**, unearned profit, and it shrinks or is used up when assumptions about the future change. A CSM that melts away is not an accounting incident: it is the signal that the pricing assumptions (chapter 2) were too optimistic.

For the modeler, IFRS 17 moves the work of projection to **groups of contracts** (by portfolio, by expected profitability, by year of issue), requires documented **discounted cash flows** and **risk adjustments**, and brings the actuarial and accounting teams closer together: the assumptions that section 2.2 uses for pricing, section 2.5 for reserving, and section 4.2 for the economic balance sheet **must now be consistent**.

### 4.4.2 IFRS 9 and how it relates to capital

**IFRS 9**, the standard that governs financial instruments (and therefore loans), requires provisions for **expected credit losses** (section 1.5): twelve months of losses for healthy loans, **lifetime losses** for those whose risk has deteriorated sharply. This "accounting expected loss" has a cousin, the **regulatory expected loss** of the IRB formula (PD × LGD × EAD). The two look alike but differ in their conventions: the first is **forward-looking and adjusted to current conditions** (*point in time*), the second is computed with **through-the-cycle** parameters, and the regulatory LGD is that of a downturn. The prudential framework **compares** the two: if accounting provisions are **lower** than the regulatory expected loss, the difference is deducted from capital; if they are higher, the excess can, within a certain limit, be added to it. Remember one rule of prudence: **do not mix the two expected losses in the same report** without saying which one you are using.

### 4.4.3 Finalized Basel III and the capital floor

After the financial crisis of 2007-2008, the framework was strengthened in stages (quality and quantity of capital, buffers, leverage ratio, liquidity ratios: section 4.1) and then **finalized** by a set of reforms sometimes nicknamed "Basel IV" in the press, whose main elements are, to our knowledge:

- a **revised standardized approach**, more risk-sensitive (weights that depend on credit quality and on the nature of the security);
- **restrictions on internal models**: some exposure classes can no longer be treated under IRB, and **floors** apply to certain parameters;
- the **removal of the 1.06 scaling factor** that Basel II applied to risk-weighted assets computed under IRB;
- an **output floor**: a bank's risk-weighted assets cannot fall below **72.5%** of what they would be under the standardized approach;
- revisions to market risk, counterparty credit risk, and operational risk, whose timetable **varies across jurisdictions**.

The floor is the easiest to illustrate. It applies to all of the bank's risk-weighted assets; to show how it works, imagine a bank specializing in the **very good borrowers** of our portfolio (those whose PD is below 2%).

```text
loans with PD < 2%: 5383 | exposure ($ million): 30.98
IRB RWA ($ million)          : 14.82 (average weight 47.8 %)
standardized RWA ($ million) : 23.23
72.5% floor ($ million)      : 16.84
RWA retained ($ million)     : 16.84 | increase due to the floor: 13.7 %
whole portfolio: IRB 93.0 | floor 73.7 -> floor not binding
```

For these 5,383 very good loans, the internal model gives an average weight of 47.8%, against 75% in the standardized approach; the 72.5% floor brings it up to $0.725\times 75\% = 54.4\%$. Risk-weighted assets go from \$14.8M to \$16.8M: the floor **raises risk-weighted assets by 13.7%** and cancels almost a quarter of the advantage of the internal model (\$2.0M out of \$8.4M). On the whole portfolio, by contrast, it plays no role (\$93.0M under IRB against a floor of \$73.7M): the portfolio mixes borrowers of very different quality, and the correlation that decreases with the PD (section 4.1) means that the internal model falls well below the standardized approach only for **good** borrowers. The floor is therefore **a policy choice**: it limits the gap between banks that use internal models and those that use the standardized approach, at the price of capital that is less sensitive to risk.

### 4.4.4 Finding your way in a national framework

Your real work will take place in a particular jurisdiction. This book deliberately names no country; it is better to give you **the questions to ask** than false certainties. In almost every country, three or four institutions share the field:

- a **banking supervisor** (often the **central bank** or a body attached to it): it licenses banks, receives their ratios, and reviews their internal models;
- an **insurance supervisor**: it licenses insurers, sets the reserving and solvency rules, and receives actuarial reports;
- a **markets authority** (financial disclosure, savings products);
- a **financial intelligence unit**, which receives suspicious activity reports (section 4.6).

> 🧭 **The modeler's list of questions.** Before modeling for a national framework, ask: (1) *Which texts apply to my entity* (bank, insurer, Takaful operator, member of a group)? (2) *Is the capital regime a version of Basel, of Solvency II, or a simpler regime based on flat ratios?* (3) *Which accounting standards apply to my accounts, and from what date?* (4) *Who validates my models, and which documents must be filed (documentation, independent validation, backtesting: section 3.4)?* (5) *Which periodic reports (ratios, actuarial reports, internal assessment), and with what deadlines?* (6) *Which reporting thresholds (cash, suspicion)?* (7) *Which specific rules apply to Takaful?*

A simple national framework (flat ratios, no internal model) does not remove your responsibility: it **moves** the model risk from the bank to the regulator, and the modeler's work toward **documentation** and **traceability**. In every case, what the supervisor expects of you fits in four words: **document, validate, version, reproduce** (Volume IV, chapter 4).

> 📒 **Practice.** Workbook, chapter 4: application 4.6 (the CSM of a group of contracts, step by step) and exercise 4.9.

> ✅ **Key takeaways.**
> - **IFRS 17**: the margin of an insurance contract is **stored** in the CSM and **released** with the service provided; a loss on an onerous contract is **immediate**; a variance about the **future** adjusts the CSM, a variance about the **past** goes through profit or loss.
> - **IFRS 9**: accounting expected loss (forward-looking) ≠ regulatory expected loss (through the cycle); do not confuse them.
> - **Finalized Basel III**: a revised standardized approach, restrictions on internal models, and a **floor at 72.5%** of standardized risk-weighted assets; in our example, it raises the risk-weighted assets of very good borrowers by 13.7% (almost a quarter of the advantage of the internal model) and plays no role on the whole portfolio.
> - You discover a national framework **by asking questions**; documentation, validation, and traceability are always required.


## 4.5 ➕ Takaful and Islamic finance: the surplus, the wakala and mudaraba models

> 🧭 **Optional section.** Section 4.3 presented the organization of Takaful. This one does the **accounts**: how the operator is paid, what becomes of the surplus, how a deficit is filled, and what this changes for each of the two sides. The parameters (20% fee, 30% of the profit, 70% of the surplus distributed) are **illustrative values**: real contracts set them differently and have them approved by their supervisory board. The section ends with an overview of the usual contracts of Islamic finance.

### 4.5.1 The underwriting surplus

The **underwriting surplus** (or underwriting result of the fund) is the difference between what the participants' fund **receives** and what it **pays out** over the year:

$$\text{surplus}=\underbrace{\text{contributions}}_{\text{in}}-\underbrace{\text{claims}}_{\text{out}}-\underbrace{\text{operator's remuneration}}_{\text{fee or profit share}}+\underbrace{\text{investment income}}_{\text{if the investments are compliant}}.$$

If the surplus is positive, it does not go to the operator: it is **shared between the participants and the reserve**. If it is negative, it is a **deficit**, which the operator fills with an interest-free loan (*qard hasan*) that it will recover from **later surpluses**, before any distribution. To simulate a fund over fifteen years, we track three variables from one year to the next: the **reserve** (surpluses set aside), the **debt** to the operator, and the **operator's result** (its remuneration minus its actual management expenses).

The data are those of `takaful_funds.csv`: three funds (family, auto, health) followed from 2010 to 2024, with, for each year, the contributions, the claims paid, the management expenses **actually incurred** by the operator (10% of contributions, for all three funds), and the investment return. Claims represent on average **73.6%** of contributions for the family fund, **78.1%** for auto, and **75.7%** for health, with year-to-year fluctuations of 4.5 to 7 points.

### 4.5.2 The wakala model: a commission on contributions

In **wakala** ("mandate"), the operator acts as an **agent** of the participants: for its management, it takes a percentage of the contributions fixed in advance. Investment income stays in the fund. For the operator, this income is **stable**: it does not depend on claims, and it exceeds its expenses if the percentage is higher than the actual cost of management (here, 20% against 10%: a margin of 10% of contributions). For the participants, it is a **certain** deduction that reduces the surplus.

The **break-even rate** for the participants is immediate: the average surplus is zero when the fee rate equals $1-\overline{\text{claims}/\text{contributions}}$, that is 26.4% for the family fund, **21.9% for auto**, and 24.3% for health (excluding investments). A rate of 20% therefore leaves the auto fund **an average margin of only 1.9 points of contributions**, far below the annual fluctuation of claims (4.5 points): the fund is in **deficit two years out of five** (6 years out of 15 in our data).

Wakala also carries an **incentive** to watch: a commission proportional to contributions rewards **growth** more than the **quality of underwriting**; some contracts add a **performance fee** on the surplus to realign interests.

### 4.5.3 The mudaraba model: a share of the investment profit

**Mudaraba** is a **partnership**: the participants bring the capital (their invested contributions), the operator brings its work and receives, as its only remuneration, **a share of the investment profit**. Here, 30% of the fund's investment income. The providers of capital give up control, but the operator shares in the **actual profit**.

The problem is one of **scale**: the investment income of a non-life insurance fund is **small** compared with management expenses, because the reserve is small relative to contributions. In the auto fund under mudaraba, this income represents on average only **1.7% of contributions**; the operator's 30% share comes to **0.5%**, against management expenses of 10%. The numbers below show it: **the operator of a pure mudaraba loses money on all three funds**. This is why mudaraba alone is mostly associated with savings products (family life insurance), where investments are the heart of the product, and why the hybrid model is found in property and health lines.

### 4.5.4 The hybrid model, the deficit, and the interest-free loan

The **hybrid** model combines the two: a **moderate** wakala for underwriting (12% here, slightly above the actual cost) and a mudaraba (30%) for investments. The operator covers its expenses with the commission, and shares in the financial performance of what it manages.

When a deficit exceeds the reserve, the operator's **interest-free loan** (qard hasan) fills the gap, and it is repaid **first** out of later surpluses. In the auto fund under wakala at 20%, this happens **twice**: \$0.1M in 2010 and \$1.5M in 2013 (a deficit of \$1.9M for a reserve of \$0.4M), repaid as early as 2014. The debt is therefore **small, but the reserve stays thin**: in 2024, the fund has only \$1.3M of reserve, less than 3% of annual contributions. That is not a cushion: it is a fragility that chapter 2 would express as a capital amount or a reinsurance need (chapter 6).

### 4.5.5 Comparing the three models on the data

Let us run the three models on each of the three funds, with the parameters above.

```text
average surplus, loans, distributed, operator (its cumulative result), and reserve in 2024: in $ million
  fund            model  average surplus  deficit years  loans  distributed  operator  reserve 2024
family       wakala 20%              2.0              1    0.0         22.0      43.2           8.1
family     mudaraba 30%              8.1              0    0.0         85.1     -40.1          36.5
family hybrid 12% + 30%              4.4              0    0.0         46.5      10.3          19.9
  auto       wakala 20%              1.0              6    1.6         14.0      75.5           1.3
  auto     mudaraba 30%             11.7              0    0.0        122.9     -71.3          52.7
  auto hybrid 12% + 30%              5.3              0    0.0         55.7      17.0          23.9
health       wakala 20%              1.7              2    0.0         21.9      60.4           3.1
health     mudaraba 30%             10.0              0    0.0        105.2     -57.9          45.1
health hybrid 12% + 30%              5.0              0    0.0         52.5      13.4          22.5
auto fund, mudaraba: investment income / contributions = 0.0166 | operator's share / contributions = 0.005
```

Three observations can be read in this table.

1. **Wakala at 20% pays the operator well** (\$43M to \$76M over fifteen years) but **leaves little for the participants**: on the auto fund, \$14M distributed in total for \$755M of contributions (1.9%), and six years in deficit.
2. **Pure mudaraba ruins the operator** (−\$40M to −\$71M over fifteen years), because its income does not cover its expenses; the participants, for their part, benefit: up to \$123M distributed on the auto fund. A contract is viable only if **both sides can survive it**.
3. **The hybrid model** is a compromise: the operator earns \$10M to \$17M, the participants receive \$47M to \$56M, and no year is in deficit. But it is not "better" in absolute terms: it is a **different sharing of risk and profit**.

![Auto fund, fifteen years: on the left, the operator's cumulative result; on the right, the cumulative amounts distributed to the participants, by model. Wakala enriches the operator and leaves little for the participants; mudaraba does the opposite; the hybrid lies between the two.](figures/ch04-takaful-models.png)


> ⚠️ **Pitfall: illustrative parameters are not prices.** The three models were compared **with fixed parameters** (20%, 30%, 12% + 30%). Change them (a wakala rate of 15% or 25%, a mudaraba share of 50%) and the winners change. The right exercise is not to pick the "best model" but to **find the parameters for which neither side systematically loses**: this is the purpose of application 4.7 of the workbook. Do not forget either that we have simulated fifteen years of **a single draw**: the operator's result is a random variable.

> 📒 **Practice.** Workbook, chapter 4: application 4.7 (look for the parameters that balance the two sides) and exercise 4.10.

### 4.5.6 An overview of Islamic finance

Takaful is only one part: Islamic banking applies the same principles to financing. Here are the most common contracts, each described in one sentence.

| Contract | Principle | What the bank bears |
|---|---|---|
| ***Murabaha*** (cost-plus sale) | the bank buys an asset and resells it to the customer at cost **plus a known markup**, payable later | the credit risk on the claim, and the risk on the asset between purchase and sale |
| ***Ijara*** (leasing) | the bank buys an asset and leases it; possibly with a purchase at the end | ownership of the asset: structural maintenance, residual value |
| ***Mudaraba*** and ***musharaka*** (partnerships) | financing of a project by profit sharing (mudaraba: the bank brings the capital; musharaka: both sides do) | part of the business risk, **including losses** |
| ***Sukuk*** | certificates representing ownership of an asset or a cash flow, paid from the income of the asset | the risk of the underlying asset, depending on the structure |

A modeler's remark. Murabaha financing sets a **markup**, not an interest rate, and its documentation, its governance, and its legal treatment are distinct. But from the point of view of **financial calculation**, an investor comparing two offers always computes a **yield**: for an asset worth \$10,000 sold for \$10,800 payable in 12 monthly installments of \$900, the yield is equivalent to about 1.2% per month, or **15.4% per year** (the calculation of an internal rate of return, which the "8%" markup hides because it applies to the initial capital and not to the outstanding balance). As for **credit risk**, it is measured in the same way: PD, LGD, and EAD (chapter 1) apply to a murabaha claim, and so does the IRB formula of section 4.1. The **difference** lies elsewhere: in the fact that **a late payment cannot be penalized with interest** (mechanisms such as charitable donations are used), which changes the calculation of the **exposure at default**, and in the difficulty of using **conventional interest rate derivatives** to hedge the risk on the markup. These points go beyond the scope of this book: consult the standards of your supervisory board.

> ✅ **Key takeaways.**
> - The Takaful surplus goes back to the participants (distribution or reserve), a deficit is filled by an **interest-free loan** repaid out of surpluses; a **fund under wakala** needs a fee rate compatible with its ratio of claims to contributions.
> - **Wakala**: stable income for the operator, a certain deduction for the participants. **Mudaraba**: a share of the investment profit, not enough to cover the expenses of a non-life fund. **Hybrid**: a compromise.
> - Over our 15 years: wakala at 20% → operator +\$43M to +\$76M, 6 deficit years on the auto fund; pure mudaraba → operator −\$40M to −\$71M; hybrid → operator +\$10M to +\$17M, no deficit.
> - A contract is viable if **both sides** can survive it; the actuarial technique remains that of chapter 2.
> - The contracts of Islamic finance (murabaha, ijara, mudaraba, musharaka, sukuk) are **modeled** with the tools of credit risk, but their **treatment** (late payment, hedging) is specific to their framework.


## 4.6 ➕ Anti-money laundering and fraud analytics

> 🧭 **Optional section.** Banks and insurers are required to **detect suspicious transactions** and report them. This is one of the areas where the modeler works most with rules written by experts, and where errors cost in both directions: a criminal who gets through, or hundreds of honest customers examined for nothing. On **simulated** transactions, we build detection by rules, by graphs, by anomalies, and then supervised, and we measure one thing above all: **how many human alerts each method costs**. The suspicious schemes in our data are programmed, hence clear-cut: the performance we measure is **much better than in reality**.

### 4.6.1 Money laundering, and what is expected of a bank

To **launder** money is to pass off as legitimate funds that come from an illegal activity. Three stages are classically described:

1. **placement**: bringing cash into the financial system (cash deposits split into small amounts);
2. **layering**: multiplying transactions to blur the origin (chains of transfers, circular transfers, shell companies);
3. **integration**: putting the funds back into the legal economy (purchases, investments).

The international framework, developed in particular by an intergovernmental body that serves as the reference, rests on a **risk-based approach**: the institution must identify its risks (customers, countries, products, channels), apply proportionate **due diligence** (knowing the customer, with enhanced due diligence for politically exposed persons and high-risk countries), **monitor** transactions, and **report** to the financial intelligence unit those it finds **suspicious** (a suspicious activity report), without telling the customer. Some countries also require every cash transaction above a threshold to be reported; we will take **\$10,000** as an illustrative threshold. The cornerstone of this framework is that **we do not judge an isolated transaction: we judge behavior over time**.

Our data set contains 110,223 transactions on 3,000 accounts over the year 2024. Among these accounts, **57** (1.9%) follow a programmed suspicious scheme:

| Scheme | Accounts | What we observe |
|----------------|------|----------------------------------------|
| **Structuring** (*smurfing*, placement) | 15 | 8 to 15 cash deposits of \$9,000 to \$9,900, within two weeks, just under the threshold |
| **Transit** (layering) | 15 | 10 to 19 small incoming transfers in three days, then an outflow of about 95% to a high-risk country |
| **Circular transfers** (layering) | 12 | groups of 4 accounts that send each other almost identical amounts in a loop (\$4,000 to \$8,000) |
| **To a high-risk country** | 15 | 6 to 13 transfers of \$2,000 to \$9,000 to two countries designated as high-risk |

Added to these are **40 legitimate businesses** that deposit a lot of cash, between \$5,000 and \$9,990 per deposit, sixty times a year: these are the **hard false positives**, as in real life, because a shopkeeper differs from a structurer only by the **rhythm** and the **concentration** of the deposits, not by their amount.


### 4.6.2 Features per account

A monitoring rule does not read a transaction: it reads the **profile of an account** over a period. The first step is therefore to go from 110,000 rows of transactions to 3,000 rows of accounts, with the measures that translate the schemes we fear: the number of cash deposits just under the threshold (between 90% and 100% of \$10,000) and their **concentration in 14 days**, the largest number of incoming transfers in 3 days, the outflows to high-risk countries and their share of the inflows.

```python
F = account_features(tx, accounts).merge(truth, on="account_id")        # one row per account
```

Choosing the features is already an act of modeling: it is where we **encode what we know** about the typologies. A feature without a time window (the yearly number of deposits under the threshold) and the same feature with a window (the maximum over 14 sliding days) do not say the same thing, as we are about to see.

### 4.6.3 Rules: fast, readable... and short-sighted

Threshold rules are written in the language of the business. Here are four of them, with a measure of their effectiveness: the number of **alerts** they raise, the **precision** (share of alerts that are true cases), and the **recall** (share of the 57 true cases that they find).

```python
r_naive   = F["n_deposits_below"] >= 5                              # 5 deposits under the threshold in the year
r_window  = F["max_deposits_below_14d"] >= 5                        # 5 deposits under the threshold in 14 days
r_transit = (F["max_transfers_in_3d"] >= 8) & (F["risk_outflow_share"] >= 0.5)
r_country = F["n_out_risk_country"] >= 4                            # at least 4 outflows to high-risk countries
```

```text
                      rule  alerts  true cases  false positives  precision  recall
      deposits below, year      54          16               38        0.3    0.28
   deposits below, 14 days      15          15                0        1.0    0.26
 burst + high-risk outflow      12          12                0        1.0    0.21
outflows to risk countries      15          15                0        1.0    0.26
   union of the last three      42          42                0        1.0    0.74
```

The result is instructive. **The rule without a window** (five deposits under the threshold in the year) raises **54 alerts for 16 true cases**: it takes the 38 others for structurers, legitimate shopkeepers included, a precision of 30%. **The same rule with a 14-day window** raises 15 alerts for 15 true cases: the shopkeepers deposit often, but **not in bursts**. A simple change of window takes the load from 38 false positives to zero. The three rules other than the first all have, in our simulated data, perfect precision; the transit rule is stricter than the others (it also requires an outflow to a high-risk country) and **misses 3 of the 15 transit accounts**. The union of the three rules, each aimed at one typology, finds **42 of the 57 cases** (a recall of 74%) with no false positive.

Fifteen cases are missing: the 12 circular-transfer accounts, which **no threshold rule on a single account** can see, since each account taken alone makes ordinary-looking transfers, and the 3 transit accounts left out by the strict rule. **A rule finds only what its author imagined**; its recall, on the schemes we do not know how to describe, is zero.

> ⚠️ **Pitfall: perfect precision is an artifact of the simulation.** In real data, no rule reaches 100% precision: the schemes programmed here are as clear-cut as possible, and the simulated legitimate businesses show **little variety** of behavior. Remember the **relative lesson** (window, typology, missed schemes), not the absolute values.

### 4.6.4 Graphs: seeing the relationships

A circular transfer is a **relationship between accounts**, not a property of one account. We see it by building a **directed graph**: one node per account, one edge from A to B for each transfer from A to B. Circular transfers form **short cycles**. A classic trap: with about 17,700 transfers between 3,000 accounts, the full graph contains **so many paths** that there is almost always some cycle (a dense random graph has a large strongly connected component); looking for cycles in the whole graph points to nobody. We have to **restrict** it: keep only the transfers of at least \$2,000 and look for cycles of length at most 4.

```python
large = tx[(tx["type"] == "transfer") & (tx["direction"] == "debit") & (tx["counterparty"] > 0) & (tx["amount"] >= 2000)]
G = nx.DiGraph(); G.add_edges_from(zip(large["account_id"], large["counterparty"]))
cycles = list(nx.simple_cycles(G, length_bound=4))
```

```text
transfers kept (>= $2,000): 226 | cycles of length <= 4: 3 | accounts involved: 12
accounts of true rings found: 12 out of 12 | false positives: 0
```

The three cycles found bring together **12 accounts, exactly the 12 of the programmed circular transfers**, with no false positive. In real life, cycles also appear by chance (a rent refunded, a repayment between friends), and the amounts are not so close; we would refine with a criterion of **similar amounts** and **closeness in time**, and we would also examine the accounts **next to** the cycles. The principle remains: **network features** (belonging to a cycle, number of distinct counterparties, centrality) enrich the features per account.

![The three cycles of four accounts that were detected. Each arrow is a transfer of \$2,000 or more, whose amount is almost the same from one link to the next: the sign of a programmed circular transfer.](figures/ch04-aml-rings.png)


### 4.6.5 Detecting the unknown: anomalies

For schemes we have not described, we can look for **unusual** accounts. An **isolation forest** (Volume III, section 6.3) isolates rare observations with random splits; we give it the same features per account, on a log scale, without telling it who is suspicious.

```text
isolation forest: AUC 0.986 | average precision 0.634
top 60 accounts: precision 0.57 | recall 0.6
composition of the top 60: {'none': 26, 'to_risk_country': 14, 'transit': 12, 'structuring': 8}
business profiles among the false positives: 26
```

The AUC is high (0.986): suspicious accounts have higher scores than the others. But the AUC does not say what the examination costs. The **average precision**, which rewards having the true cases **at the top of the list**, is 0.63, and among the 60 highest-ranked accounts, **only 57% are true cases**, with a recall of 60%. The 26 false positives are **all businesses** with a large volume of deposits: the algorithm found **unusual** accounts, not necessarily **suspicious** ones. Nor does it find a single circular transfer. Anomaly detection is a **complement** that guides investigations; it replaces neither rules nor labels.

### 4.6.6 When we have labels: supervised learning

If we have **labels** (here, the 57 confirmed accounts), we can learn to recognize them. With **only 57 positive cases**, we need **stratified cross-validation** and modest models: a logistic regression and a boosting with small trees, each evaluated on **unseen** accounts.

```text
logistic regression          AUC 0.999 | average precision 0.972 | top 60: precision 0.90, recall 0.95 | circular transfers found: 9 out of 12
boosting                     AUC 0.997 | average precision 0.969 | top 60: precision 0.92, recall 0.96 | circular transfers found: 10 out of 12
boosting + cycle membership  AUC 1.000 | average precision 0.995 | top 60: precision 0.93, recall 0.98 | circular transfers found: 12 out of 12
```

The two supervised models far outperform the isolation forest: an average precision of about 0.97 against 0.63. They still miss 2 or 3 of the 12 circular-transfer accounts among the top 60 (9 found by the logistic regression, 10 by boosting); **adding the network feature** "belongs to a cycle" lets boosting find them all (12 out of 12) and raises the average precision to 0.995: the graph **brought information** that the features per account did not have. This progression sums up the reasoning: *rules for what we know, graphs for relationships, anomalies for the unknown, supervised learning to combine them*.

This performance is **optimistic for three reasons**. First, the schemes are **programmed** and clear-cut. Second, the labels here are **the truth**; in reality they are analysts' decisions ("case closed" or "reported"), **biased** by the rules that raised the alert in the first place: a model trained on these labels mostly learns the rules already in place, and will not find what they missed. Third, criminals **adapt**: a scheme that is detected stops being used, and yesterday's data no longer describe tomorrow's (concept drift, Volume IV, section 4.7).

![Recall as a function of the number of alerts examined, by method (100 accounts examined at most). With 30 slots, the supervised methods and the rules reach the maximum possible; the difference appears with more capacity.](figures/ch04-aml-capacity.png)


```text
recall with 30 accounts examined:
  isolation forest     0.37
  boosting             0.53
  boosting + cycle     0.53
  rules (union)        0.53
maximum possible recall with 30 slots: 0.53 (30 out of 57 cases)
```

### 4.6.7 The alert workload decides

A monitoring system is judged by the **workload** it imposes. Suppose the team can examine **30 accounts per month** (an illustrative value). With the isolation forest, 30 accounts examined find **37%** of the 57 cases; with boosting (with or without the graph), as with the union of the rules, **53%**, which is the **maximum possible** with 30 slots (30 cases out of 57): their first thirty alerts are all true cases. At this capacity, then, these three methods cannot be told apart; they separate as capacity grows. With 60 slots, the recall is 60% for the isolation forest, 95% and 96% for the logistic regression and boosting, and 98% for boosting enriched with the graph. This is why the **operational metric** is **recall at fixed capacity** (or the precision of the top $k$), not the AUC. And this is why the **threshold** is not chosen by the modeler alone: it depends on the team's budget, on the cost of a missed case (fine, reputational damage), and on the cost of an unnecessary examination.

A few principles complete the implementation:

- **Feedback loop**: the analysts' decisions (reported, closed) feed the labels of the next period; without it, the model ages.
- **Explainability**: an alert must come with **its reasons** ("11 deposits under the threshold in 9 days"): the analyst must justify the report, and the regulator asks for that justification. The methods of Volume III (section 5.3) apply; rules are naturally explainable, boosting models less so.
- **Fairness and privacy**: we do not profile on protected characteristics (origin, religion, nationality used as a proxy); we collect and keep the minimum data necessary, with restricted access; the **confidentiality** of an alert is strict (telling the customer is forbidden).
- **A global network**: most schemes cross several institutions: detection by a single institution sees only part of the story, which is one of the structural limits of the system.

**What about insurance fraud?** The same approach, other typologies: claims reported in bursts shortly after a policy is taken out, networks of repair shops or providers sharing the same beneficiaries, inflated invoices. Rules, graphs, and **anomalies** (Volume III, chapter 6) apply in the same way, and the **investigators' workload** decides the threshold. A fraud score used to **refuse** a claim engages the insurer's liability: the policyholder must be able to **contest** it, and it must be explained.

> 📒 **Practice.** Workbook, chapter 4: application 4.8 (rules, graph, anomalies, and supervised learning, from end to end) and exercises 4.11 and 4.12.

> ✅ **Key takeaways.**
> - Money laundering is described in three stages (placement, layering, integration); we **judge behavior over time**, not a transaction.
> - Readable **rules** take business knowledge into account, but they find only what we have imagined: simply adding a **time window** took a rule from 38 false positives to zero.
> - **Graphs** detect relationships (circular transfers) that are invisible account by account, provided we **restrict** the graph.
> - **Anomalies** spot the unusual (average precision 0.63 here) without calling it suspicious; **supervised learning** (average precision 0.97, or 0.995 with the graph) requires labels that are themselves biased.
> - The operational criterion is **recall at fixed capacity**; the threshold is decided with the business; explainability, fairness, and confidentiality are requirements, not options.
> - Our performance figures are **optimistic**: programmed, clear-cut schemes and error-free labels.


## Chapter 4 summary

You can now:

- **explain why** banks and insurers **are regulated**, and distinguish the **expected loss** (provisioned, charged to customers) from the **unexpected loss** (covered by capital);
- **read a prudential framework**: the three pillars (quantitative requirements, supervision, transparency), the **ratios** (capital over risk-weighted assets, leverage, liquidity), the **tiers** of capital, and the buffers;
- **prove the IRB formula** from a one-factor model (the 99.9% quantile of the loss minus the expected loss), **check it by simulation**, **apply** it to a loan portfolio (capital of 5.5% of the exposure, average risk weight of 68.6% against 75% in the standardized approach), and say what it assumes;
- **build an insurer's economic balance sheet**: best estimate, risk margin by the cost of capital, **SCR aggregated** with a correlation matrix (\$345M in total, \$241.8M aggregated, \$253.8M with operational risk), solvency ratio and shocks, knowing that the aggregation is **exact for normal losses** and can be conservative or too low otherwise;
- **describe Takaful** (contribution to a common fund, two funds, paid operator, interest-free loan, Sharia supervision) and **what it changes for the modeler**;
- (optionally) **read IFRS 17** (CSM released with the service, immediate loss on an onerous contract, future variance versus past variance), place IFRS 9 and the **72.5% floor** of finalized Basel III, and **approach a national framework** by asking questions;
- (optionally) **compare the wakala, mudaraba, and hybrid models** on data (wakala at 20% pays the operator well, pure mudaraba ruins it, the hybrid strikes a balance) and place the contracts of Islamic finance;
- (optionally) **detect suspicious transactions**: features per account, rules with a time window, cycles in a graph, anomalies, supervised learning, and judge them by **recall at fixed capacity**.

The following table summarizes the **frameworks** seen in this chapter, with what they measure and where they take their inputs from.

| Framework | For whom | What it sets | Risk measure | Inputs from your models | Where |
|---------------|---------------|------------------------|------------------------|--------------------|--------|
| **Basel** (IRB) | banks | capital ≥ 8% of RWA, plus buffers; leverage; liquidity | loss at the 99.9% quantile over one year, minus the expected loss | PD, LGD, EAD (ch. 1) | 4.1 |
| **Solvency** | insurers | SCR (eligible own funds ≥ SCR), MCR | value at risk at 99.5% over one year of the own funds | reserves (ch. 2), risk measures (ch. 3) | 4.2 |
| **Takaful** | operators and participants | two-fund structure, interest-free loan, Sharia supervision | the same as insurance (identical technique) | frequency, severity, reserves (ch. 2) | 4.3, 4.5 |
| **IFRS 17 / IFRS 9** | accounts of insurers / banks | when and how to recognize margins and losses | discounted expected value plus risk adjustment; expected credit loss | cash flows, PD/LGD (ch. 1 and 2) | 4.4 |
| **Anti-money laundering** | banks, insurers | due diligence, monitoring, suspicious activity reports | no single measure: alert workload, recall | transactions, graphs, labels | 4.6 |

Four ideas go beyond this chapter.

**First, regulatory capital is a quantile, and therefore a convention.** The 99.9% of banks and the 99.5% of insurers are not truths but **chosen confidence levels**, which each formula surrounds with assumptions (a single factor, imposed correlations, infinite granularity, modules aggregated with linear correlations). To read a capital ratio is to read its assumptions.

**Second, the measure is always a calculation on estimates.** PD, LGD, CCF, best estimate, risk adjustment: each one is estimated with an uncertainty that carries through to the capital (an LGD that is 20% too optimistic gives capital that is 20% too low). The framework responds with **floors**, **validation** requirements (section 3.4), a **leverage ratio** that is independent of models, and **documentation**.

**Third, the same risk is read at several levels.** Accounting expected loss (IFRS 9), regulatory expected loss (IRB), an insurer's best estimate, the CSM of IFRS 17: different conventions, for different purposes (financial reporting, protection of depositors, protection of policyholders). Saying which one you are using is part of the job.

**Finally, the detection of suspicious transactions is judged by the human workload.** A rule without a time window, or a model without a graph, costs hundreds of unnecessary examinations or missed relationships; the criterion is **recall at fixed capacity**, and our simulated performance is always **optimistic**.

> ⚠️ **A reminder, for honesty's sake.** This chapter names neither a country nor an authority; it presents the **logic** of international frameworks, based on the state of the texts known at the time of writing (2026), with illustrative parameters (coefficients, correlation matrix, fee rates, thresholds). **Nothing here is legal, accounting, or financial advice**: for a real decision, read the text in force in your jurisdiction. The data are simulated and their schemes programmed; detection performance is therefore **much higher** than in reality.

The supplementary chapters that follow build on this one: chapter 5 constructs the **life tables** that feed life insurance and its reserving; chapter 6 explains how a mutual insurer **protects itself** through reinsurance (which the counterparty default module of section 4.2 measures); chapter 7 deals with **asset-liability management**, which links the economic balance sheet of section 4.2 to investments.

> 📒 **Practice.** Workbook, chapter 4: applications 4.1 to 4.8 (the IRB capital of a portfolio, simulating the 99.9% quantile, procyclicality, aggregating the SCR, the risk margin and shocks, the CSM of IFRS 17, the Takaful models, detecting suspicious transactions) and exercises 4.1 to 4.12.


---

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


## 5.1 Life tables

This section builds the central object of life insurance: the **life table**. We start from what we observe (deaths and person-years lived), and derive rates, then probabilities, then a table; we ask whether the table of one year describes well the future of those who live through it; we smooth it with a parametric law; finally, we check whether the insured of a portfolio die less than the general population.


### 5.1.1 From observed deaths to the death rate

Take the cell "women aged 60 in 2019" of the population dataset. It contains an **exposure** of 25,642 person-years (each person aged 60 present all year counts for 1; a person who enters or leaves during the year counts for the fraction lived) and 340 deaths. The **central death rate** is the ratio

$$
m_{x} = \frac{D_x}{E_x} = \frac{ 340 }{ 25642 } \approx 0.01326 .
$$

This is a **rate per person-year**, not a probability: it reads "about 1.33 deaths per year per 100 people aged 60".

> 📐 **Why this ratio is the right estimator.** If the deaths of a cell follow a Poisson distribution, $D_x \sim \text{Poisson}(E_x\, m_x)$ (assumption: each person-year is exposed to a constant force of mortality $m_x$ and deaths are independent), the log-likelihood is $\ell(m) = D\ln m - E\,m + \text{const}$. Its derivative $D/m - E$ vanishes at $\hat m = D/E$, and the second derivative $-D/m^2$ gives the variance $\widehat{\text{Var}}(\hat m)= \hat m/E$. The relative error is therefore $1/\sqrt{D}$: with 340 deaths, about 5.4%. **It is the number of deaths, not the number of inhabitants, that sets the precision.**

The central rate is not yet the **probability of dying within the year**, $q_x$, which is what we expect from a table. If the force of mortality is constant over the year, the survival over the year is $e^{-m_x}$ and

$$
q_x = 1 - e^{-m_x}.
$$

Another common convention assumes that deaths are spread uniformly over the year, which gives $q_x = m_x/(1+m_x/2)$. At ordinary ages, the two formulas are indistinguishable (at age 60, $q_{60}\approx0.01317$); they diverge only where $m$ is large: for $m=0.3$, the first gives 0.2592 and the second 0.2609. The dataset of this chapter was simulated with the first one, which we adopt.

> 🧪 **What the programmed truth says here.** The true rate of this cell is 0.01253, against 0.01326 observed: the gap is of the order of the expected error (5.4%). From cell to cell there remains a Poisson noise, which tables smooth out and which hits small portfolios head-on (section 5.1.5).

The next figure shows death rates by age, in 1980 and in 2019, for both sexes. On a logarithmic scale, the adult part is almost **a straight line**: this is the Gompertz law (section 5.1.4). The high mortality of the very first ages and the higher level for men are features of the simulated dataset, inspired by real tables without copying them.


![Death rates by age (logarithmic scale), women in blue and men in orange, in 1980 (dashed) and in 2019 (solid). Simulated data.](figures/ch05-death-rates.png)

> 📒 **Practice.** Workbook, chapter 5: application 5.1, exercises 5.1 and 5.2.

### 5.1.2 The life table

A **life table** follows a fictional cohort of $\ell_0 = 100{,}000$ births (the *radix*), applying the death probabilities $q_x$ to it age after age:

$$
\ell_{x+1} = \ell_x\,(1-q_x), \qquad d_x = \ell_x\,q_x = \ell_x-\ell_{x+1}.
$$

$\ell_x$ is the number of survivors at exact age $x$, $d_x$ the number of deaths between $x$ and $x+1$. From these we derive the **years lived** in the interval, $L_x \approx (\ell_x+\ell_{x+1})/2$, and the **life expectancy** at age $x$:

$$
e_x = \frac{\sum_{k\ge x} L_k}{\ell_x}.
$$

Here is an example by hand with rounded probabilities, $q_{60}=0.013$, $q_{61}=0.014$, $q_{62}=0.015$, $q_{63}=0.016$:

| Age $x$ | $q_x$ | $\ell_x$ | $d_x = \ell_x q_x$ |
|---|---|---|---|
| 60 | 0.013 | 100,000.0 | 1,300.0 |
| 61 | 0.014 | 98,700.0 | 1,381.8 |
| 62 | 0.015 | 97,318.2 | 1,459.8 |
| 63 | 0.016 | 95,858.4 | 1,533.7 |
| 64 | | 94,324.7 | |

We read, for example, that of a cohort of 100,000 people aged 60, 94,325 are still alive at 64: a 4-year survival probability of ${}_4p_{60} = 0.987 \times 0.986 \times 0.985 \times 0.984 = 0.94325$. The probability of surviving several years is **the product** of the yearly survival probabilities.

With the 100 "women, 2019" cells of the dataset (one per age), we build the table in three steps: rates, probabilities, table. Beyond age 99 the table is **extended to age 120** by a parametric law (section 5.1.4), and the last $q$ equals 1: without this closure, the table would stop and leave survivors with no fate.

```python
q = extend(q_from_m(M["F"][2019].to_numpy()), P_GM)       # death probabilities, closed at age 120
table = life_table(q)                                      # l_x, d_x, L_x, e_x
print(table.loc[[0, 30, 60, 65, 90], ["age", "q", "l", "e"]].round({"q": 4, "l": 0, "e": 2}).to_string(index=False))
```
<!--output-->
```text
 age      q        l     e
   0 0.0034 100000.0 74.39
  30 0.0007  98438.0 45.37
  60 0.0132  88055.0 18.22
  65 0.0209  81580.0 14.45
  90 0.2537   6897.0  2.81
```

In this fictional population, life expectancy at birth is 74.39 years for the women of 2019 (71.54 for men) and life expectancy at age 65 is 14.45 years (12.68 for men). Out of 100,000 female births, 81,580 reach age 65.

> 🧪 **Comparison with the truth.** The table built from the **true** rates gives 74.37 years at birth and 14.50 years at age 65, that is, gaps of about 0.02 year and 0.05 year: at this scale (tens of thousands of people at most ages), the Poisson noise is negligible. That will change with an insured portfolio (section 5.1.5).

> ⚠️ **Life expectancy at birth is an average over all mortalities.** It depends heavily on infant mortality and says nothing about the duration of a contract taken out at age 40. For life insurance, the useful quantities are the $q_x$ and the $e_x$ at issue ages, not $e_0$.

> 📒 **Practice.** Workbook, chapter 5: application 5.1, exercises 5.1 and 5.2.

### 5.1.3 Period table or cohort table?

The table above is a **period table**: it combines the rates observed **in the same year** at all ages. It is a snapshot of 2019. It does not describe the life of a real person, who grows older while the rates change: a person aged 60 in 2019 will be 70 in 2029 and will then face the mortality of 2029 at age 70, which will probably be lower than the one the 2019 table assigns to them.

A **cohort table** (or generation table) instead follows a birth cohort $g$ along the diagonal: $q_x^{(g)}$ is the death probability at age $x$ during the year $g+x$. When mortality is falling, the cohort table is more favorable than the period table of the year of birth.

The dataset allows a clean experiment: the cohort born in 1920 is 60 in 1980 and 99 in 2019, so **its whole life from 60 to 100 is observed** in the 1980–2019 window. Let us compare the average number of years lived between 60 and 100 (a **partial** expectancy, truncated at age 100, in which every year begun counts as a full year: about half a year more than with the convention of $e_x$) according to three tables: the period table of 1980, that of 2019, and the 1920 cohort.


The results: 15.90 years lived between 60 and 100 with the 1980 period table, 16.71 with the actual 1920 cohort and 18.71 with the 2019 period table. The cohort lived **0.81 year longer** than the 1980 snapshot promised, because its mortality fell while it was growing older; and it lived **2.00 years less** than the 2019 snapshot would suggest, because it went through less favorable years. At age 80, 30.9% of the people aged 60 survive according to the 1980 table, 34.9% for the cohort, 44.0% according to the 2019 table.

![Survival curves from age 60: 1980 period table (orange), cohort born in 1920 (violet, observed from 1980 to 2019) and 2019 period table (blue). Simulated data.](figures/ch05-survival-tables.png)

> ⚠️ **The annuity actuary's pitfall.** Valuing a life annuity with today's period table **underestimates** its duration as soon as mortality is falling: the annuity will be paid for longer than expected and the reserves will be insufficient. This is **longevity risk** (section 5.3.4). The standard answer is to project mortality (a prospective cohort table): that is the purpose of the Lee–Carter model.

> 📒 **Practice.** Workbook, chapter 5: application 5.1, exercises 5.1 and 5.2.

### 5.1.4 Smoothing: the Gompertz–Makeham law

There are two reasons to smooth. The first is **closure**: at very old ages the numbers dwindle and the observed rates are erratic, yet we need a complete table up to the limiting age. The second is **small numbers**: in an insured portfolio, deaths at each age are counted in tens, and the Poisson noise hides the structure.

The **Gompertz–Makeham** law describes the adult force of mortality by

$$
\mu(x) = A + B\,e^{c\,x}, \qquad A,\,B,\,c>0 .
$$

The constant term $A$ (Makeham) stands for a mortality that does not depend on age (accidents); the exponential term (Gompertz) describes **wear and tear**: mortality is multiplied by the same constant $e^{c}$ with each additional year of age, and **doubles every $\ln 2/c$ years**. The parameters are fitted by Poisson maximum likelihood, maximizing $\sum_x \left(D_x\ln m_x - E_x m_x\right)$ with $m_x \approx \mu(x+\tfrac12)$.

```python
a = np.arange(30, 100)                                        # fitted on adult ages
p = gm_fit(a, D["F"][2019].loc[a].to_numpy(), E["F"][2019].loc[a].to_numpy())
A_, B_, c_ = np.exp(p)                                         # parameters (we optimize their logarithms)
print(f"A = {A_:.1e}   B = {B_:.2e}   c = {c_:.4f}   doubling every {np.log(2) / c_:.2f} years")
```
<!--output-->
```text
A = 2.0e-15   B = 2.91e-05   c = 0.1013   doubling every 6.84 years
```

For the women of 2019, mortality doubles about every 6.84 years (the value programmed in the dataset is $c=0.1$, that is, 6.93 years). The estimated Makeham constant is zero to within the precision of the optimizer: ages 30 to 99 leave no room for a constant term. The fitted law stays close to the truth between ages 40 and 90 (within 10%) and departs from it at the ends: a three-parameter law does not replace a whole table, but **it extends one reasonably**. This is the law that closes our table at age 120.

> ⚠️ **Extrapolation is an assumption, not a measurement.** Beyond age 100, no death is observed in the table: it is extended by the Gompertz–Makeham law. Here the stakes are low: closing the table at 100 rather than 120 would change life expectancy at 65 by only 0.002 year, because only 79 survivors out of 100,000 births remain at age 100. The extrapolation would weigh much more for an older population, for lower mortality at very old ages, or for a joint annuity paid to the last survivor of a couple.

Smoothing is most useful for **insured portfolios**. The next figure compares, for the contracts observed from 2015 to 2019, the raw rates by age (with their 95% interval), the population table multiplied by 0.75 (the programmed level) and a Gompertz–Makeham law fitted directly to the portfolio. The raw rates are so scattered that no single age can be read on its own, whereas the smoothed form tells a coherent story.


![Mortality of the insured by age: raw rates with a 95% Poisson interval (gray), population table × 0.75 (blue) and Gompertz–Makeham law fitted to the portfolio (orange). Simulated data.](figures/ch05-portfolio-rates.png)

Over the 55 ages of the portfolio, the median is 9 deaths per age: each raw rate is known to within $1/\sqrt{D}$, that is, about 33% at the median age. The law fitted on these data alone doubles every 6.48 years, almost exactly like the population; the portfolio stands out by a lower **level**, not by a different slope.

> 🧭 **Going further: graduation methods.** Instead of a parametric law, we can smooth with the **Whittaker–Henderson** method: we look for the rates $\hat g$ that minimize $\sum_x w_x(m_x-\hat g_x)^2+\lambda\sum_x(\Delta^3\hat g_x)^2$, a compromise between fidelity to the data (weights $w_x$ equal to the exposures) and smoothness (small third differences). It is practiced in application 5.2 of the workbook.

> 📒 **Practice.** Workbook, chapter 5: application 5.2, exercise 5.3.

### 5.1.5 Do the insured die less than the population? The actual-to-expected ratio

An insurer does not price with the mortality of the general population: insured people are **selected** (a medical questionnaire screens out substandard risks), better off, and more careful about their health. The **actual-to-expected ratio** (A/E) measures this gap:

$$
\text{A/E} = \frac{\text{observed deaths}}{\text{expected deaths}} = \frac{\sum_i \delta_i}{\sum_i E_i\, m^{\text{ref}}(x_i,t_i)} ,
$$

where $\delta_i$ equals 1 if contract $i$ ended by death, $E_i$ is its exposure for the year and $m^{\text{ref}}$ the rate of the **reference table** for its sex, age and year. In the denominator, we sum over all contract-years **in force**: a contract issued in 2017 contributes exposure only from 2017 on, and that of an insured who died in 2016 is no longer counted afterwards.

On the 20,000 contracts of the portfolio, rebuilding the contract-year rows gives 85,325 rows, 84,909 years of exposure and 832 deaths. The reference table is the population of the same year and the same sex.

```python
L = policy_year_rows(pf)                                                 # one row per contract-year in force
L["expected"] = L["expo"] * np.array([M[s].loc[a, t] for s, a, t in zip(L["sex"], L["age"], L["year"])])
ae, low, high = ae_ci(L["deaths"].sum(), L["expected"].sum())            # exact 95% Poisson interval
print(f"actual {L['deaths'].sum()}  expected {L['expected'].sum():.1f}  A/E = {ae:.3f}  [{low:.3f}, {high:.3f}]")
```
<!--output-->
```text
actual 832  expected 1088.2  A/E = 0.765  [0.713, 0.818]
```


The actual-to-expected ratio is **0.765**, with a 95% interval of [0.713, 0.818]: the insured die about **24% less** than the population, and the programmed value (0.75) does lie in the interval. The interval rests on the assumption that the number of deaths follows a Poisson distribution whose expected value is $\text{A/E}_{\text{true}}\times$ expected, with the expected number assumed known (that is, we ignore the fact that the reference table is itself estimated with uncertainty).

> 📐 **How many deaths do we need?** For a ratio estimated to within ±10% (half-width of the 95% interval), we need $1.96/\sqrt{D}\le0.10$, that is, $D \ge 385$ deaths. For ±5%, we need 1,537. A portfolio of 20,000 contracts is enough here (832 deaths), but **not to compare subgroups**: the analysis by age or by contract is done with far fewer deaths per cell and wide intervals.

The same measure, broken down by age band, seems to show that the ratio is not constant:

```text
age band  deaths  expected   A/E  lower bound  upper bound
   25–40      18      31.0 0.580        0.344        0.917
   41–50      55      77.4 0.710        0.535        0.925
   51–60     162     209.8 0.772        0.658        0.901
   61–70     375     496.2 0.756        0.681        0.836
     71+     222     273.7 0.811        0.708        0.925
```

The table seems to show a ratio that **grows with age** (from 0.58 to 0.81): we might recognize the classic pattern of medical selection wearing off with age. But **the programmed selection is the same at every age** (a factor of 0.75 on the rate), and the intervals say so: each of them contains the value 0.75. The differences between bands are **sampling noise**, all the stronger when a band has few deaths (the first has only 18). Reading a trend into this table would be a mistake: it is exactly what happens when a portfolio is cut too finely.


![Actual-to-expected ratio by age band with its 95% Poisson interval. The dashed orange line is the programmed value (0.75) and the dotted gray line the mortality of the population (1). Simulated data.](figures/ch05-ae-bands.png)

What do we do with such a ratio? There are two classic uses: **pricing with a reference table multiplied by a coefficient** ($q^{\text{insured}}\approx 0.75\,q^{\text{pop.}}$, in practice applied to the rate $m$ rather than to $q$), as long as the portfolio's data do not justify an experience table of its own; and **monitoring** the ratio over time (a drift toward 1 signals a selection that is deteriorating or a population that is changing). The corresponding price, and its sensitivity to the table, are the subject of section 5.2.

> ⚠️ **Pitfalls of the actual-to-expected ratio.** (1) The reference table must match the sex, the period and the **definition of age** (age last birthday, or nearest age): a definition shifted by half a year changes the ratio by several percent. (2) An overall ratio can hide very different subpopulations (by contract, by sum insured): large sums insured weigh more in the cost than in the number of deaths, and we then compute an A/E **weighted by the sum insured**. (3) It says nothing about the **cause**: medical selection, effect of the contract, underwriting method.

> ✅ **Key takeaways (5.1).**
> - The central rate is $m_x=D_x/E_x$ (maximum likelihood estimator of a Poisson model); the death probability is $q_x=1-e^{-m_x}$ if the force is constant over the year; the relative precision is $1/\sqrt{D}$.
> - A table gives $\ell_x$, $d_x$, $L_x$, $e_x$; survival over several years is a **product** of yearly survival probabilities.
> - A **period table** is a snapshot; a **cohort table** follows a generation. With falling mortality, the former underestimates the lifetime of the living: this is longevity risk.
> - Gompertz–Makeham smooths and extends, but extrapolation remains an assumption.
> - The **actual-to-expected ratio** measures the gap from a reference table, with a Poisson interval: it takes nearly 400 deaths to reach ±10%.

> 📒 **Practice.** Workbook, chapter 5: applications 5.1 to 5.3, exercises 5.1 to 5.4.


## 5.2 Life insurance mathematics

A life table gives probabilities; a life insurance contract gives **cash flows** that depend on the insured being alive or dead. This section connects the two: we compute what a sum paid on death and an annuity paid as long as the insured lives are worth today, we derive the **premium** from the equivalence principle, then the **reserve** that the insurer must hold during the contract, and we measure how sensitive these figures are to two assumptions that change from one year to the next: the discount rate and the table.


### 5.2.1 Discounting: what a future dollar is worth

A dollar paid in one year is worth less today than a dollar paid right away, because the money could be invested. With an annual interest rate $i$, the **present value** of a dollar paid in $n$ years is $v^n$, where $v = 1/(1+i)$ is the **discount factor**. We also define the rate of discount $d = 1 - v = i\,v$ and the force of interest $\delta = \ln(1+i)$. With $i=2\%$, we have $v=0.980392$ and $d=0.019608$: these are **rates for illustration**, chosen to keep the calculations readable, not market rates (the technical rate of a real contract is set by prudential rules and by the financial environment).

In life insurance, a cash flow is also **random**: we pay it only if the insured is alive (annuity) or only if they die (death benefit). The **actuarial present value** is the expected value of the present value of these flows: for each possible flow, we multiply its discounted amount by its probability.

Here is the simplest calculation by hand: a **3-year term insurance** taken out at age 60, which pays a sum of \$100,000 at the end of the year of death if death occurs within 3 years, with the rounded probabilities $q_{60}=0.013$, $q_{61}=0.014$, $q_{62}=0.015$ and $i=2\%$. There are three ways to pay: dying at 60, at 61 or at 62. The probabilities of these three events are $q_{60}$, $p_{60}q_{61}$ and $p_{60}p_{61}q_{62}$ (one must survive until the year of death), and the sums are paid in 1, 2 and 3 years respectively:

$$
A^{1}_{60:\overline{3}|} = v\,q_{60} + v^2\,p_{60}q_{61} + v^3\,p_{60}p_{61}q_{62}
= 0.012745 + 0.013281 + 0.013756 = 0.039782 .
$$

The \$100,000 benefit therefore has an actuarial value of **\$3,978.2**: this is the **pure single premium** of the contract, the sum which, paid today, would be enough to pay the claims on average. If the customer prefers to pay every year, in advance and for as long as they are alive, we first compute the present value of a **temporary annuity** of \$1 per year paid at the start of each year while the insured is alive:

$$
\ddot a_{60:\overline{3}|} = 1 + v\,p_{60} + v^2\,p_{60}p_{61} = 1 + 0.96765 + 0.93539 = 2.90304 .
$$

The annual premium $P$ must satisfy the **equivalence** "present value of premiums = present value of benefits", that is, $P\times 2.90304 = 3{,}978.2$ and $P = 3{,}978.2/2.90304 = $ **\$1,370.4 per year**. The calculation is checked in hidden code. That is the whole principle: the rest of the section applies it to longer horizons, replacing the three hand-picked probabilities with the table.

> 💡 **Intuition.** A premium is an **average price**, computed as if we knew the probabilities. Each individual customer will pay more or less than their actual cost; it is pooling (the law of large numbers) that makes the operation sustainable for the insurer. What the law of large numbers does not solve is the error on the probabilities themselves (section 5.3.4).

> 📒 **Practice.** Workbook, chapter 5: application 5.4, exercise 5.5.

### 5.2.2 Death benefit and life annuity

Let us extend the calculation of the previous section to the whole life of the insured. Write ${}_kp_x$ for the probability of surviving $k$ years from age $x$; the benefit of \$1 paid at the end of the year of death (**whole life insurance**) and the annuity of \$1 per year paid in advance while the insured is alive (**life annuity**) have the actuarial values

$$
A_x = \sum_{k\ge 0} v^{k+1}\; {}_kp_x\, q_{x+k},
\qquad
\ddot a_x = \sum_{k\ge 0} v^{k}\; {}_kp_x .
$$

These sums are computed backward along the table, since each value can be written from that of the next age:

$$
A_x = v\,q_x + v\,p_x\,A_{x+1},
\qquad
\ddot a_x = 1 + v\,p_x\,\ddot a_{x+1},
$$

with, at the closing age $\omega$ where $q_\omega = 1$, $A_\omega = v$ and $\ddot a_\omega = 1$ (the last payment is made once, then nothing more). The first recursion reads: "either I die this year, and the benefit is paid (discounted); or I survive, and I start again from $A_{x+1}$".

> 📐 **Relation between death benefit and annuity: $A_x = 1 - d\,\ddot a_x$.** Write $p_k = {}_kp_x$ for short, with $p_0=1$ and $q_{x+k}\,p_k = p_k - p_{k+1}$. Then
> $$A_x=\sum_{k\ge0}v^{k+1}(p_k-p_{k+1}) = v\sum_{k\ge0}v^kp_k - \sum_{k\ge0}v^{k+1}p_{k+1}.$$
> The first term equals $v\,\ddot a_x$. The second, setting $j=k+1$, equals $\sum_{j\ge1}v^jp_j=\ddot a_x - 1$. Hence $A_x = v\,\ddot a_x - \ddot a_x + 1 = 1-(1-v)\ddot a_x = 1 - d\,\ddot a_x$. $\square$
> The interpretation: a sum paid on death and a life annuity are two sides of the same thing. Knowing one gives the other, and the premiums of a portfolio of death insurance and annuities can be computed from a single quantity.

Let us apply this to the 2019 table for women, closed at age 120, with $i=2\%$:

```python
A, a = actuarial_values(qF19, I)                # A_x and ä_x for all ages, by backward recursion
for x in (30, 40, 50, 60, 65):
    print(f"age {x}:  A_x = {A[x]:.4f}   ä_x = {a[x]:.3f}   1 - d·ä_x = {1 - D_ * a[x]:.4f}")
```
<!--output-->
```text
age 30:  A_x = 0.4150   ä_x = 29.833   1 - d·ä_x = 0.4150
age 40:  A_x = 0.5001   ä_x = 25.494   1 - d·ä_x = 0.5001
age 50:  A_x = 0.5964   ä_x = 20.586   1 - d·ä_x = 0.5964
age 60:  A_x = 0.7001   ä_x = 15.297   1 - d·ä_x = 0.7001
age 65:  A_x = 0.7519   ä_x = 12.653   1 - d·ä_x = 0.7519
```

At age 65, a sum of \$1 paid on death is worth \$0.7519 today and an annuity of \$1 per year paid in advance is worth \$12.653: in other words, the annuity is worth about twelve and a half years of payments, once discounted and weighted by survival. The last column, computed from the annuity, **recovers** $A_x$ up to rounding (the gap is below $10^{-10}$ at every age: this is the identity proved above).

The two quantities move in opposite directions with age: the older the insured, the closer the death benefit is to 1 (death is near) and the less the annuity costs (few years are left to pay). The figure shows both curves for the two sexes; the gap between men and women is that of their tables: the annuity of a man aged 65 costs less than that of a woman, his death benefit more.


![Actuarial value of a death benefit of \$1 (left) and of a life annuity of \$1 per year paid in advance (right), by age, at 2% and with the 2019 table: women in blue, men in orange. Simulated data.](figures/ch05-actuarial-values.png)

At age 65, a woman's annuity is worth 12.653 and a man's 11.353 (for \$1 per year); the death benefit is worth 0.7519 for a woman and 0.7774 for a man.

> 📒 **Practice.** Workbook, chapter 5: application 5.4, exercise 5.6.

### 5.2.3 Premiums: the equivalence principle

**Equivalence principle.** At issue, the actuarial value of the premiums the customer will pay must equal that of the benefits the insurer will pay:

$$
\mathbb E[\text{PV of premiums}] = \mathbb E[\text{PV of benefits}] .
$$

If the premium is paid all at once (**single premium**), it is simply the actuarial value of the benefits: $\Pi = C\,A_x$ for a sum insured $C$ in whole life insurance. If it is paid every year, in advance, as long as the insured is alive and the contract runs (**level premium**), it is the actuarial value of the benefits divided by that of the premium annuity:

$$
P = \frac{C\,A^{1}_{x:\overline{n}|}}{\ddot a_{x:\overline{n}|}} \quad\text{(} n \text{-year term)}, \qquad
P = \frac{C\,A_x}{\ddot a_x} \quad\text{(whole life)} .
$$

The premium obtained this way is the **pure premium**: it covers the average cost of mortality, nothing else. The **gross premium** adds the loadings (acquisition and administration expenses, safety and profit margin), often expressed as a percentage of the premium or of the sum insured.

The next table gives, for a sum insured of \$1,000, the annual pure premium of a 20-year term insurance and of a whole life insurance, at ages 30, 40, 50 and 60, for both sexes (2019 population table, $i=2\%$).

```text
 age  20-year term F  20-year term M  whole life F  whole life M
  30            1.74            2.26         13.91         15.19
  40            4.59            5.90         19.62         21.58
  50           12.31           16.04         28.97         32.43
  60           32.46           40.82         45.76         52.26
```


The table is instructive. For women, the 20-year term insurance costs \$1.74 per year for \$1,000 at age 30 and \$32.46 at age 60: **19 times more**, because mortality grows exponentially. Whole life insurance, which is certain to pay one day, is much more expensive at age 30 than term insurance (since the premium finances a sum that will actually be paid), but the relative gap narrows with age. Men pay more than women: at age 60, their term premium is 1.26 times that of a woman.

> ⚠️ **Pricing by sex: a regulatory point.** The figures above price men and women differently because **their tables differ**. In some jurisdictions, the use of sex as a rating factor is prohibited or restricted: pricing then uses a single table, which shifts a cost from one population to the other. This is a matter of local rules, which this volume does not settle: always check the law in force.

> 📒 **Practice.** Workbook, chapter 5: application 5.4, exercise 5.5.

### 5.2.4 Policy reserves

With a level premium, the customer pays **too much** at the beginning (since mortality is still low) and **not enough** at the end (since it has become high): the surplus of the early years is set aside to cover the deficit of the later ones. This reserve, which the insurer must build up and keep on its balance sheet at every moment of the contract, is the **policy reserve**. With the **prospective method**, it is the difference between what remains to be paid to the insured and what remains to be received from them:

$$
{}_tV = C\,A^{1}_{x+t:\overline{n-t}|} - P\,\ddot a_{x+t:\overline{n-t}|} \qquad (\text{at age } x+t, \text{ just before the premium due at } t).
$$

With the **retrospective method**, it is the accumulation of the past: the premiums received, accumulated at rate $i$ and with survival ("spread over the insured who are still there"), minus the claims paid, accumulated in the same way:

$$
{}_tV = \frac{1}{{}_tp_x}\left[P\sum_{k=0}^{t-1}(1+i)^{t-k}\,{}_kp_x \;-\; C\sum_{k=0}^{t-1}(1+i)^{t-k-1}\,{}_kp_x\,q_{x+k}\right].
$$

> 📐 **The two methods agree (sketch).** By construction (equivalence), the actuarial value of the benefits minus that of the premiums, over the whole term of the contract, is zero. Cut this term in two at time $t$. The future part, seen from $t$ for an insured still alive, equals ${}_tV$ (this is the prospective definition). The past part, seen from $t$ (accumulated at rate $i$ and with survival, that is, divided by ${}_tp_x$), equals "claims paid minus premiums received", which is the opposite of the retrospective expression; since the two parts add up to zero, the two expressions are equal. They remain so only **if the technical basis (table, rate) is the same from start to finish**: if we change the table during the contract, the two methods diverge.

For a 20-year term insurance taken out at age 40 for a sum insured of \$100,000, the annual pure premium is 100 × the premium per thousand, that is, about \$459.5, and the reserve follows a hump-shaped curve: positive, growing at first, then brought back to zero at maturity (the contract leaves nothing more to pay).


![Policy reserve of a 20-year term insurance taken out at age 40, sum insured of \$100,000 and pure level premium, as a function of the number of years elapsed (2019 table, i = 2%).](figures/ch05-reserve.png)

The reserve reaches \$2,214 in year 11, about 2.2% of the sum insured, then falls back toward zero. This is not an accounting detail: it is money that, **at every moment**, belongs in practice to the insured and that the insurer must be able to back with assets (chapter 7 on asset-liability matching). The hidden code checks that the two methods give the same values (maximum gap of the order of 8.1e-12), that the reserve is zero at the start and at the end, and that **Thiele's recursion** in discrete time, $(\,{}_tV+P)(1+i) = q_{x+t}\,C + p_{x+t}\,{}_{t+1}V$, holds at every step: "what I hold at the start of the year, plus the premium, with interest, pays the possible claim and funds next year's reserve for the survivors".

> 🧭 **Going further: Thiele in continuous time.** In continuous time, the same relation becomes Thiele's differential equation, $\dfrac{d\,{}_tV}{dt} = \delta\,{}_tV + P - \mu_{x+t}\,\big(C - {}_tV\big)$: the reserve grows with interest and premiums and shrinks by the **sum at risk** $C - {}_tV$ multiplied by the force of mortality. The way it reads, "the reserve is funded by the gap between the premium and the cost of risk", helps to understand savings contracts, which we do not cover.

> ⚠️ **What this reserve leaves out.** We assumed that all the insured stay until the end of the contract. In practice, **surrenders** and **lapses** (choices of the customer) play a central role in life insurance savings products, and future expenses were not counted. A real reserve includes the best estimate of the cash flows, with these elements, and a risk margin (chapter 4, section 4.2).

> 📒 **Practice.** Workbook, chapter 5: application 5.5, exercise 5.8.

### 5.2.5 Sensitivity: technical rate, table and longevity

A premium or a reserve depends on two assumptions **that age**. Let us measure their influence on two opposite contracts: a 20-year term insurance at age 40 (the risk is that the insured dies) and a life annuity at age 65 (the risk is that they live a long time).

```text
                       20-year term at age 40 ($)  annuity at age 65 ($)
1980 table                                    8.2                10947.6
2019 table                                    4.6                12652.9
insured (0.75 × 2019)                         3.5                14079.7
```


The table is read in two steps. **From one table to the other**, the two contracts move in **opposite directions**. Between 1980 and 2019 mortality fell: the term insurance became 44% cheaper, while the annuity costs 15.6% more, because it will be paid for longer. Using the 1980 table to price an annuity in 2019 would therefore have **underestimated** its cost by 13.5% (\$1,705 missing out of \$12,653): that is longevity risk in one sentence.

**From the population to the insured**, moving to the mortality of people with death cover (0.75 × the 2019 table, section 5.1.5) lowers the term premium by 25% and **raises** the cost of the annuity by 11.3%: the same selection that makes death insurance cheaper makes annuities more expensive. This is why insurers use **separate** tables for the two types of contract, and why medical selection makes no sense for annuities (we tend to see the opposite: customers who know they are in good health buy annuities).

**The technical rate** acts differently, because the flows are far away. When it goes from 1% to 2% and then to 3%, the cost of an annuity of \$1,000 per year at age 65 goes from \$13,720 to \$12,653 and then to \$11,723, and the annual premium per thousand of the term insurance from \$4.78 to \$4.59 and then to \$4.42. Between 1% and 3%, the annuity falls by 15% and the term insurance by 8%: **the more distant the flow, the more discounting matters**.

> 🧪 **A natural hedge.** A mutual insurer that holds both death contracts and annuities enjoys a partial hedge: if mortality falls faster than expected, it loses on the annuities and gains on the death contracts. The hedge remains imperfect, because the ages and the amounts do not match. Chapters 6 (reinsurance) and 7 (asset-liability) discuss how such a balance is managed.

> 📒 **Practice.** Workbook, chapter 5: applications 5.4 and 5.5, exercise 5.7.

> ✅ **Key takeaways (5.2).**
> - The actuarial value of a flow is its discounted amount, weighted by its probability. $A_x = \sum v^{k+1}{}_kp_x q_{x+k}$ and $\ddot a_x=\sum v^k {}_kp_x$ are computed by backward recursion, and $A_x = 1-d\,\ddot a_x$.
> - The **equivalence principle** sets the pure premium: $P = C\,A/\ddot a$. The gross premium adds the loadings.
> - The **policy reserve** is ${}_tV = $ future benefits − future premiums (prospective method); it equals the retrospective method as long as the technical basis does not change.
> - The table and the technical rate are **assumptions**: a table that is too old underprices annuities, selection makes death cover cheaper but annuities more expensive, and discounting weighs more on distant flows.

> 📒 **Practice.** Workbook, chapter 5: applications 5.4 and 5.5, exercises 5.5 to 5.8.


## 5.3 The Lee–Carter model

Section 5.1 showed that the table of one year is not that of the insured's lifetime: mortality **falls**, and it must be projected. The **Lee–Carter** model (1992) is the historical reference for doing so: it fits in one equation, is estimated by a singular value decomposition, and sums up the evolution of mortality at all ages in **a single time index**, which we extend like a time series. This section fits it to our data, compares it with the **programmed truth**, projects it, tests it out of time, then puts a number on the **longevity risk** of an annuity portfolio.


### 5.3.1 The model

The Lee–Carter model describes the logarithm of the death rate at age $x$ in year $t$ by

$$
\ln m_{x,t} = a_x + b_x\,k_t + \varepsilon_{x,t}.
$$

Each term has a precise role:

- $a_x$ is the **average profile**: the logarithm of the rate at age $x$, averaged over the period (the J-shaped curve of the rates in section 5.1.1).
- $k_t$ is the **time index**: one number per year, which sums up the general level of mortality. When $k_t$ falls, mortality falls at every age.
- $b_x$ is the **sensitivity of age $x$** to this index. If $k$ changes by $\Delta k$, the rate at age $x$ is multiplied by $e^{b_x\Delta k}$.

A few figures help to read $b_x$: in this population, $b_{20}=0.0129$, $b_{35}=0.0145$, $b_{60}=0.0106$ and $b_{90}=0.0042$ (true values). With a drift of $-1.2$ per year for $k_t$, mortality falls each year by about 1.3% at age 60 and 1.5% at age 20. The improvement is therefore **uneven** across ages, and this is precisely what the term $b_x$ can represent (with the same $b_x$ at every age, the decline would instead be the same everywhere).

> 📐 **Identification: why two constraints.** The model is not identifiable as it stands: if $(a_x, b_x, k_t)$ fits, then $(a_x + c\,b_x,\; b_x,\; k_t - c)$ gives exactly the same rates (we move a constant from $k$ to $a$), and so does $(a_x,\; \lambda b_x,\; k_t/\lambda)$ (we trade a scale between $b$ and $k$). We therefore fix these two degrees of freedom with
> $$\sum_t k_t = 0, \qquad \sum_x b_x = 1 .$$
> The first makes $a_x$ equal to the average over time of $\ln m_{x,t}$ (this is what we compute first); the second gives $k_t$ the unit of a change in the "average rate" and makes the $b_x$ comparable to shares. **This convention is arbitrary**: changing the normalization changes the value of $k_t$ without changing the fitted rates. When we compare estimates with the truth, we must therefore use the same conventions: that is the case here, since the programmed truth satisfies $\sum_t k_t = 0$ and $\sum_x b_x = 1$.

> 📒 **Practice.** Workbook, chapter 5: exercise 5.9.

### 5.3.2 Fitting by singular value decomposition

Once $a_x$ is estimated by the row mean of the matrix of $\ln m_{x,t}$ (ages in rows, years in columns), the centered matrix $Z_{x,t} = \ln m_{x,t} - \hat a_x$ should factor as $b_x k_t$: this is a **rank-1** approximation. The Eckart–Young theorem says that the best rank-1 approximation in the least squares sense is given by the first term of the **singular value decomposition** (SVD): $Z \approx s_1\,u_1 v_1^{\top}$. We then set $b_x \propto u_{1,x}$ and $k_t \propto s_1\,v_{1,t}$, normalized by the two constraints.

```python
ax_hat, bx_hat, kt_hat, sv = lc_fit(M["F"])           # SVD of ln m − a_x, normalized (Σb = 1, Σk = 0)
share = sv ** 2 / (sv ** 2).sum()                      # share of variation of each component
print(f"first component: {100 * share[0]:.1f}%;  Σ b = {bx_hat.sum():.3f};  Σ k = {kt_hat.sum():.0e}")
```
<!--output-->
```text
first component: 64.1%;  Σ b = 1.000;  Σ k = 2e-13
```

The first component explains 64.1% of the variation of $Z$. It is not more because the rest is **noise**, not structure: each cell has Poisson deaths, whose relative noise is large at the ages where deaths are rare. This 64.1% therefore does not measure the quality of the model (which is exactly true here), but the share of noise in the data. In the literature, on far larger national populations, the first component usually explains a markedly higher share of the variation (of the order of 90% or more, a value to be checked for each dataset).

**Second step: readjusting $k_t$.** The SVD minimizes errors on the *logarithms* of the rates, and gives ages with few deaths as much weight as ages with many. Lee and Carter therefore add a step: for each year, we **re-estimate $k_t$** so that the predicted number of deaths equals the observed number, that is, we solve for $k$ the equation $\sum_x E_{x,t}\,e^{\hat a_x+\hat b_x k}=\sum_x D_{x,t}$. The readjustment reduces the error: the root mean square gap between the estimated and the true $k_t$ goes from 1.36 (SVD alone) to 0.89 (readjusted).

The figure compares the three components with the programmed truth. The $a_x$ are recovered (maximum gap of 0.09 on the logarithm of the rate), the $b_x$ have the right shape (correlation of 0.931 with the true $b_x$) and the readjusted $k_t$ follows the truth, including the **2018 spike**, which we discuss in 5.3.3.


![Lee–Carter model fitted to women: estimated $a_x$, $b_x$ and $k_t$ (blue) against the programmed truth (thick gray); in orange, $k_t$ from the SVD alone, before readjustment. Simulated data.](figures/ch05-lee-carter.png)

> 🧪 **An advantage of simulated data: honesty.** With real data, we cannot check whether $\hat b_x$ is "the true $b_x$": there is no such thing. Here we see that the estimate is **good but not exact**: the relative error on $b_x$ has a median of 6% between ages 20 and 90 (maximum 44%), and it carries over to $k_t$: the error of $k_t$ has a correlation of 0.61 with $k_t$ itself, the sign of a scale error. This estimation error will play a role in the projection.

> 📒 **Practice.** Workbook, chapter 5: application 5.6, exercises 5.9 and 5.10.

### 5.3.3 Projecting the index $k_t$

The merit of the model is that it turns a problem of dimension 100 (one series per age) into a problem of **dimension 1**: the series $k_t$. Lee and Carter model it as a **random walk with drift**:

$$
k_{t+1} = k_t + \delta + \sigma\,\eta_{t+1}, \qquad \eta_t \sim \mathcal N(0,1) \text{ independent}.
$$

The natural estimator of the drift is the average slope, $\hat\delta = (k_T - k_1)/(T-1)$ (the intermediate increments cancel out), and that of $\sigma$ is the standard deviation of the increments $\Delta k_t = k_{t}-k_{t-1}$. The forecast $h$ years ahead is $k_T + h\,\hat\delta$, with a standard deviation $\sigma\sqrt{h}$ that **grows** with the horizon.

```python
delta, sigma = drift_sigma(KTe)                            # drift and standard deviation of the increments of k_t
print(f"estimated drift δ = {delta:.3f}   standard deviation σ = {sigma:.3f}")
```
<!--output-->
```text
estimated drift δ = -1.286   standard deviation σ = 1.895
```

The estimated drift is -1.286 per year, **very close to the programmed truth** ($-1.2$): the slope estimator, which depends only on the two endpoints, withstands the noise well. The estimated standard deviation is 1.90, **markedly higher** than the programmed truth ($\sigma=1$). Two causes combine, and each is instructive.

**First cause: the 2018 shock.** The dataset contains a transitory mortality spike in 2018 (an episode of excess mortality lasting a single year, of $+4$ on $k$). It adds about $+4$ to the increment of the shock year, then about $-4$ to that of the following year. The drift, which depends only on the endpoints, ignores it, but the standard deviation is strongly inflated by it. If we replace the 2018 value with the interpolation of its neighbors, we get 1.57. The right treatment depends on the nature of the shock: if it is **transitory** (epidemic, heat wave), we leave it out of the estimation of $\sigma$; if it is **permanent** (a structural break in the trend), we keep it and question the drift.

**Second cause: the estimation error of $k_t$.** The $\hat k_t$ are not the true $k_t$: each is estimated with an error of standard deviation $\tau\approx0.64$ according to the Fisher information of the Poisson model ($\tau_t^2 = 1/\sum_x D_{x,t}\,\hat b_x^2$). The estimated increments therefore have a variance of $\sigma^2 + 2\tau^2$ (two errors, each counted once, and independent from one year to the next), which gives a corrected $\sigma$ of $\sqrt{\hat\sigma^2 - 2\tau^2}\approx1.28$, closer to the truth (the variability actually realized by the true $k_t$ is 1.00 outside the shock). **Ignoring this correction makes the projection intervals too wide**: a caution that is sometimes intended, but better chosen than accidental.

Let us now project $k_t$ over 30 years (to 2049) by simulating 2,000 paths, with the estimated drift and the standard deviation after interpolation. Life expectancy at age 65 follows from $k$ through the table built with $a_x+b_x k$: we compute it for each level of $k$. The figure shows the fan of paths of $k_t$ and the corresponding life expectancy at age 65.


![Lee–Carter projection for women: index $k_t$ (left) and corresponding life expectancy at age 65 (right). The solid line is the estimated history, the dashed line the projected median, the dark and light areas the 50% and 90% intervals (2,000 paths). Simulated data.](figures/ch05-projection.png)

Life expectancy at age 65 goes from 14.47 years in 2019 (value smoothed by the model) to a median of 16.17 years in 2049 (90% interval: from 15.52 to 16.78 years), a median gain of 1.7 years over thirty years. The model **keeps adding time at the same pace as before**: if the past pace has stopped, the projection does not know it.

**Parameter uncertainty.** The interval above contains only the uncertainty of the **path** (the noise $\sigma\eta$). It ignores the fact that the drift itself is estimated: its standard deviation is about $\sigma/\sqrt{T-1}$, that is, 0.25 for a drift of -1.286, a relative imprecision of about 19%. We can take it into account by drawing the drift of each path from its estimation distribution (5.3.4).

> ⚠️ **A projection interval is just one more model.** The fan in the figure rests on the assumption of a random walk with **constant** drift, the same $b_x$ forever, and independent Gaussian errors. Nothing guarantees that the regularity of the past will continue: **model** uncertainty lies outside the interval.

> 📒 **Practice.** Workbook, chapter 5: application 5.6, exercise 5.11.

### 5.3.4 Testing the model out of time, then putting a number on longevity risk

**A forecast is judged on data it has not seen.** Let us repeat the exercise showing the model only the years 1980 to 2009, project ten years ahead, and compare with what actually happened up to 2019.


The model fitted on 1980–2009 predicts a median index of -30.3 for 2019 (90% interval: from -39.3 to -21.7); the value given by the deaths actually observed in 2019, computed with the same $a_x$ and $b_x$ and the same normalization, is -32.6, **inside the interval**. For life expectancy at age 65 in 2019, the forecast is 14.34 years against 14.45 in reality, an error of 0.11 year; the **naive** method (keeping the 2009 table as it is) would have given 13.79 years, an error of 0.66 year: **6 times more**. The projection does better than standing still, which is what we expected.

> ⚠️ **A flattering validation.** The data were simulated with exactly the Lee–Carter model: the fit can only be good. On real data, we expect a less well specified model (cohort effects, breaks) and larger forecast errors. The **protocol** (fit on the past, project, compare) is what to remember, not the score.

**The longevity risk of an annuity portfolio.** An insurer pays life annuities to people who are 65 in 2019. The cost of an annuity of one dollar per year paid in advance, discounted at 2%, can be computed in three ways:

1. **2019 period table**: we assume that the mortality of 2019 no longer changes;
2. **projected cohort table**: we follow the cohort, the mortality of each future year being the one the model projects (average value of the simulations);
3. **full distribution**: for each simulated path of $k_t$, we recompute the cost of the annuity, which gives a **distribution** of the cost.

The simulated paths each include a drift drawn from the estimation distribution (parameter uncertainty). The **99.5% quantile** of this distribution, compared with the mean, gives the **trend risk capital**: the amount to add to the reserves to cover a longevity scenario as unfavorable as one case in 200 (the 99.5% threshold is that of Solvency II, section 4.2; this is a teaching order of magnitude, not a regulatory calculation).


The results: the annuity costs \$12.65 per dollar of annuity with the 2019 period table, **\$13.03** with the projected cohort table (3.0% more: the price of ignoring future improvement), and the 99.5% quantile of the distribution is \$13.40, that is, 2.8% above the mean. The coefficient of variation of the cost due to the trend is 1.0%.

This figure of 2.8% is **small**, and we should be wary of it for two reasons. First, it depends on the assumption of a random walk with constant drift, which leaves no room for a break in the trend. Second, it is far below the jolt we would get by simply assuming that death rates are **20% lower** than expected forever: that would raise the cost of the annuity by 9.1%. Prudential frameworks use flat shocks of this order (a parameter to be checked in the texts in force) precisely because the **true** model uncertainty is greater than that of a model fitted on a recent past: this is the meaning of regulatory prudence, which does not measure the same risk as the statistical interval of the figure.

![Longevity risk of an annuity portfolio at age 65 (women, 2019, i = 2%). Left: cost of an annuity of \$1 per year over 2,000 paths of the trend, with the period table (violet), the mean (gray) and the 99.5% quantile (red). Right: relative standard deviation of the average cost per annuitant by number of annuitants, individual risk (blue) and trend risk (red). Simulated data.](figures/ch05-longevity.png)

The right-hand figure shows how different in nature the two risks are. **Individual risk** (an annuitant lives more or less long) has a coefficient of variation of 45% for a single annuitant; it **is diluted** as the number grows: 4.5% for 100 annuitants, 1.4% for 1,000, 0.45% for 10,000. **Trend risk** (the whole cohort lives longer than expected) hits the entire portfolio at the same time: it **cannot be pooled away**, and the remaining risk does not go below about 1.0%, whatever the number of annuitants. Beyond about 1,900 annuitants, it is the one that dominates.

> 💡 **Intuition.** The law of large numbers makes **chance** disappear (who dies this year), not **model or trend errors** (how mortality evolves for everyone). It is the same principle as in chapter 3 for market risk: diversification protects against idiosyncratic noise, not against a common factor. Reinsurance and longevity risk transfer (chapter 6) target precisely this common factor.

> 📒 **Practice.** Workbook, chapter 5: applications 5.7 and 5.8, exercise 5.12.

### 5.3.5 Limits of the model

The Lee–Carter model is a **reference**, not a truth. Here are its limits, to keep in mind when reading a projection:

- **A single factor.** A single $k_t$ forces all ages to move in a perfectly correlated way, at the pace $b_x$. Models with several factors, or models that separate age, period and **cohort** effects (for example Cairns–Blake–Dowd, Renshaw–Haberman, age-period-cohort), correct this flaw by adding parameters.
- **Noise that is poorly accounted for.** Fitting by SVD assumes errors of equal variance on the logarithms, which is false (Poisson noise is much stronger at ages with few deaths). The formulation of **Brouhns, Denuit and Vermunt** fits the Poisson likelihood directly and corrects this flaw; the readjustment of the second step is an approximation of it.
- **A constant drift.** Nothing in the data proves that the pace of improvement will stay that of the past. Several countries have experienced slowdowns, and accelerations in waves (depending on the cause of death), which neither the constant drift nor the fan in the figure contains.
- **Shocks of different kinds.** A transitory spike (2018 here) is not a break, but we had to identify it **by hand**. Epidemics and heat waves are handled with separate event terms.
- **The truth is not known.** On real data, we cannot compare the estimates with the truth: out-of-time validation (5.3.4) is the best safeguard, and it is never final.

> ✅ **Key takeaways (5.3).**
> - $\ln m_{x,t}=a_x+b_xk_t$: average profile, sensitivity by age, time index; constraints $\sum k_t=0$ and $\sum b_x=1$. Fitted by SVD (best rank-1 approximation), then $k_t$ is readjusted to the deaths.
> - We project $k_t$ with a random walk with drift: the drift is well estimated by the endpoints, but $\sigma$ is **inflated** by the estimation error of $k_t$ and by transitory shocks.
> - **Validate out of time**: on these data, the projection does much better than freezing the table.
> - **Longevity risk** has two components: an individual risk, which can be pooled, and a trend risk, which cannot. The latter caps the precision of an annuity portfolio.
> - Capital figures are **conditional** on the model: flat regulatory shocks are wider than the statistical interval because they also cover model uncertainty.

> 📒 **Practice.** Workbook, chapter 5: applications 5.6 to 5.8, exercises 5.9 to 5.12.


## Chapter 5 summary

You can now:

- **go from deaths to rates and probabilities**: $m_x=D_x/E_x$ (Poisson estimator, relative precision $1/\sqrt{D}$), $q_x=1-e^{-m_x}$, and build a **table** ($\ell_x$, $d_x$, $L_x$, $e_x$); tell a **period table** from a **cohort table**, and say why the former underestimates lifetimes when mortality is falling;
- **smooth and extend** a table with the **Gompertz–Makeham** law (mortality doubles every $\ln 2/c$ years), knowing that extrapolation is an assumption;
- **measure selection** with an **actual-to-expected ratio** and its exact Poisson interval (0.765 with [0.713, 0.818] on this portfolio, for a programmed value of 0.75), and know that cutting too finely produces nothing but noise;
- **discount** uncertain cash flows: death benefit $A_x$, life annuity $\ddot a_x$, relation $A_x=1-d\,\ddot a_x$, **pure premium** from the equivalence principle, prospective and retrospective **policy reserve**, Thiele's recursion;
- **measure the sensitivity** of a contract to the table and to the technical rate, and understand that **falling mortality helps death contracts and hurts annuities**;
- **fit a Lee–Carter model** ($\ln m_{x,t}=a_x+b_xk_t$) by SVD, readjust $k_t$, **project** $k_t$ with a random walk with drift, **validate it out of time**, and recognize what inflates the estimated standard deviation (transitory shocks, estimation error);
- **put a number on longevity risk**: cost of an annuity under the period table or the cohort table, 99.5% quantile, and the difference between **individual risk** (which can be pooled) and **trend risk** (which cannot).

The next table sums up **what we measured** on the women of the simulated population (simulated data, technical rate of 2% taken for illustration):

| Question | Result |
|---|---|
| Life expectancy at birth / at age 65, 2019 table | 74.39 years / 14.45 years |
| Years lived from 60 to 100 (counting years begun): 1980 period, 1920 cohort, 2019 period | 15.90 / 16.71 / 18.71 |
| Mortality of the insured relative to the population (A/E) | 0.765 |
| Annual premium for \$1,000: 20-year term at age 40 | \$4.59 |
| Cost of an annuity of \$1 per year at age 65: period, projected cohort | \$12.65, \$13.03 |
| Annuity at age 65: effect of mortality 20% lower | +9.1% |
| Drift of $k_t$, estimated / true | -1.286 / -1.2 |
| Life expectancy at age 65 in 2049 (projected median) | 16.17 years |

The common thread of the chapter fits in one sentence: **a life table is an assumption about the future disguised as a table of figures**. We can estimate the level of mortality with remarkable precision (a population of several million people), but the price of a long-term contract depends on **the trend**, which no observation guarantees, and the resulting risk cannot be diversified away. Chapter 6 presents the transfer of such a risk (reinsurance) and chapter 7 the way an insurer adjusts its investments to its commitments.

> 📒 **Practice.** Workbook, chapter 5: applications 5.1 to 5.8 (period table, smoothing and graduation, actual-to-expected ratio, actuarial values, reserves, Lee–Carter, longevity risk, out-of-time validation) and exercises 5.1 to 5.12.


---

# Chapter 6: ➕ Foundations of Reinsurance and Its Pricing

> "To reinsure is to buy peace of mind. Its price can be calculated, and above all it can be argued over."

> 🧭 **Additional chapter.** It can be read without the rest of the volume, but it assumes you know heavy-tailed severity (Volume II, section 6.5), VaR and expected shortfall (section 3.1) and regulatory capital (section 4.2). Chapter 7 does not depend on it.

A mutual insurer has a job that is simple to state: pool risks so that everyone bears a predictable share of a hazard they could not carry alone. But the mutual insurer is itself exposed to a hazard that it cannot dilute forever: **a few very large claims** (a fire that destroys a warehouse, a storm that hits a whole region on the same day) can by themselves tip a year into the red, or even threaten its solvency. **Reinsurance** is insurance for insurers: the mutual insurer (the **cedent**) transfers part of its risks to a **reinsurer**, in exchange for a premium.

This chapter answers three questions, in the order in which a cedent asks them.

## The path through this chapter

| Section | Question | What you will be able to do |
|---|---|---|
| **6.1 Principles and forms** | How does a treaty share claims between cedent and reinsurer? | Tell **proportional** from **non-proportional**, calculate by hand what each form cedes, read a clause (retention, limit, reinstatement). |
| **6.2 Pricing a treaty** | How much is a layer of large claims worth? | Estimate a pure premium by burning cost, by a tail distribution (GPD) and by exposure; **quantify the uncertainty**; go from the pure premium to the technical premium. |
| **6.3 Choosing a cover** | What do we gain by reinsuring, and at what price? | Simulate the annual loss, compare programs by the **cost of one dollar of capital saved**, look at counterparty risk and at covers that run out. |

The common thread is that of the whole volume: **put a number on a risk, then prove that the number holds**. Here the proof is hard, because the reinsured risk is precisely the one for which we have **the fewest observations**: we are talking about claims that happen once in five years, once in twenty years. You will see that a correct estimate can be off by 10%, by 30%, or by much more on a high layer, **without any calculation being wrong**.

## The data of the chapter

> 📦 **Data.** Two **simulated** files, with no link to any real company.
> - `large_claims.csv`: 2,898 fire claims of the mutual insurer over 15 years (2010 to 2024), with the accident year and the amount in \$. The number of claims grows by about 3% a year, because the portfolio is growing.
> - `annual_cat.csv`: the annual loss due to **catastrophic events** over 40 years (1985 to 2024), in \$, with many years at zero.
>
> As always, the data are made by a program: we **know the truth** (the distribution of claims, the distribution of catastrophes, the growth rate), and we will reveal it as the studies go along, to judge the estimates. In practice, it is never known.


The claims can be summarized in a few lines:

```python
claims, cat = T.load()
print(claims["amount"].describe().round(0))
```
<!--output-->
```text
count       2898.0
mean      115984.0
std       290925.0
min          189.0
25%        10088.0
50%        30118.0
75%        86846.0
max      4310320.0
Name: amount, dtype: float64
```

The median claim is \$30,118, the mean claim \$115,984: **the mean is almost four times the median**, the sign of a very skewed distribution. The 177 claims above \$500,000 (6.1% of the claims) make up 53% of the total amount; the largest reaches \$4,310,320. Catastrophes are rarer still: 17 years out of 40 saw an event, and the worst one cost \$35,614,167. These are the tails that reinsurance comes to cover, and they are what makes its price uncertain.

> ⚠️ **Two reading conventions.** Layers are written "**limit xs retention**" ("xs" stands for "in excess of"): "\$1M xs \$1M" is the layer that pays the part of a claim lying **between \$1 million and \$2 million**. And every amount "at the 2025 level" refers to the **expected exposure of the year 2025** (about 249 claims a year, against 160 in 2010).


## 6.1 Principles and forms of reinsurance

Before pricing a treaty, we need to understand what it does: who pays what, when, and in what proportion. This section sets out the vocabulary, shows **why** a cedent reinsures (it is a matter of variance and capital, not of the mean), then describes the two big families of treaties by calculating, **by hand**, what each one cedes on eight claims.

### 6.1.1 Why reinsure?

A cedent does not reinsure to lower its average cost: on average, reinsurance **costs money** (the reinsurer charges its expenses and a margin). It reinsures for three reasons that have to do with the **spread** of its result.

**Stabilizing the result.** A year in which a single claim makes up a quarter of the annual loss is an unpredictable year. Managers, members, the regulator and rating agencies prefer a result that does not depend on a stroke of bad luck.

**Gaining capacity.** An insurer can accept a \$50 million risk only if a total loss does not wipe it out. By ceding the part that exceeds what it can carry, it accepts larger risks, and so wins customers.

**Saving capital.** Regulatory capital (section 4.2) and economic capital depend on the tail of the loss distribution. Transferring the tail to the reinsurer reduces the capital tied up. We will measure this in 6.3.

The vocabulary comes down to a few words. The **cedent** is the direct insurer that cedes; the **reinsurer** accepts the cession; the **retrocessionaire** reinsures the reinsurer. A **treaty** automatically covers a whole portfolio under agreed rules; a **facultative** cover protects a single risk, negotiated case by case. **Gross** amounts are those of the cedent before reinsurance, **net** amounts those after it. The **ceded premium** is what the cedent pays, the **recoveries** what the reinsurer pays back.

#### A quick look at the variance

Why does reinsurance act mainly on large claims? Because that is where the variance of the annual loss comes from. Let $S=X_1+\dots+X_N$ be the annual loss, where the number of claims $N$ follows a Poisson distribution with mean $\lambda$ and the amounts $X_i$ are independent and identically distributed, with mean $\mu$.

> 📐 **Variance of the annual loss.** By the law of total expectation, $E[S]=\lambda\mu$. By the law of total variance,
> $$\begin{aligned}\operatorname{Var}(S)&=E[\operatorname{Var}(S\mid N)]+\operatorname{Var}(E[S\mid N])=E[N]\operatorname{Var}(X)+\operatorname{Var}(N)\,\mu^2\\&=\lambda\bigl(\operatorname{Var}(X)+\mu^2\bigr)=\lambda\,E[X^2],\end{aligned}$$
> since $E[N]=\operatorname{Var}(N)=\lambda$ for a Poisson distribution. The **coefficient of variation** of the annual loss is therefore
> $$\mathrm{CV}(S)=\frac{\sqrt{\lambda E[X^2]}}{\lambda\mu}=\sqrt{\frac{1+\mathrm{CV}(X)^2}{\lambda}}.$$

There are two lessons here. First, with $\lambda$ claims a year, the CV decreases like $1/\sqrt\lambda$: **quadrupling** the portfolio only **halves** the relative uncertainty. Second, the CV depends on the **CV of a single claim**: a heavy tail (a gigantic $E[X^2]$) cancels the benefits of pooling.

Let us apply this to our claims. The CV of a single claim is 2.51; with 249 expected claims, the CV of the gross annual loss is 17.1%. If the cedent **caps** each claim at \$500,000 (which is what an excess of loss cover with a \$500,000 retention and no upper limit would do), the CV of a net claim falls to 1.55, and that of the annual loss to 11.7%. To get the same regularity **without** reinsurance, the portfolio would have to be **2.1 times larger**.


> 💡 **To reinsure is to cut the tail.** The law of large numbers protects against small claims (they offset one another), not against large ones (they dominate the variance). Reinsurance is the tool that tackles exactly what pooling cannot do.

### 6.1.2 Proportional treaties

In a **proportional** treaty, cedent and reinsurer share **both premiums and claims, in the same proportion**. There are two variants.

**Quota share.** The cedent cedes a fixed percentage $\alpha$ of **every** risk: premium $\alpha P$, claim $\alpha X$. The reinsurer also pays the cedent a **ceding commission** (a percentage of the ceded premium), which covers the acquisition and administration expenses the cedent has incurred. The sharing is simple, with no negotiation over claims: the reinsurer "follows the fortunes" of the cedent.

**Surplus share.** The cedent sets a **retained line** $R$, the maximum amount it keeps on one risk. For a risk with sum insured (value exposed) $V_i$, it cedes the fraction
$$\tau_i=\max\Bigl(0,\;1-\frac{R}{V_i}\Bigr)$$
of that risk, with the same fraction of the premium and of every claim on that risk. Small risks ($V_i\le R$) stay entirely with the cedent; large ones are shared. The treaty thus makes the net portfolio **more homogeneous**: no risk exceeds $R$ in value exposed.

#### An example worked by hand

Eight claims of the year (in thousands of dollars), each on a risk whose sum insured is known:

| Claim | Sum insured | 30% quota share: ceded | Cession rate (retained line 1,000) | Surplus share: ceded | 500 xs 500: ceded |
|---|---:|---:|---:|---:|---:|
| 30 | 200 | 9 | 0% | 0 | 0 |
| 45 | 300 | 13.5 | 0% | 0 | 0 |
| 80 | 500 | 24 | 0% | 0 | 0 |
| 120 | 800 | 36 | 0% | 0 | 0 |
| 250 | 1,000 | 75 | 0% | 0 | 0 |
| 600 | 2,500 | 180 | 60% | 360 | 100 |
| 900 | 3,000 | 270 | 66.7% | 600 | 400 |
| 2,000 | 5,000 | 600 | 80% | 1,600 | 500 |
| **Total: 4,025** | | **1,207.5** | | **2,560** | **1,000** |

With the 30% quota share, the cedent keeps 2,817.5: every claim is reduced by 30%, and **the shape of the distribution does not change**, only its scale. With the surplus share and its retained line of 1,000, it cedes more (2,560) and keeps 1,465: the treaty takes mostly from the large risks, and therefore from the large claims. For the claim of 600, for example, the risk was worth 2,500; the cedent keeps $1{,}000/2{,}500=40\%$ of it and so cedes $60\%\times600=360$.

![Three ways of sharing the same eight claims. In blue, the part kept by the cedent; in orange, the part ceded.](figures/ch06-forms.png)


> ⚠️ **A quota share does not reduce relative risk.** It cuts the maximum loss in dollars by 30%, but the claim of 2,000 remains, on the scale of the year, the claim that dominates. It is mainly used to **relieve capital** and to **finance growth** (the commission). To cut the tail, you need a treaty that is triggered **by large amounts**.

### 6.1.3 Non-proportional treaties

In a **non-proportional** treaty, the reinsurer pays only **the part of the claims that exceeds a threshold**, and the premium is no longer a percentage of the original premium: it has to be priced (section 6.2).

**Per risk excess of loss.** The layer "$L$ xs $a$" has a **retention** $a$, also called the attachment point (the amount the cedent always keeps), and a **limit** $L$ (the most the reinsurer pays per claim). For a claim $X$, the reinsurer pays
$$R(X)=\min\bigl(\max(X-a,\,0),\;L\bigr),$$
and the cedent keeps $X-R(X)$. On our eight claims, the layer "500 xs 500" pays $100$ for the claim of 600, $400$ for the one of 900, and $500$ (the full limit) for the one of 2,000: **1,000 in all**, a quarter of the total, although it comes into play on only three claims.

**Per event excess of loss** (catastrophe cover, or cat XL). The mechanism is the same, but the claim is now **the sum of the losses from one event** (a storm, a flood) over all the policies affected, within a time window specified by the clause. It covers accumulation, not the individual claim.

**Stop-loss** covers the **total annual loss**, or the loss ratio, beyond a threshold. With a premium of 4,500 and a "1,000 xs 3,500" cover, a year with 4,025 of claims costs the reinsurer $4{,}025-3{,}500=525$.

**Annual limit and reinstatement clauses.** A layer with limit $L$ cannot be used without end. An **annual aggregate limit** caps the total paid over the year, often at $(1+k)L$, where $k$ is the number of **reinstatements**: after a claim that uses up part of the limit, the cover is **restored**, in exchange for a **reinstatement premium**, usually proportional to the part of the limit used (*pro rata as to amount*).

Let us see it on the layer "500 xs 500", with an annual premium of 300 (an amount chosen for the example) and **one** reinstatement at 100%, pro rata as to amount. The three claims hit the layer for $100$, $400$ then $500$. The first two use up $500$ of the limit in total, which is restored: reinstatement premium $300\times100/500=60$, then $300\times400/500=240$, that is, **300**. For the third, the only reinstatement available is exhausted: the claim is paid (the annual limit is $2\times500=1{,}000$, now reached), but nothing is restored. The year's balance: recoveries $1{,}000$, cost of the protection $300+300=600$, **net gain 400**.


The price of a layer is often expressed in one of two ways. The **premium rate** divides the layer's premium by the cedent's **original premium** (the premium of the business covered). The **rate on line** (**ROL**) divides the premium by the **limit** $L$; its inverse, the **payback period**, is the number of years of premium needed to pay for one total loss of the layer. A ROL of 5% corresponds to a payback of 20 years: this is the language of catastrophe layers, which are rarely hit.

| | Proportional | Non-proportional |
|---|---|---|
| Sharing | premiums and claims, same proportion | the claims beyond a threshold |
| Effect on the variance | reduces the scale, not the shape | **cuts the tail** |
| Price | proportion of the original premium (± commission) | priced from exposure and experience (6.2) |
| Interests | aligned: the reinsurer follows the cedent | the cedent keeps the frequency; the reinsurer carries the severity |
| Typical use | financing growth, relieving capital | protecting against large claims and accumulations |

### 6.1.4 Reading a reinsurance program

A cedent rarely buys a single treaty. It stacks **layers**: a quota share or a small "working" excess of loss at the bottom (hit several times a year), per risk excess of loss covers in the middle, a catastrophe cover at the top, sometimes a stop-loss above everything. The **net retention** is what stays with the cedent below the first layer; each layer is sold to one or more reinsurers, who share it between them.

There are three precautions to keep in mind when you read a program.

**The definition of what is covered.** An "event" (a catastrophe) is defined by a period and an area; two storms ten days apart may count as one or as two. **Exclusions** (war, nuclear risks, cyber…) limit the actual cover. **Basis risk** is the gap between what the cedent suffers and what the contract pays.

**The calendar.** A claim that occurs in 2025 may be paid in 2029. Reinsurance recoveries are therefore part of **reserving** (chapter 2, section 2.3): we set reserves for the gross claims **and** for the share that will come back from the reinsurer.

**The strength of the reinsurer.** Reinsurance turns an insurance risk into a **counterparty risk**: the claim on the reinsurer has value only if the reinsurer pays. We will put a number on it in 6.3.4.

> ✅ **Key takeaways.** A proportional treaty shares everything pro rata and relieves capital; a non-proportional treaty pays only the claims that exceed a retention, and cuts the tail of the distribution. The variance of the annual loss comes from the large claims: that is where reinsurance is most effective. A layer is described by its **retention**, its **limit**, its **reinstatements** and its **annual aggregate limit**.

> 📒 **Practice.** Workbook, chapter 6: applications 6.1 and 6.2, exercises 6.1 to 6.5.


## 6.2 Pricing a treaty

How much should the layer "\$1M xs \$1M" cost? The reinsurer answers with a **pure premium** (the expected annual loss of the layer), then with a **loading** for risk and expenses. This section estimates the pure premium in three ways (experience, tail distribution, exposure), compares them with the **programmed truth**, measures the uncertainty of each one, deals separately with catastrophes, and finally goes from the pure premium to the technical premium.

### 6.2.1 Experience: the burning cost and the exposure trap

The most natural method asks: "**how much would the layer have cost in each past year?**". We replay the claims history through the layer, year by year, and take the average. This is the **burning cost** (what the layer has "burned" in the past).

For this average to mean something, each past year must be brought **to the situation of the year covered**. Three corrections are needed:

1. **Develop** the recent claims, whose final amount is not known yet (chapter 2, sections 2.3 and 2.5). In our data, the amounts are final; in practice, this is a step in its own right.
2. **Index** past amounts to the current cost level (claims inflation), **before** applying the layer, since the layer applies to each claim at today's prices.
3. **Adjust for exposure**: a year when the portfolio was smaller would have produced more claims with today's portfolio.

With $C_t$ the loss of the layer in year $t$ and $E_t$ the exposure of that year (number of risks, premiums, sums insured…), the burning cost for the covered year $T$ is
$$\mathrm{BC}=\frac1n\sum_{t=1}^{n}C_t\cdot\frac{E_T}{E_t}.$$

Here the portfolio grows by 3% a year: the 2025 exposure is $1.03^{15}\approx1.56$ times that of 2010. Let us compare the **raw** burning cost (no correction) with the one **adjusted** for exposure, on the following three "per risk" layers.

```python
for a, L in T.LAYERS:
    raw, _ = T.burning_cost(claims, a, L, adjust=False)
    adjusted, _ = T.burning_cost(claims, a, L)
    print(f"{L/1e6:g} xs {a/1e6:g}: raw ${raw/1e6:.2f}M  adjusted ${adjusted/1e6:.2f}M  truth ${T.true_price(a, L)/1e6:.2f}M")
```
<!--output-->
```text
0.5 xs 0.5: raw $3.19M  adjusted $4.07M  truth $4.47M
1 xs 1: raw $1.95M  adjusted $2.50M  truth $2.63M
2 xs 2: raw $0.78M  adjusted $1.01M  truth $1.42M
```

The raw burning cost underestimates the three layers by 29, 26 and 45%: it treats 2010 and 2024 as if the portfolio had always been the same size. Adjusting for exposure removes this **bias** (what remains are gaps of -9%, -5% and -29%, signs included, which come from the **sampling noise** that we will measure in 6.2.4).

![Annual loss of each layer, raw (gray) and brought to the 2025 exposure (blue). The orange line is the true expected annual loss.](figures/ch06-burning.png)

The figure shows what the average hides: the high layer ("\$2M xs \$2M") cost **less than \$0.09 million a year from 2015 to 2021**, then up to \$2.1 million in 2024. A price based on the quiet period alone would have been absurdly low.

> ⚠️ **Indexing is an assumption, not a formality.** Claims inflation is **applied before the layer**, and the layer **amplifies it**: if all claims grow by 4% a year, a claim of \$900,000 becomes about \$1.33 million in ten years, which means that it **enters** the layer "\$1M xs \$1M" that it did not touch before. This is the **leverage effect of inflation on layers**. In our data there is **no** severity inflation: on the claims above \$500,000, the slope of the logarithm of the amount against the year is -0.41% a year (statistically zero). Had we indexed at 4% out of habit, the three layers would have been overestimated by 46, 73 and 86%: an error of **+86%** on the highest layer. The indexation rate must be **estimated and justified**, not inherited.


> 📒 **Practice.** Workbook, chapter 6: application 6.3 and exercises 6.6 and 6.7.

### 6.2.2 Exposure rating

The burning cost needs a history. For a **new treaty**, or a layer that has never been hit, we cannot rely on it. **Exposure rating** starts from another idea: instead of observing what the layer has cost, we **describe how claims are distributed** with an **exposure curve**, and deduce from it the share of the total loss that falls in the layer.

Let $X$ be a claim. The **exposure curve** (or normalized *limited expected value*) is
$$G(d)=\frac{E[\min(X,d)]}{E[X]},$$
the **share of the expected loss that lies below the cap $d$**. The expected loss of a layer "$L$ xs $a$" is then
$$E\bigl[\min(\max(X-a,0),L)\bigr]=E[X]\,\bigl(G(a+L)-G(a)\bigr),$$
since $\min(\max(X-a,0),L)=\min(X,a+L)-\min(X,a)$. Multiplied by the expected number of claims $\lambda$, it gives the pure premium of the layer. In practice, the curve is applied to **each risk with sum insured $V_i$** (the relative cap is $d/V_i$), using curves published for each type of risk: this is what is done for industrial risks, when the history is thin.

Our dataset has no sums insured; we can still **estimate the exposure curve from the claims themselves**, in dollars.

| Cap $d$ (\$) | 100,000 | 250,000 | 500,000 | 1,000,000 | 2,000,000 | 3,000,000 |
|---|---:|---:|---:|---:|---:|---:|
| $G(d)$ | 37.8% | 56.9% | 73.5% | 87.7% | 96.4% | 99.3% |

How to read it: 73.5% of the expected loss lies below \$500,000 per claim; the **remaining 26.5%** come from the parts of claims above \$500,000, and 12.3% from those above \$1 million. In millions of dollars, the layer "1 xs 1" therefore receives $G(2)-G(1)=8.7\%$ of the loss: multiplying by the expected annual loss (249 claims with a mean of \$115,984), we find \$2.52 million, against a true value of \$2.63 million. For the three layers, this "**frequency × empirical severity**" approach gives \$4.11, \$2.52 and \$1.00 million.

#### An example by hand with a Pareto distribution

Suppose that there are 15 claims a year above \$500,000 and that they follow a Pareto distribution with parameter 2: $P(X>x\mid X>u)=(u/x)^2$ with $u=500{,}000$. The expected annual loss of the layer "\$1M xs \$1M", in dollars, is
$$15\int_{1{,}000{,}000}^{2{,}000{,}000}\Bigl(\frac{500{,}000}{x}\Bigr)^2dx=15\times(500{,}000)^2\Bigl(\frac1{1{,}000{,}000}-\frac1{2{,}000{,}000}\Bigr)=15\times125{,}000=1{,}875{,}000.$$
We can see the mechanism: **everything rests on the assumed shape of the tail**. With an exponent of 1.5 (heavier tail), the same layer would cost \$3.11 million; with 3 (lighter tail), \$0.70 million.


> 💡 **Two methods, two kinds of information.** The burning cost says what the layer **has cost**; exposure rating says what the layer **should cost** if claims are distributed as the curve assumes. When the history is rich, the first is more honest; when it is thin, the second is the only one available, and its validity depends on the curve you choose.

### 6.2.3 Fitting a tail distribution: the GPD

The burning cost of the high layer rests on very few claims. To make better use of the information, we **fit a distribution** to the tail and calculate the premium with a formula. Extreme value theory (Volume II, section 6.5) guarantees that, under general conditions, the excesses over a high threshold $u$ follow a **generalized Pareto distribution** (GPD):
$$P(X-u>y\mid X>u)=\Bigl(1+\xi\,\frac{y}{\beta}\Bigr)^{-1/\xi},\qquad y\ge0,$$
where $\xi$ is the **tail index** (the larger it is, the heavier the tail; $\xi\ge1$ makes the mean infinite) and $\beta$ a scale parameter.

For a threshold $u$ and an annual number $\lambda_u$ of claims above it, the pure premium of a layer "$L$ xs $a$" with $a\ge u$ is
$$\lambda_u\int_a^{a+L}\Bigl(1+\xi\,\frac{x-u}{\beta}\Bigr)^{-1/\xi}dx=\lambda_u\,\frac{\beta}{1-\xi}\Bigl[\Bigl(1+\xi\frac{a-u}{\beta}\Bigr)^{1-1/\xi}-\Bigl(1+\xi\frac{a+L-u}{\beta}\Bigr)^{1-1/\xi}\Bigr].$$

> 📐 **Where this formula comes from.** For a claim $X$, $\min(\max(X-a,0),L)=\int_a^{a+L}\mathbf 1\{X>x\}\,dx$. Taking the expected value (swapping integral and expectation, Fubini's theorem) and multiplying by the annual number $\lambda$ of claims, the expected annual loss is $\int_a^{a+L}\lambda P(X>x)\,dx$. Now, for $x\ge u$, $\lambda P(X>x)=\lambda_u\,P(X>x\mid X>u)$, the survival function of the GPD. An antiderivative of $\bigl(1+\xi\frac{x-u}{\beta}\bigr)^{-1/\xi}$ is $-\frac{\beta}{1-\xi}\bigl(1+\xi\frac{x-u}{\beta}\bigr)^{1-1/\xi}$, hence the formula.

Let us fit it at the threshold of \$500,000, with the annual number of claims above the threshold brought to the 2025 exposure.

```python
u = 5e5
excesses = claims["amount"].values[claims["amount"].values > u] - u
xi, _, beta = stats.genpareto.fit(excesses, floc=0)
lam_u = T.exceedance_rate(claims, u)
print(f"n = {len(excesses)}  xi = {xi:.3f}  beta = {beta:,.0f}  lambda_u = {lam_u:.1f} per year")
```
<!--output-->
```text
n = 177  xi = 0.416  beta = 312,975  lambda_u = 15.0 per year
```

We get $\hat\xi=0.416$ and $\hat\beta=312{,}975$ dollars on 177 excesses, that is, 15.0 a year at the 2025 level. The prices given by the formula are \$4.11, \$2.21 and \$1.02 million for the three layers.

> ⚠️ **Choosing the threshold is choosing a model.** If $u$ is too low, the distribution no longer follows the GPD (the body of the distribution gets mixed in); if it is too high, too few points are left. We look at the **stability** of $\hat\xi$ as $u$ varies. The figure below shows it: $\hat\xi$ is 0.22 at the threshold of \$300,000, 0.42 at \$500,000, and -0.15 at \$1 million, where it becomes **negative** (a tail that "stops") although we know that the true tail is very heavy ($\xi=0.55$). At that threshold only 49 excesses are left: the uncertainty band of $\hat\xi$ is wide, and the result is not reliable.

![Left, the mean excess above a threshold; right, the estimated tail index against the threshold, with its uncertainty band.](figures/ch06-gpd.png)

The price of the highest layer depends on this choice. With thresholds of \$300,000, \$500,000 and \$1 million, the price of "\$2M xs \$2M" is \$0.83, \$1.02 and \$0.93 million respectively, while the truth is \$1.42 million. **None** of these figures is wrong as a calculation: they reflect the uncertainty of the model, which should be stated rather than hidden.


Let us put all the estimates side by side, in millions of dollars a year at the 2025 level.

| Layer | Raw burning cost | Adjusted burning cost | Frequency × severity | GPD (threshold 500,000) | **Truth** |
|---|---:|---:|---:|---:|---:|
| \$0.5M xs \$0.5M | 3.19 | 4.07 | 4.11 | 4.11 | **4.47** |
| \$1M xs \$1M | 1.95 | 2.50 | 2.52 | 2.21 | **2.63** |
| \$2M xs \$2M | 0.78 | 1.01 | 1.00 | 1.02 | **1.42** |

Three remarks. The exposure correction is **essential**: the raw figure is far from all the others. The three corrected estimates are **close** to one another: they use the same data, and so share the same random noise. And they are **all below** the truth on the high layer. Is it a bias of the method, or the bad luck of these fifteen years? That is the question of the next section.

> 📒 **Practice.** Workbook, chapter 6: applications 6.4 and 6.5 and exercises 6.8 and 6.9.

### 6.2.4 Measuring the uncertainty: the same price could have been very different

Our fifteen years of observation are **one draw among many possible ones**. To measure the uncertainty of an estimate, we want to know what it would be on other draws. There are two ways to do it.

**The bootstrap by years.** We resample the **years** (with replacement): each year is one observation of the layer's annual loss. We redo the burning cost calculation on each resample, and read off an interval from 2.5% to 97.5%. We resample whole years rather than claims, because claims from the same year share the same exposure. Here is the interval for the three layers:

| Layer | Adjusted estimate | 95% interval (bootstrap) | Relative width |
|---|---:|---|---:|
| \$0.5M xs \$0.5M | \$4.07M | 3.45 to 4.65 | ± 15% |
| \$1M xs \$1M | \$2.50M | 1.77 to 3.20 | ± 29% |
| \$2M xs \$2M | \$1.01M | 0.56 to 1.54 | ± 49% |

The uncertainty **grows as we go up**, because the high layer is hit by few claims: in the history, only 15 claims exceed \$2 million. The truth, which lies inside all three intervals here, would not **necessarily** do so: "95%" is not "always".

**Replaying the experience under the truth.** Since we know the distribution that produced the data, we can relive the "fifteen years of observation" **300 times**, calculate the adjusted burning cost each time, and look at the spread. This is a luxury of simulation: in real life, there is only one history.

| Layer | Mean of the 300 estimates | Coefficient of variation | Share of estimates below the truth |
|---|---:|---:|---:|
| \$0.5M xs \$0.5M | \$4.46M | 8% | 51% |
| \$1M xs \$1M | \$2.63M | 16% | 50% |
| \$2M xs \$2M | \$1.42M | 31% | 51% |

The mean of the estimates is **close to the truth**: the method corrected for exposure is not biased. But its **typical error** is 8%, 16% and 31%: an error of -29% on the high layer (that of our sample) is therefore commonplace, about one standard deviation. A reinsurer and a cedent who agree on the price of the high layer are agreeing on a figure whose uncertainty is **of the same order as the loading they are negotiating**.

![Estimates of the annual loss of each layer: raw burning cost (gray), adjusted burning cost with its bootstrap interval (blue), GPD (violet). The orange line is the truth.](figures/ch06-layers.png)


> 💡 **A premium is an estimate.** With 15 years of data, the "price" of a high layer is a wide range. Reinsurers know this: that is why high layers are priced with **models**, **prudent assumptions** and **loadings**, and not with the observed average alone.

### 6.2.5 Catastrophes: little data, a lot of uncertainty

For catastrophes, the history is thinner still: **17 events in 40 years**. The price of a catastrophe layer rests almost entirely on the **tail model**.

We fit a Pareto distribution $P(X>x)=(x_m/x)^{\alpha}$ to the losses of the years with an event, with a minimum $x_m$ of \$2 million (the smallest observed loss is \$2.11 million). The maximum likelihood estimator of $\alpha$ is $\hat\alpha=n/\sum\ln(x_i/x_m)$, here 1.33, and the frequency of years with an event is 42.5%. The table compares the empirical estimate, the fitted distribution and the truth for three layers, in millions of dollars a year.

| Layer | Empirical | Fitted Pareto | Truth | Bootstrap interval |
|---|---:|---:|---:|---|
| \$5M xs \$5M | 0.46 | 0.39 | **0.54** | 0.11 to 0.89 |
| \$10M xs \$10M | 0.26 | 0.31 | **0.50** | 0.00 to 0.79 |
| \$20M xs \$20M | 0.39 | 0.24 | **0.46** | 0.00 to 1.17 |

The interval of the layer "\$10M xs \$10M" starts at **zero**: some resamples of 40 years have no loss at all in the layer. On these 40 years, the fitted distribution underestimates the tail ($\hat\alpha=1.33$ against a true value of 1.11): the exponent is overestimated, the tail looks lighter, the high layers are underpriced, and the empirical method errs in the same direction. With 17 points, a gap of this size is commonplace: **observations of extreme losses are rare by nature**, and a short sample usually does not contain the worst possible loss.

![Left, the tail of event losses (logarithmic scale): observations, fitted distribution and truth. Right, the annual loss of three catastrophe layers by method.](figures/ch06-cat.png)

For a catastrophe layer, people speak of **ROL** rather than of a percentage of premium. If the layer "\$10M xs \$10M" is sold at its pure price of \$0.50 million, its ROL is 5.0%, a payback period of 20 years: the cedent pays every year, and recovers the equivalent of one full limit, on average, only once in 20 years. The reinsurer has hardly more information than we do: it relies on **catastrophe models** (physical or statistical), which are beyond the scope of this book.


> ⚠️ **When data are missing, the loading is not a luxury.** A catastrophe layer whose expected loss is known only to within a factor of two is bound to be sold with a large loading: it pays for the reinsurer's uncertainty as much as for its risk.

### 6.2.6 From the pure premium to the technical premium

The pure premium is the expected loss. The price charged by the reinsurer, the **technical premium**, adds a **loading** that covers expenses, the cost of capital and the margin. Here are two classic principles, both **illustrative** here (the parameters are those of an example, not those of a market):

- **The standard deviation principle**: $\pi=E[S]+k\,\sigma(S)$, where $S$ is the annual loss of the layer and $k$ a risk aversion coefficient (we take $k=0.15$).
- **The cost of capital principle**: the reinsurer ties up a capital $K$ to carry the risk (the unexpected loss at 99.5%, $K=\mathrm{VaR}_{99.5\%}(S)-E[S]$, see section 3.1) and requires a return of $i$ on this capital: $\pi=E[S]+i\,K$ (we take $i=8\%$).

To calculate them, we need the **distribution** of the layer's annual loss, not just its mean. We simulate it (20,000 years, Poisson number of claims, amounts drawn from the claims distribution):

| Layer | Expected loss | Standard deviation | 99.5% VaR | Capital $K$ | Premium (standard deviation) | Premium (cost of capital) |
|---|---:|---:|---:|---:|---:|---:|
| \$1M xs \$1M | \$2.61M | \$1.43M | \$7.04M | \$4.43M | \$2.82M (+8%) | \$2.96M (+14%) |
| \$2M xs \$2M | \$1.42M | \$1.49M | \$6.45M | \$5.03M | \$1.64M (+16%) | \$1.82M (+28%) |

The higher the layer, the larger the **relative risk** (the standard deviation exceeds the expected loss for the layer "\$2M xs \$2M"), and so the larger the relative loading. A single loading, expressed as a percentage of the pure premium, cannot suit both layers: we have to add 8% to the first and 16% to the second with the standard deviation principle, or 14% and 28% with the cost of capital. The loading follows the **risk**, not the premium.

That leaves the cost of **reinstatements** and any brokerage **commissions**, which come on top of the technical premium. So the final price is not a simple "average plus ten percent": it is a compromise between the reinsurer's model, its appetite, its available capital and the competition of the moment.


> ✅ **Key takeaways.** The pure premium of a layer is estimated from experience (burning cost, **to be adjusted for exposure and for inflation**, which layers amplify), from a tail distribution (GPD), or from exposure (exposure curve); these methods can be compared, but they share the same data. For high layers and catastrophes, the uncertainty is **of the same order as the loading**: it must be measured (bootstrap) and stated. The technical premium adds a loading proportional to the **risk** (standard deviation, cost of capital), not to the pure premium.

> 📒 **Practice.** Workbook, chapter 6: applications 6.3 to 6.8, exercises 6.6 to 6.10.


## 6.3 Choosing a cover

Knowing how to price a layer does not tell us whether to buy it. This section takes the side of the **cedent**: it simulates the annual loss, measures how much volatility and capital each reinsurance program removes, and compares this with its cost. It ends with what can go wrong: a reinsurer that does not pay, a cover that runs out, a price that looks too good.

### 6.3.1 The cedent's model

To compare programs, we need a **model of the cedent's annual result**. Ours is simple on purpose:

- the number of claims in the year follows a Poisson distribution with mean 249 (2025 exposure level);
- each amount is drawn with replacement from the observed claims (we use the **empirical** distribution, not the truth);
- the original premium $P$ is set so that expected claims are **70%** of $P$, expenses **25%** and the expected margin **5%**;
- the gross annual result is $R=0.75\,P-S$, where $S$ is the gross annual loss.

We measure a program with four quantities: the **mean** and the **standard deviation** of the result, the **probability of ruin** (a result below $-C_0$, with a starting capital $C_0$ of \$8 million), and the **unexpected loss** $K=E[R]-q_{0.5\%}(R)$, the capital to hold in order to absorb a 1-in-200 year. $K$ is a simplified version of regulatory capital (99.5% VaR over one year, section 4.2); VaR and expected shortfall are covered in detail in section 3.1.

```python
simu = T.simulate(N=20000, seed=2026)          # 20,000 years at the 2025 exposure level
premium = simu["gross"].mean() / 0.70          # claims 70%, expenses 25%, margin 5%
gross_result = 0.75 * premium - simu["gross"]  # premium net of expenses, minus the claims
K0 = gross_result.mean() - np.percentile(gross_result, 0.5)
print(f"premium ${premium/1e6:.1f}M  mean result {gross_result.mean()/1e6:.2f}  standard deviation {gross_result.std()/1e6:.2f}  K {K0/1e6:.1f}")
```
<!--output-->
```text
premium $41.3M  mean result 2.06  standard deviation 4.95  K 14.3
```

The original premium is \$41.3 million; the mean result is \$2.06 million (5% of the premium), with a standard deviation of \$4.95 million, **more than twice the expected result**: about one year in three shows a loss. One year in 200, the result falls to -\$12.2 million, which gives a $K$ of \$14.3 million. With a capital of \$8 million, the one-year probability of ruin is 3.0%.

> ⚠️ **Limits of the model.** The claims are drawn **from those already observed**: a simulated year cannot contain a claim larger than the largest one observed (\$4,310,320). The tail is therefore **truncated**, and the capital figures below are **minimums**. Nor do we simulate any catastrophic event at this stage (that is the subject of 6.3.3).

### 6.3.2 Comparing programs

Five programs are compared with the case without reinsurance. The prices are **assumptions made for the example**, not quotes: for the excess of loss covers, the premium is the simulated expected recoveries multiplied by $1+$ a loading; for the quota share, the ceded premium is 20% of $P$ and the ceding commission is 25% of the ceded premium (it covers the expenses, see 6.1.2).

| Program | Loading | Annual cost | Standard deviation | $K$ | Capital saved | Cost per \$ saved | Ruin at \$8M |
|------------------------|------------:|----------:|-----------:|----------:|----------:|----------:|--------:|
| None | | | \$4.95M | \$14.25M | | | 3.0% |
| XL \$0.5M xs \$0.5M | 30% | \$1.23M | \$3.89M | \$11.35M | \$2.90M | 0.42 | 2.0% |
| XL \$1M xs \$1M | 35% | \$0.88M | \$3.92M | \$11.25M | \$3.00M | 0.29 | 1.5% |
| XL \$2M xs \$2M | 50% | \$0.50M | \$4.38M | \$12.44M | \$1.82M | 0.27 | 2.0% |
| 20% quota share | commission 25% | \$0.41M | \$3.96M | \$11.40M | \$2.85M | 0.14 | 1.3% |
| Stop-loss \$10M xs \$38M | 40% | \$0.04M | \$4.70M | \$9.22M | \$5.03M | 0.008 | 0.0% |

The **annual cost** is the premium paid minus the expected recoveries: it is the **reinsurer's margin**, what the cedent gives up on average to reduce its risk. The **cost per dollar saved** divides this cost by the capital released ($K$ without reinsurance minus $K$ with it).

![Left, the distribution of the annual result without reinsurance and with three programs. Right, the cost of each program and the capital it saves; the dashed line marks the break-even point for a cost of capital of 8%.](figures/ch06-programs.png)

There is a lot to learn from this table.

**"Working" layers are expensive for what they do.** "\$0.5M xs \$0.5M" is hit about fifteen times a year: the cedent pays a premium of \$5.3 million to recover \$4.1 million on average, that is, an almost certain exchange of money for money, **minus** a loading of \$1.23 million. It releases \$2.9 million of capital, a cost of \$0.42 per dollar saved.

**The quota share is the cheapest of the "general" protections**, because the 25% ceding commission pays back exactly the cedent's expenses: the cost comes down to the share of the expected margin that the cedent hands over to the reinsurer (20% of \$2.06 million, that is, \$0.41 million). It reduces the risk in the same proportion as the cession (20%), but does not target the tail.

**The stop-loss is by far the most efficient per dollar**, because it protects only the extreme (it is triggered in 4.1% of years), exactly where $K$ is located. But it is also the most **fragile**: its price rests on the tail of the distribution, the part we know least well (6.2.4), and a reinsurer will rarely sell it at a loading as low as the assumed 40%.

Differences between similar programs should be read with caution. With 20,000 simulated years, the 0.5% quantile rests on 100 years; its standard error, estimated by bootstrap, is \$0.30 million. A difference in $K$ of a few tenths of a million dollars is not significant.


#### How much should the protection cost?

If the cedent thinks **only** in terms of the cost of capital (one dollar of capital tied up costs it 8% a year), a protection is worth its price when $\text{cost}\le 8\%\times\text{capital released}$. For the three excess of loss covers, this corresponds to **break-even** loadings of 6%, 10% and 15% of the pure premium, far below the assumed loadings (30%, 35%, 50%). **On the cost of capital alone, these layers do not pay for themselves.** So why buy them?

Because the cost of capital is not the only reason. The cedent also buys:

- **stability** (the standard deviation of the result): a listed cedent, a mutual insurer answerable to its members, a company that has to pay regular dividends all value a less volatile result;
- compliance with a **constraint**: a solvency ratio to maintain (section 4.2), a rating to preserve, a probability of ruin not to exceed (the "ruin" column of the table); in this case, it is the **constraint** that sets the need for reinsurance, and the cost is the price of compliance;
- **capacity** to underwrite larger risks, whose margin makes up for the cost.

> 💡 **A program is judged on a table, not on a single number.** Cost, volatility, capital, ruin: we look at all four, and decide according to what really constrains the cedent. A program that saves a lot of capital at a high cost is "good" only if capital really is scarce.

> 📒 **Practice.** Workbook, chapter 6: application 6.9 and exercises 6.11 and 6.12.

### 6.3.3 What about catastrophes?

Let us now add the annual loss from catastrophic events. We draw it in **three ways**, all of which we met in 6.2.5: by sampling with replacement from the 40 **observed** years, from the **fitted Pareto** distribution ($\hat\alpha=1.33$), and under the **truth** ($\alpha=1.11$).

The reinsurer offers a **tower** of three layers: \$5M xs \$5M, \$10M xs \$10M and \$20M xs \$20M, which covers event losses up to \$40 million. We assume that its price is **1.5 times the expected loss under the truth** (the reinsurer has catastrophe models): \$2.26 million a year. The cedent, for its part, judges the value of the tower with **its own** catastrophe model.

| The cedent's view of catastrophes | Mean cat loss | 99.5% cat loss | $K$ without tower | $K$ with tower | Capital saved | Cost per \$ saved |
|------------------------------|-----------:|-----------:|-----------:|-----------:|-----------:|-----------:|
| Observed years (resampling) | \$2.7M | \$35.6M | \$37.1M | \$15.1M | \$22.0M | 0.05 |
| Fitted Pareto | \$2.8M | \$47.2M | \$44.7M | \$18.2M | \$26.6M | 0.05 |
| **Programmed truth** | \$5.7M | \$114.2M | \$108.0M | \$74.5M | \$33.5M | 0.02 |

Three observations. First, **catastrophes dominate everything**: with them, $K$ goes from \$14.3 million to \$37.1 million even in the most optimistic view, almost the level of the premium (\$41.3 million): the cedent of our example **cannot carry** this risk without reinsurance. Second, **the cedent's view changes the value of the tower**: with the observed years alone, the tower seems to cost \$0.05 per dollar of capital released; with the truth, \$0.02. Short data make the protection look **less attractive than it is**, because they underestimate the tail (6.2.5). Finally, even with a tower up to \$40 million, the remaining capital is \$74.5 million under the truth: **above \$40 million, the cedent carries everything**, and a single \$100 million event is enough to ruin the portfolio. A tower is sized on what you are prepared to lose, not on what the data show.


### 6.3.4 Counterparty, exhaustion and prices that are too low

Reinsurance moves risk; it does not remove it. Three weak points deserve a number.

#### Counterparty risk

A claim on a reinsurer has value only if the reinsurer pays. Let us simulate the **stop-loss** of the previous table in three worlds: a reinsurer that is **always solvent**; a reinsurer that defaults with a probability of 0.5% a year, **independently** of the claims, and then pays only half of the recoveries; and a reinsurer that defaults with a probability of 10% **precisely in the years when the gross loss exceeds its 99th percentile** (a default linked to a major event, which often strikes several cedents at once).

| World | Probability of ruin at \$8M |
|---|---:|
| No reinsurance | 2.98% |
| Reinsurer always solvent | 0.04% |
| Independent default (0.5% a year) | 0.05% |
| Default linked to large losses (10% in the worst 1%) | 0.14% |

An **independent** default changes the result little (ruin stays close to 0.05%). A default **correlated with the claims** (0.14%) multiplies the probability of ruin by 3.2 compared with the perfect case: the reinsurer is missing **when we need it most**. This is **wrong-way risk**. The remedies are **diversification** across reinsurers, a minimum **rating** requirement, the posting of **collateral**, and termination clauses in the event of a downgrade.

#### Running out of cover

Let us go back to the layer "\$2M xs \$2M". If it is sold with one **reinstatement** (annual limit of \$4 million, that is, twice the limit), the annual loss of the layer reaches this cap in 7.7% of years. With no reinstatement (cap of \$2 million), the cover runs out in 36.6% of years, and **the share of expected losses that is not covered** is 26%: the annual limit takes out of the layer's price what it takes out of the cover.

#### A price that is too low

A reinsurance offer that is cheaper than the others may be a bargain or a hidden risk. The points to check are always the same:

> ⚠️ **When the price is too good, find out where the risk has gone.**
> 1. **An annual limit that is too low**: with no reinstatement, the layer "\$2M xs \$2M" covers only 74% of expected losses; compare its price with that of a layer that can be reinstated.
> 2. **A narrow definition of the event** (a window that is too short, a restricted area): the layer is not triggered when the cedent needs it.
> 3. **Exclusions** nobody has put a number on, which take the costly scenarios out of scope.
> 4. **A weak rating** of the reinsurer, or a panel of reinsurers that is too concentrated: counterparty risk.
> 5. **A price driven by the cycle**: in a soft market, the price falls below its sustainable level, then climbs back sharply; what is cheap this year is expensive to renew.
> 6. **Basis risk**: the trigger index does not follow the cedent's actual losses.


### 6.3.5 A method for deciding

> 🧭 **In practice: choosing a cover.**
> 1. **State what the constraint is**: solvency ratio, acceptable probability of ruin, volatility of the result, underwriting capacity. Without a clear constraint, the cost of capital alone almost always concludes "do not reinsure".
> 2. **Model the gross annual loss** (frequency × severity, catastrophes separately) and say what the model cannot do (truncated tail, few observations).
> 3. **Put numbers on each program**: expected cost, standard deviation, capital saved, ruin, **cost per dollar of capital saved**.
> 4. **Test the sensitivity**: to the tail (observed view against fitted view), to the loading, to the threshold, to future exposure.
> 5. **Look at the counterparty**: rating, concentration, correlation with the claims.
> 6. **Read the clauses**: retention compared with capital (if the retention exceeds what the capital can absorb, the cedent is ruined before the cover comes into play), annual limits, reinstatements, definitions.
> 7. **Reassess every year**: exposure grows, market prices move, models age (section 3.4 for the validation of these models).

> ✅ **Key takeaways.** A reinsurance program is judged on **four criteria**: cost, volatility, capital, constraint. On the cost of capital alone, low layers rarely pay for themselves; the value of reinsurance lies in the **constraint** it makes it possible to meet. Short data **underestimate the tail**: catastrophe protection is worth more than the observations suggest. A reinsurer is a **counterparty** (above all if its default is correlated with the claims), and a low annual limit takes out of the cover what it takes out of the price.

> 📒 **Practice.** Workbook, chapter 6: applications 6.9 and 6.10, exercises 6.11 and 6.12.


## Chapter 6 summary

You can now:

- **explain** why a cedent reinsures: not to lower its average cost, but to **stabilize** its result, gain **capacity** and **save capital**; and why the variance of the annual loss comes from the large claims, which pooling does not smooth out (a gross coefficient of variation of 17.1%, and 11.7% once claims are capped at \$500,000);
- **tell** **proportional** treaties (quota share, surplus share: same proportions of premiums and claims) from **non-proportional** ones (excess of loss "limit xs retention", per event, stop-loss), calculate by hand what each one cedes on eight claims (1,207.5, 2,560 and 1,000 out of 4,025), and read the **reinstatements**, the **annual aggregate limit**, the **premium rate** and the **ROL**;
- **estimate** the pure premium of a layer by the burning cost (**to be adjusted for exposure and inflation**), by a **GPD** tail distribution (with its closed formula) and by **exposure** (the curve $G(d)$);
- **measure the uncertainty** with the bootstrap by years, and know that the typical error of a price based on fifteen years of history is 8%, 16% and 31% for three higher and higher layers;
- **handle** catastrophes with little data (a Pareto distribution fitted on 17 events, layers whose expected loss is uncertain to within a factor of two), and go from the pure premium to the **technical premium** (standard deviation, cost of capital);
- **compare** programs on four criteria (cost, volatility, capital, ruin) through the **cost of one dollar of capital saved**, assess the effect of a catastrophe tower according to your view of the tail, and put numbers on **counterparty risk** and on a cover that **runs out**.

The chapter has put numbers on ideas that often stay qualitative.

| What we saw | Measured result |
|---|---|
| Raw burning cost against exposure-adjusted | underestimated by 26 to 45% without the adjustment |
| Indexing at 4% out of habit, when severity is stable | layers overestimated by 46 to 86% |
| GPD at the \$1 million threshold | $\hat\xi=-0.15$ (truth 0.55): threshold too high, too few points |
| Bootstrap on the layer \$2M xs \$2M | 95% interval from \$0.56 to \$1.54 million (truth 1.42) |
| Catastrophes: $\hat\alpha$ on 17 events | 1.33 against a true value of 1.11 |
| Cost per dollar of capital saved | stop-loss 0.008; quota share 0.14; excess of loss from 0.27 to 0.42 |
| Reinsurer's default linked to large losses | probability of ruin multiplied by 3.2 |

The thread of the chapter fits in one sentence: **the price of a protection is an uncertain estimate of a rare risk, and its value depends on what constrains the cedent**. The uncertainty of the price is of the same order of magnitude as the loading being negotiated; short data underestimate the tail; a cover is never stronger than the contract and the reinsurer behind it.

> ⚠️ **An honest reminder.** The claims and the catastrophes are **simulated**: we were able to compare the estimates with the truth, which nobody can do in practice. The loadings, the cost of capital (8%), the expense structure (25%) and the prices of the programs are **assumptions made for the example**, not market conditions. Catastrophe models, the modeling of dependence between lines of business, and the accounting and prudential treatment of reinsurance are beyond the scope of this chapter.

> 📒 **Practice.** Workbook, chapter 6: applications 6.1 to 6.10 (sharing eight claims between three treaties, coefficient of variation and retention, burning cost, exposure curve, GPD, bootstrap, catastrophe layer, risk loading, comparing programs, counterparty and exhaustion) and exercises 6.1 to 6.12.

Chapter 7 changes the subject: it connects what we **owe** (an insurer's liabilities) to what we **own** (its investments), with asset-liability management and portfolio theory.


---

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


## 7.1 Asset-liability management

A life insurer collects premiums today and pays out sums in ten, twenty or forty years; a retail bank takes deposits that can leave tomorrow and lends for years. In both cases, **time** is the product, and the **interest rate** is the price of time. This section teaches you to measure, with a single number (duration), how much the value of a promise and the value of an investment change when rates move, then to build the liability of a whole portfolio from life tables.

### 7.1.1 The balance sheet as two schedules

A simplified balance sheet sets three lines against each other: the **asset** $A$ (what we own: bonds, real estate, equities, loans), the **liability** $L$ (what we owe: reserves for future benefits, deposits) and the **own funds**, or **surplus** $S=A-L$. The surplus is the cushion that absorbs bad surprises; it is what the regulator watches (chapter 4).

What makes the job delicate is that $A$ and $L$ are not amounts but **schedules**: payments at dates $t=1,2,3,\dots$ Their value today is their **present value**, calculated with the yield curve. When the curve shifts, $A$ and $L$ change in value, **by different amounts** if their schedules differ. Two complementary readings coexist:

- the **economic value**: $S=A-L$, the present value of the assets minus the present value of the liabilities, which answers "what would the company be worth if it were wound up under today's conditions?";
- **current earnings**: a bank's interest margin, or an insurer's investment income, which answers "how much are we earning this year?".

The two can tell opposite stories: a rise in rates reduces the market value of a bond portfolio (economic value falls) and later increases its reinvestment income (earnings rise).

| | Life insurance | Retail bank |
|---|---|---|
| **Liability** | death and annuity benefits, **long** | demand and term deposits, **short** |
| **Asset** | bonds, real estate, equities | loans, **longer** than the liability |
| **Main interest rate risk** | a **fall** in rates: the liability (longer) gains more value than the asset | a **rise** in rates: the cost of deposits goes up faster than the yield on loans |

> 💡 **Intuition.** Picture two buckets of water hanging from ropes of different lengths. If the wind (the interest rate) sets them swinging, the longer one swings more. Asset-liability management means adjusting the ropes so that **the two buckets swing together**.

### 7.1.2 Present value, duration, and convexity

A security that pays the cash flows $F_1, F_2, \dots, F_n$ at dates $1, 2, \dots, n$ (in years) is worth, at a single rate $y$ (annual compounding):

$$P(y)=\sum_{t=1}^{n}\frac{F_t}{(1+y)^t}.$$

**An example worked by hand.** A three-year bond with a face value of \$100 and a coupon of \$4 a year, when the rate is 3%:

| Date $t$ | Cash flow $F_t$ | Factor $1.03^{-t}$ | Present value | $t$ × present value |
|---|---|---|---|---|
| 1 | 4 | 0.9709 | 3.883 | 3.883 |
| 2 | 4 | 0.9426 | 3.770 | 7.541 |
| 3 | 104 | 0.9151 | 95.175 | 285.524 |
| **Total** | | | **102.829** | **296.948** |

The price is \$102.829. The **Macaulay duration** is the average date of the cash flows, weighted by their present value: $D_{\text{Mac}}=296.948/102.829\approx2.888$ years. The intermediate coupons pull it below the three years of the maturity.

> 📐 **Proof: what duration measures.** We differentiate the price with respect to the rate:
> $$\frac{dP}{dy}=-\sum_{t}\frac{t\,F_t}{(1+y)^{t+1}}=-\frac{1}{1+y}\sum_t t\,\mathrm{PV}_t=-\frac{D_{\text{Mac}}}{1+y}\,P .$$
> We call $D_{\text{mod}}=D_{\text{Mac}}/(1+y)$ the **modified duration**. Hence $dP/P=-D_{\text{mod}}\,dy$: the modified duration is the **relative change in the price for a 1 point rise in the rate, up to the sign** (in percent per point). A second derivative gives
> $$\frac{d^2P}{dy^2}=\sum_t\frac{t(t+1)F_t}{(1+y)^{t+2}},$$
> and the **convexity** $C$ is this second derivative divided by the price:
> $$C=\frac{1}{P}\frac{d^2P}{dy^2}=\frac{1}{P(1+y)^2}\sum_t t(t+1)\,\mathrm{PV}_t .$$
> The second-order Taylor expansion reads
> $$\frac{\Delta P}{P}\;\approx\;-D_{\text{mod}}\,\Delta y+\tfrac12\,C\,\Delta y^2 .$$

For our bond: $D_{\text{mod}}=2.888/1.03\approx2.804$ and $C\approx10.75$. If the rate rises by 1 point (from 3% to 4%), duration alone predicts a change of −2.804%, and convexity adds $\frac12\times10.75\times0.01^2\approx+0.054\%$, for a total of −2.750%. The **exact** price at 4% is \$100.000 (the coupon equals the rate: the bond is worth its face value), hence a fall of \$2.829, or −2.751%. The two-term approximation is good; the one-term approximation **overstates** the fall by about 0.05 points (convexity, being positive, cushions it).


![Price of a three-year bond (4% coupon) as a function of the rate. The curve is **convex**: the tangent at 3% (duration) underestimates the price whether the rate falls or rises, and the parabola (duration plus convexity) follows the curve closely.](figures/ch07-price-rate.png)

Three things to remember. **The modified duration of a zero-coupon bond of maturity $m$ is $m/(1+y)$**: there is a single cash flow, so the average date is $m$. **The longer the schedule, the larger the duration.** **Convexity is always positive** when the cash flows are positive: for the same duration, a more spread-out schedule is more convex, and therefore does better when rates move a lot in either direction.

> ⚠️ **Pitfall: duration is a slope, not a guarantee.** It describes a **small**, **parallel** shift of the curve. For a 3 point shock, or a curve that changes shape, the cash flows must be **revalued** on the new curve (full revaluation), which is what the rest of the chapter does.

> 📒 **Practice.** Workbook, chapter 7: application 7.1 (price, duration, and convexity of a bond), exercises 7.1 to 7.3.

### 7.1.3 The liability of a life insurance portfolio

A **death benefit** contract promises to pay a sum if the insured dies during the term of the contract (**term insurance**) or at any time (**whole life insurance**). The insurer's liability is therefore a **random** schedule, whose **expected value** we calculate: at date $t$, the expected cash flow of a contract is the sum insured multiplied by the probability of dying between $t-1$ and $t$.

For an insured aged $x$ today, let $q_x$ be the probability of dying within the year at age $x$, and ${}_tp_x=\prod_{j=0}^{t-1}(1-q_{x+j})$ the probability of surviving $t$ years. The expected cash flow at the end of year $t$ is
$$F_t=\text{sum insured}\times {}_{t-1}p_x\times q_{x+t-1},$$
as long as the contract is in force. (Life tables, survival probabilities and calculations on the length of life are the subject of chapter 5.)

The table of $q_x$ is calculated from the deaths and exposures of the population, by sex and age, added up over 2015–2019 (mortality depends on age and year, and a single year would be too noisy at the oldest ages). The insured do not die like the population: we **measure** the gap with the ratio of observed deaths to expected deaths (*actual to expected*, A/E) on the portfolio's history. Here it is 0.783: the insured die about 78% as often as the population (insured people are selected, and so in better health). This ratio is applied to the table to project the benefits (the programmed truth is 0.75; the measurement in this chapter is approximate, see section 5.1 for a finer version).

We keep the contracts in force on January 1, 2020: those whose insured did not die in 2015–2019 and whose term has not expired, that is, 16,908 contracts out of 20,000.


```python
flows, n = T.liability_flows(portfolio, table, b.ae)   # expected benefits per year, t = 1 … 45
rates = T.annual_rates(last_curve)                     # zero-coupon rates at maturities 1 … 45
L0 = T.present_value(flows, rates)                     # present value of the liability
print(f"{n} contracts; ${L0 / 1e6:.1f}M")
```
<!--output-->
```text
16908 contracts; $460.2M
```

The first line builds the schedule from the contracts and the table, the second interpolates the yield curve of the last month (flat beyond 30 years), the third discounts. The total nominal benefits come to \$716M; their present value is **\$460.2M**. In value, then, the liability is **much smaller** than the sum of the payments: money paid in twenty years is worth less than money paid tomorrow.


![Expected death benefits of the portfolio by year (light bars) and their present value on the yield curve of the last month (dark bars). The schedule stretches over 45 years, with a tail of whole life contracts.](figures/ch07-liability-flows.png)

For this schedule, the Macaulay duration is **16.6 years**, the modified duration 16.2 and the convexity 408. For this insurer, a 1 point fall in all rates therefore inflates the liability by about 16% (plus a little convexity), on the order of \$85M: this is **the** risk of this portfolio.


> ⚠️ **What this liability leaves out.** No future improvement in mortality (the 2015–2019 table is frozen, whereas progress in longevity would delay or reduce actual deaths), no **lapses** (a policyholder who cancels makes the cash flow disappear), no management expenses, no profit sharing, no options hidden in the contracts (interest rate guarantees). Each of these simplifications **changes the duration**. The full calculations belong to life actuarial science (chapter 5) and, on the regulatory side, to the *best estimate* (section 4.2).

> 📒 **Practice.** Workbook, chapter 7: application 7.2 (building the liability of a life portfolio), exercise 7.3.

### 7.1.4 The duration gap and immunization

Suppose the mutual insurer invests its assets in bonds. How long must the bond portfolio be for the surplus not to move when rates move?

For a parallel shift $\Delta y$ of the curve, $\Delta A\approx-D_A\,A\,\Delta y$ and $\Delta L\approx-D_L\,L\,\Delta y$, so
$$\Delta S=\Delta A-\Delta L\approx-\big(D_A\,A-D_L\,L\big)\,\Delta y .$$
The quantity $D_A\,A-D_L\,L$ is the **dollar duration gap** (the sensitivity of the surplus to the level of rates). To cancel it, we need
$$D_A=D_L\times\frac{L}{A}.$$

> ⚠️ **The trap of naive matching.** Many beginners make **the durations** equal ($D_A=D_L$) and believe the risk is gone. It is gone only if $A=L$. When the asset is worth 10% more than the liability, the same duration gives the asset a **dollar** sensitivity that is 10% larger. We need $D_A=D_L\times L/A$, here 14.71 years instead of 16.18.

To see this, let us compare four portfolios of zero-coupon bonds, all of value $A_0$: (a) a portfolio of maturity 5 years; (b) a portfolio of maturities 10 and 20 years with the same duration as the liability (**naive** matching); (c) the same one, with duration $D_L\times L/A$ (**dollar** matching); and (d) a **barbell** of maturities 5 and 30 years, with the same duration as (c). The table gives the change in the surplus, in millions of dollars, after a parallel shift $\Delta y$ of the rates, with **full revaluation** (every cash flow is discounted again).

```text
       (a) 5 years  (b) naive  (c) dollar  (d) barbell
-3 pt       -261.9      -12.8       -48.3         -1.2
-1 pt        -59.5        5.1        -3.6          0.0
+1 pt         41.9       -8.9        -2.5          0.1
+3 pt         91.4      -29.9       -15.6          0.8
```


Reading the table. Portfolio (a), too short, **loses** \$262M of surplus if rates fall by 3 points: it is not sensitive enough to keep up with the liability, which swells. **Naive** matching (b) does better, but it leaves a first-order exposure: the same duration on an asset larger than the liability creates a sensitivity **to rising rates** (−\$8.9M for +1 point, +\$5.1M for −1 point). **Dollar** matching (c) reduces this residue, but what is left is **negative in both directions** (−\$48.3M at −3 points, −\$15.6M at +3 points): this is a lack of **convexity**. Only the **barbell** (d) is almost insensitive in both directions (−\$1.2M at −3 points, +\$0.8M at +3 points).


![Change in the surplus (in millions of dollars) after a parallel shift of the yield curve, for four ways of investing the asset. The 5-year portfolio follows badly; naive matching is not enough; dollar matching leaves a lack of convexity (negative in both directions); the barbell, more convex than the liability, stays close to zero.](figures/ch07-surplus-shocks.png)

> 📐 **Redington's conditions (1952).** A balance sheet is **immunized** against small parallel shifts of the rates if: (i) the present value of the asset equals that of the liability (or exceeds it), (ii) the **dollar sensitivities** are equal ($D_A\,A=D_L\,L$), and (iii) the **dollar convexity of the asset exceeds that of the liability** ($C_A\,A\ge C_L\,L$). Indeed, to second order,
> $$\Delta S\approx-\big(D_AA-D_LL\big)\Delta y+\tfrac12\big(C_AA-C_LL\big)\Delta y^2 ,$$
> and under (ii) the first term vanishes; under (iii), the second is positive: the surplus **can only increase**, whatever the direction of the (small) shock. Here, the convexity of the liability is 408, relative to $L$. On the same base, that of the asset is $C_A\,A/L$: 280 for portfolio (c), concentrated on maturities 10 and 20 years, which violates (iii); 411 for the barbell (d), at maturities 5 and 30 years, which satisfies it. **The maturities of the asset must bracket those of the liability.**

This condition is **local** and **parallel**: Redington's immunization is the seat belt, not the parachute.

> ✅ **Key takeaways.** (1) The sensitivity of the surplus is $D_A\,A-D_L\,L$: making the durations equal is not enough if $A\neq L$. (2) To avoid the risk of losses in both directions, the asset must be **more convex** than the liability (barbell). (3) This protects only against **parallel** shifts of the curve, which the next subsections put to the test.

> 📒 **Practice.** Workbook, chapter 7: application 7.3 (matching the asset to the liability), exercises 7.4 and 7.5.

### 7.1.5 When the curve does not shift in parallel

A real curve **shifts** (level), **tilts** (gap between short and long rates) and **bends** (curvature). To measure the exposure to each part of the curve, we calculate **key rate durations**: we move a single node of the curve by 1 basis point (0.01%), interpolate, and read the change in value. For our liability, a rise of 1 basis point at each node gives:

```text
Change in the liability for +1 basis point at that node alone ($ thousand):
1      -2
2      -4
3      -9
5     -19
7     -32
10   -111
20   -196
30   -373
```


The liability is exposed above all to the **30-year** node (\$373,000 for one basis point): since the curve is extended flat beyond 30 years, this node alone carries all the cash flows beyond 30 years, and a share of those that fall between 20 and 30 years. Next come the 20-year node (\$196,000) and the 10-year node (\$111,000). The sum of the nodes (\$744,000) gives back the sensitivity to a parallel shift of the whole curve (\$744,000 for one basis point), because the interpolation is linear. An asset that is "dollar matched" on overall duration can therefore be **badly matched node by node**.

Let us test this on portfolio (c), with three shocks of comparable size: parallel (+1 point), **steepening** (short rates −0.5 points, long rates +1 point from ten years on) and **flattening** (short rates +1 point, long rates −0.5 points). We revalue everything.

```text
change in value ($ million)
                        liability  asset  surplus
parallel +1 pt              -65.9  -68.4     -2.5
steepening (-0.5 / +1)      -61.2  -68.4     -7.2
flattening (+1 / -0.5)       34.7   38.9      4.2
```


The parallel shock costs \$2.5M (the lack of convexity seen above). The steepening costs \$7.2M, about three times more: the asset, invested at 10 and 20 years, loses as much as under the parallel shock, but the liability falls less, because its near cash flows gain value when short rates fall. The flattening brings in \$4.2M. **Overall duration says nothing about the way the curve changes shape**: this is why regulators and managers test several curve scenarios (section 3.2).

> 📒 **Practice.** Workbook, chapter 7: application 7.4 (curve shocks and key rate durations), exercise 7.12.

### 7.1.6 The bank: the repricing schedule

A retail bank cares first about its **net interest income** (NII) over the coming year. The tool for this is a **repricing gap** table: we sort the rate-sensitive assets and liabilities by the date on which their rate will be reset, then calculate the gap (asset − liability) in each time band.

**An example by hand** (amounts in millions of dollars):

| Repricing band | Assets | Liabilities | Gap | Share of the year left after repricing |
|---|---|---|---|---|
| under 3 months | 200 | 430 | −230 | 0.875 |
| 3 to 12 months | 150 | 250 | −100 | 0.375 |
| 1 to 5 years | 400 | 170 | +230 | 0 |
| over 5 years | 250 | 100 | +150 | 0 |
| **Total rate-sensitive** | 1,000 | 950 | +50 | |

(The remaining \$50M is the bank's own capital, which bears no interest rate.) A **parallel** rise of 1 point in rates changes the year's income by
$$\Delta\text{NII}\approx\sum_i \text{gap}_i\times\text{share}_i\times\Delta y=\big(-230\times0.875-100\times0.375\big)\times0.01=-2.39$$
million dollars, since only the bands that reprice **before the end of the year** benefit (or suffer) from the new rate, and only for the part of the year that is left. This bank, which funds long fixed-rate loans with deposits that reprice quickly, **loses** when rates rise and gains when they fall: exactly the opposite of the insurer in the previous section.


> ⚠️ **What the repricing table does not see.** Demand deposits have no contractual maturity: their behavior (stability, rate paid) is a **model**; customers repay their loans early when rates fall; a rise in rates is not always passed on in full to lending rates. Banks complete the table with a simulation of net interest income and with the economic value of equity, calculated as in 7.1.4 with the durations of the asset and the liability.

> 📒 **Practice.** Workbook, chapter 7: exercise 7.12 (a bank's repricing schedule).

### 7.1.7 Replaying the history of interest rates

One concrete way to feel the risk is to **replay** the 120 months of curves in `yield_curve.csv` on the toy balance sheet: each month, we revalue the same liability schedule and the same zero-coupon portfolios on that month's curve (we ignore the passing of time and any purchases or sales: this is a test of **static sensitivity** to past curves).


![Left: 5-year and 20-year rates over the 120 simulated months; the orange zone is the rate-hike cycle (months 60 to 90). Right: surplus, as a percentage of the initial liability, of four asset portfolios revalued on each curve. The short portfolio gains during the rise (the liability loses more than the asset); the matched portfolios stay much closer to 10%.](figures/ch07-rate-replay.png)

The value of the liability ranges from **\$325M** (month 85, the peak of the rate-hike cycle) to **\$484M** (month 27): a swing of more than 30% for a portfolio whose benefits do not change by a single dollar. The surplus of the 5-year portfolio fluctuates with a standard deviation of 6.1 points of liability, from 7% to 28%; naive matching brings the standard deviation down to 1.5 points, dollar matching to 0.6 points.

One lesson, which section 7.3 will put into numbers: **the risk of this portfolio is a fall in rates, not a rise**. Just read the chart: the short portfolio gets richer when rates go up, but sees its surplus drop from 27% of the liability in month 90 to 10% in month 120, when rates come back down. An insurer whose liability is longer than its asset is never protected: it is making a **bet** on the direction of rates.

> ✅ **Key takeaways.** (1) A schedule is summed up by its present value, its duration (slope) and its convexity (curvature). (2) The surplus moves with $D_A\,A-D_L\,L$: the duration gap is measured **in dollars**. (3) The dollar convexity of the asset must exceed that of the liability. (4) A curve that changes shape (slope, curvature) calls for key rate durations and **full revaluations**. (5) The risk of a long liability is a **fall** in rates.

> 📒 **Practice.** Workbook, chapter 7: applications 7.1 to 7.4 and exercises 7.1 to 7.5 and 7.12.


## 7.2 Portfolio theory

The previous section took the **liability** as given. This one deals with the **asset** alone: we have capital and a few asset classes with uncertain returns; how should we split it? In 1952 Harry Markowitz proposed an answer that rests on one idea: **the risk of a portfolio is not the average of the risks of its components**, because the components do not all move together.


### 7.2.1 Return and risk of a portfolio

Take $n$ assets with random returns $r_1,\dots,r_n$, expected returns $\mu=(\mu_1,\dots,\mu_n)$ and covariance matrix $\Sigma$ (with general term $\sigma_{ij}=\rho_{ij}\sigma_i\sigma_j$). A portfolio is a vector of weights $w=(w_1,\dots,w_n)$ that add up to 1. Its return has mean and variance
$$\mu_p=w^\top\mu,\qquad \sigma_p^2=w^\top\Sigma\,w=\sum_{i,j}w_iw_j\sigma_{ij}.$$
The mean is the average of the means: nothing surprising. The variance, however, contains the **covariances**: this is the key to diversification.

**Two assets, by hand.** A risky asset ("equities": $\mu_1=6\%$, $\sigma_1=20\%$) and a safe asset ("bonds": $\mu_2=3\%$, $\sigma_2=5\%$), with correlation $\rho$. For a half-and-half portfolio, the expected return is 4.5% whatever $\rho$ is, and the variance is
$$\sigma_p^2=0.25\times0.04+0.25\times0.0025+2\times0.25\times\rho\times0.20\times0.05=0.010625+0.005\,\rho .$$

| Correlation $\rho$ | Variance | Standard deviation of the 50/50 portfolio |
|---|---|---|
| −0.5 | 0.008125 | 9.01% |
| 0.2 | 0.011625 | 10.78% |
| 1 | 0.015625 | 12.50% |

At $\rho=1$, the standard deviation is the average of the standard deviations (12.5% = 0.5 × 20% + 0.5 × 5%): no diversification at all. At $\rho<1$, it is **strictly lower**: we get the same expected return with less risk. This is the only "free lunch" in finance.


### 7.2.2 The efficient frontier with two assets

Let the weight $w$ of the risky asset vary between 0 and 1. The pairs $(\sigma_p,\mu_p)$ draw a curve: the **frontier**, which goes from the 100% safe portfolio ($w=0$) to the 100% risky portfolio ($w=1$). Its shape depends on $\rho$: a straight line if $\rho=1$, a curve that bends further and further as $\rho$ decreases.

> 📐 **The minimum-variance portfolio with two assets.** With weights $w$ and $1-w$,
> $$\sigma_p^2=w^2\sigma_1^2+(1-w)^2\sigma_2^2+2w(1-w)\rho\,\sigma_1\sigma_2 .$$
> We differentiate with respect to $w$ and set the result to zero:
> $$w^\star=\frac{\sigma_2^2-\rho\,\sigma_1\sigma_2}{\sigma_1^2+\sigma_2^2-2\rho\,\sigma_1\sigma_2}.$$
> The denominator is positive (it is the variance of $r_1-r_2$). The numerator is **negative** if $\rho>\sigma_2/\sigma_1$, in which case $w^\star<0$: without short sales, the smallest variance is then reached with 0% of the risky asset.

With our numbers, $\sigma_2/\sigma_1=0.25$. For $\rho=0.2$, $w^\star=0.0005/0.0385\approx0.013$: we hold almost nothing but the safe asset, with a few equities that **reduce** the risk (the smallest standard deviation, 4.99%, is below 5%). For $\rho=0.5$, the numerator is negative, and the minimum-variance portfolio is 100% bonds (5.0%).


![Frontier of two assets (equities: expected return 6%, standard deviation 20%; bonds: 3% and 5%) for three correlations. The lower the correlation, the more the curve bends to the left: for the same return, we take less risk.](figures/ch07-frontier-2assets.png)

### 7.2.3 Five assets: the frontier on our data

Let us move on to the five asset classes in `market_returns.csv`. The parameters $\mu$ and $\Sigma$ are **estimated** on the 4,000 days of history (mean daily returns × 252, covariances × 252): this is a first convention, and section 7.2.6 will show what it hides. The frontier is calculated by numerical optimization: for each target return, we look for the minimum-variance weights, adding up to 1, with **no short sales** (weights that are never negative).

```python
mu, S = T.annual_stats(rets)               # mean returns and covariance, annualized
w_min = T.min_variance(S)                  # minimum-variance portfolio
w_tan = T.tangency(mu, S, rf=0.015)        # portfolio with the highest Sharpe ratio (risk-free rate 1.5%)
```

The **Sharpe ratio** of a portfolio is $(\mu_p-r_f)/\sigma_p$: the return in excess of the risk-free rate, per unit of risk. The **tangency portfolio** is the one that maximizes it; we find it by drawing, from the point $(0,r_f)$, the steepest line that touches the frontier.

```text
             return (%)  volatility (%)  min. variance weights (%)  tangency weights (%)
equities_A          5.6            18.7                        1.9                   3.8
equities_B          4.3            22.8                        1.2                   0.0
bonds               4.0             4.4                       88.8                  84.0
real_estate         5.7            13.2                        6.2                  12.2
commodities        -2.9            22.0                        1.9                   0.0

minimum-variance portfolio: 4.09 % volatility, 4.03 % return
tangency portfolio        : 4.19 % volatility, 4.29 % return
```


Three observations. **(1)** The minimum-variance portfolio is almost entirely in bonds (89%): they are by far the least volatile asset. **(2)** So is the tangency portfolio (84% bonds, 12% real estate): on this history, the Sharpe ratio of bonds (0.58) crushes that of equities (0.22 for index A). **(3)** The equally weighted portfolio (20% in each class) has a volatility of 11.7% for a return of 3.4%, a Sharpe ratio of 0.16: optimization gains a lot, **on the history**. Section 7.2.6 asks whether this gain survives in the future.


![Five asset classes from `market_returns.csv`: the assets taken alone (dots), 3,000 random portfolios (gray cloud), the efficient frontier without short sales (blue curve), the minimum-variance portfolio and the tangency portfolio, with the line that starts from the risk-free rate (1.5%). Commodities, with a negative mean return on this history, are dominated.](figures/ch07-frontier-5assets.png)

### 7.2.4 Risk contributions

Knowing that a portfolio has a volatility of 10% does not tell us **who** produces it. Since $\sigma_p(w)$ is **homogeneous of degree 1** (multiplying all the weights by $\lambda$ multiplies $\sigma_p$ by $\lambda$), Euler's theorem gives
$$\sigma_p=\sum_i w_i\frac{\partial\sigma_p}{\partial w_i},\qquad \frac{\partial\sigma_p}{\partial w_i}=\frac{(\Sigma w)_i}{\sigma_p}.$$
The **risk contribution** of asset $i$ is therefore $\mathrm{RC}_i=w_i(\Sigma w)_i/\sigma_p$, and the contributions **add up** exactly to the volatility of the portfolio. An asset can be 20% of the capital and 70% of the risk.

**Risk parity** looks for the weights that make the contributions equal: $\mathrm{RC}_i=\sigma_p/n$ for every $i$. There is no closed formula in general; we solve it numerically.

```text
share of each asset in the risk (%), then volatility of the portfolio (%)
             equal weights  min. variance  risk parity
equities_A              26              2           20
equities_B              33              1           20
bonds                    0             89           20
real_estate             16              6           20
commodities             25              2           20
volatility            11.7            4.1          5.8
```


In the equally weighted portfolio, the two equity indices, which are 40% of the capital, produce 59% of the risk; bonds, 20% of the capital, produce 0.1% of it. To reach risk parity we have to put 62% of the capital in bonds, which gives a volatility of 5.8% and a return of 3.8% on the history.

> 💡 **Intuition.** Splitting **capital** equally is not splitting **risk** equally. The risk contribution is the right accounting for saying "where the next bad news will come from".

### 7.2.5 The idea of the CAPM

If **all** investors reasoned like Markowitz with the same expectations, they would all hold the same risky portfolio (the tangency portfolio), and this portfolio would be the **market** itself. The **capital asset pricing model** (CAPM, Sharpe 1964) draws a consequence: the expected return of an asset depends only on its **beta**, its sensitivity to the market,
$$\mu_i-r_f=\beta_i\,(\mu_m-r_f),\qquad \beta_i=\frac{\operatorname{cov}(r_i,r_m)}{\operatorname{var}(r_m)}.$$
The **specific** risk of an asset (the part that is not linked to the market) can be diversified away and earns no reward.

To see beta at work, let us take as the "market" the average of the two equity indices:

```text
             beta  observed return (%)  CAPM return (%)
equities_A   0.88                 5.63             4.57
equities_B   1.12                 4.34             5.40
bonds       -0.02                 4.02             1.44
real_estate  0.40                 5.71             2.91
commodities  0.41                -2.89             2.92
```


The beta of bonds is −0.02 (almost independent of equities), that of real estate 0.40, that of commodities 0.41. For real estate, the CAPM predicts a return of 2.9%; the history gives 5.7%. **The gap is not an error of the model: it is a property of the data**, whose expected returns were programmed without any reference to the CAPM. In reality, gaps are observed (the "alphas") and we never know whether they are estimation noise or information: see the next section.

> ⚠️ **Limits.** The CAPM assumes identical investors, an observable market (the "true" market portfolio contains every asset, including unlisted ones), a single horizon and returns described by their mean and variance. It remains useful as a **language** (beta, systematic risk, specific risk) far more than as a forecast.

### 7.2.6 Estimation, the weak link

Markowitz optimization is an **error amplifier**: it overweights the assets whose estimated parameters happen to be flattering, and underweights those whose estimates happen to be unfavorable. And we estimate $\mu$ and $\Sigma$ with little data.

**Expected returns are very poorly known.** The standard deviation of the mean of an annual return observed over $T$ years is $\sigma/\sqrt T$. With $T=15.9$ years, for equity index A (volatility 19%), this gives ±4.7 points: the observed mean (5.6%) is compatible, within two standard errors, with expected returns ranging from −4% to 15%. The table compares the observed means with the **programmed truth** (expected daily returns of 4, 4, 1, 2, and 1 per ten thousand, that is, about 10.1%, 10.1%, 2.5%, 5.0%, and 2.5% a year):

```text
             observed (%)  true (%)  standard error (pts)  gap in standard errors
equities_A            5.6      10.1                   4.7                    -0.9
equities_B            4.3      10.1                   5.7                    -1.0
bonds                 4.0       2.5                   1.1                     1.4
real_estate           5.7       5.0                   3.3                     0.2
commodities          -2.9       2.5                   5.5                    -1.0
```


No gap is "abnormal" (the largest is 1.4 standard errors), and yet the estimate puts commodities at −2.9% when their true expected return is 2.5%, and ranks real estate (5.7%) ahead of equity index B when the true expected return of real estate (5.0%) is half that of equities (10.1%). **The optimizer is therefore leaning on noise.**

**Optimal weights jump from one window to the next.** We cut the history into one-year windows (250 days), calculate the minimum-variance portfolio and the tangency portfolio on each, then look at how stable the weights are:


![Weights of the five assets in the minimum-variance portfolio (left) and the tangency portfolio (right), recalculated on each of the successive one-year windows (one dot per window). Minimum variance, which uses only the covariances, is stable; the tangency portfolio, which also uses the mean returns, changes face from one year to the next.](figures/ch07-instability.png)

Over 14 windows, the weight of bonds in the minimum-variance portfolio stays between 70% and 94%; in the tangency portfolio it ranges from 0% to 100%, with up to 59% in equities in some years. Turnover (the sum of the absolute changes in the weights from one window to the next, 2 at most) averages 0.19 for minimum variance and 1.07 for the tangency portfolio. **Minimum variance depends only on $\Sigma$, which is well estimated; the tangency portfolio depends on $\mu$, which is not.**

**Shrinking the covariance.** When the number of assets $n$ gets close to the number of observations $T$, the sample covariance becomes unstable (it has $n(n+1)/2$ parameters). The classic remedy of **Ledoit and Wolf** is to **shrink** it toward a simple target (a multiple of the identity matrix):
$$\Sigma^\star=(1-\delta)\,S+\delta\,m\,I,$$
where $S$ is the sample covariance, $m$ the average variance, and $\delta\in[0,1]$ is chosen by a formula that minimizes a quadratic risk. Let us test it twice, judging the minimum-variance portfolios on data they have not seen:

```text
the chapter's 5 assets, estimated on 250 days, tested on the next 250 (annual volatility, %)
sample                   4.03
shrunk (Ledoit–Wolf)     4.33
equal weights           11.07

60 simulated assets, estimated on 120 days, TRUE volatility (%)
sample                   1.03
shrunk (Ledoit–Wolf)     0.90
equal weights           10.28
true optimum             0.73
```


With **the chapter's 5 assets and 250 days**, shrinkage **does not help**: the sample covariance is already well estimated, and shrinking toward a multiple of the identity raises the estimated variance of the least volatile assets. The average weight of bonds goes from 86% to 77%, which makes the portfolio riskier. With **60 simulated assets and 120 days**, it helps clearly: the true volatility of the portfolio built on the shrunk covariance is 0.90%, against 1.03% with the sample covariance; the smallest possible, with the true covariance, is 0.73%. As for equal weights (10.3%), they are ten times riskier: optimizing nothing is not a solution either.

> ✅ **Key takeaways.** (1) A minimum-variance portfolio depends only on $\Sigma$; a tangency portfolio depends on $\mu$, which is very poorly known. (2) The "optimal" weights of a history are a **result with uncertainty**, not a truth. (3) Shrinking the covariance is useful when $n$ gets close to $T$, useless (or even harmful) when $n$ is small. (4) We **constrain** the weights (bounds, no short sales) and **diversify the methods**, so that the portfolio does not depend on one fragile estimate.

### 7.2.7 Diversification in times of stress

Diversification depends on **correlations**, and these are not constant. In `market_truth.csv`, each day is labeled "calm" or "stress"; **in reality nobody knows this label**, but it lets us measure what we would have seen if we had known it.

```text
                               calm  stress
days                           3718     282
volatility of equities A (%)     16      38
correlation A–B                0.57    0.89
correlation A–real estate      0.43    0.87
volatility, equal weights (%)   9.5    27.1
volatility, min. variance (%)   3.6     7.9
```


On stress days (7% of the days), volatility more than doubles (index A: 16% in calm times, 38% under stress), and the correlations among equities and real estate **soar** (A–B from 0.57 to 0.89). Assets that diversified one another yesterday fall together today. The minimum-variance portfolio, whose "average" volatility is 4.1%, has a volatility of 3.6% in calm times and 7.9% under stress; the equally weighted portfolio goes from 9.5% to 27.1%.


![Correlation matrices of the five assets on "calm" days (left) and on "stress" days (right). Under stress, the correlations between the two equity indices and real estate approach 0.9; bonds remain independent.](figures/ch07-correlations-regimes.png)

Another way to see the same thing is the **tails** of the returns. The daily return of a portfolio is not Gaussian. The excess kurtosis (0 for a normal distribution) of index A is 19, that of the minimum-variance portfolio 7: extremes are much more frequent than the normal distribution says. For the minimum-variance portfolio, the daily loss exceeded one day in a hundred is 0.71% on the history, but 0.58% if we assume Gaussian returns with the same mean and variance: the normal distribution **underestimates** the loss by about 18%. Risk measures (VaR and expected shortfall, section 3.1) depend on this choice.


> ⚠️ **Pitfall: the average correlation lies.** A correlation matrix estimated on the whole history mixes calm days and stress days: it predicts a risk (4.1%) that belongs to neither of the two regimes, and that **underestimates** the risk just when we need it most. The remedies (regime models, stress correlations, **scenarios**) are the subject of chapter 3 (section 3.2, stress tests).

> ✅ **Key takeaways.** (1) The risk of a portfolio depends on covariances, not only on volatilities. (2) The efficient frontier is a **tool for thinking**, whose inputs ($\mu$, $\Sigma$) are estimated with error. (3) Correlations rise under stress: diversification is at its most fragile when it is most useful. (4) A portfolio is also judged on its tails.

> 📒 **Practice.** Workbook, chapter 7: applications 7.5 to 7.7 and exercises 7.6 to 7.10.


## 7.3 From the efficient frontier to asset-liability management

The two previous sections ignored each other: the first treated the asset as a way to **match** a liability, the second chose assets **without a liability**. An insurance manager has to do both at once: the criterion is not the risk of the asset, it is the risk of the **surplus**. This section goes back to portfolio theory with the right object, then measures the risk of the surplus with a VaR and an expected shortfall, and finally simulates it over ten years.


### 7.3.1 The surplus as the object to optimize

Over one year, the change in the surplus of an allocation $w$ is
$$\Delta S=\underbrace{A_0\,w^\top r}_{\text{gain on the asset}}-\underbrace{\Delta L}_{\text{change in the liability (and benefits)}},$$
where $r$ is the vector of the returns of the instruments. Its variance splits into three terms:
$$\operatorname{Var}(\Delta S)=A_0^2\,w^\top\Sigma_r\,w\;-\;2A_0\,w^\top\operatorname{Cov}(r,\Delta L)\;+\;\operatorname{Var}(\Delta L).$$
The first term is the risk of the asset alone (Markowitz's). The second is the **hedging term**: it rewards assets that move **like the liability**. The third does not depend on $w$. Minimizing the risk of the surplus therefore means **regressing the liability on the assets**: the best portfolio is the one that **replicates** the liability, not the one that minimizes the variance of the asset.

> 💡 **Intuition.** For a family that has to pay a fixed rent in five years, the least risky investment is not the one that is most stable from year to year: it is the one that will be worth exactly the rent in five years. Risk is measured **relative to the debt**, not in absolute terms.

To check this, we draw 5,000 one-year scenarios (yield curve and markets drawn from the history, see below), and for each scenario we calculate the dollar gain of six instruments (zero-coupon bonds of maturities 5, 10, 20, and 30 years, equities, real estate) and the change in the liability, **with full revaluation**. Let us compare two criteria:

- **Markowitz without a liability**: the minimum-variance portfolio of the **assets**;
- **replication**: the minimum-variance portfolio of the **surplus**.

```text
weights (%), then standard deviation of the annual change in the surplus ($ million)
                          min. variance of the asset  replication of the liability
5-year zero                                       99                            48
10-year zero                                       0                            14
20-year zero                                       0                             0
30-year zero                                       0                            38
equities                                           1                             0
real estate                                        1                             0
std. dev. of the surplus                        22.2                           0.4
```


The minimum-variance portfolio **of the asset** is almost entirely in the 5-year zero-coupon bond (99%), the least volatile asset; it leaves a surplus whose annual standard deviation is **\$22.2M**, or 72% of the risk of the liability itself (\$30.9M): it barely hedges it. The **replication** portfolio uses maturities of 5, 10, and 30 years (48%, 14%, and 38%) and no risky asset (0%); the standard deviation of the surplus falls to **\$0.4M**, about 53 times less. The best asset for this liability is not the least risky asset: it is the one that **looks like it**.


### 7.3.2 Optimizing under a risk constraint

No manager settles for replication alone: a replication portfolio earns little, and there are good reasons to take some risk to increase the expected gain. The problem becomes that of section 7.2, with the surplus in place of the portfolio:
$$\max_{w}\;\mathbb{E}[\Delta S]\quad\text{subject to}\quad \sum_j w_j=1,\; w_j\ge0,\;\;\sigma(\Delta S)\le\sigma_{\text{budget}}.$$
We sweep through the **risk budget** $\sigma_{\text{budget}}$ (the annual standard deviation of the surplus that management accepts) and read off the allocation that earns the most.

```text
allocation (%) and expected gain of the surplus by risk budget (annual standard deviation of the surplus)
                    $2M  $5M  $10M  $20M  $40M  $80M
5-year zero          56   49    39    19     0     0
10-year zero          0    0     0     0     0     0
20-year zero          0    0     0     0     0     0
30-year zero         42   45    50    59    54    12
equities              1    2     4     9    16    24
real estate           1    3     6    13    31    65
expected gain ($M)  1.7  2.5   3.7   6.2  10.6    16
```


Read from left to right, the table is a **risk dial**. At a standard deviation of \$2M, we are close to replication (expected gain of \$1.7M). At \$10M, the share of risky assets is 11%; at \$80M, it is 88%, for an expected gain of \$16M. **The expected gain grows much more slowly than the risk**: multiplying the risk by 40 (from \$2M to \$80M) multiplies the gain only by 9. And this gain is a **historical gain**: the expectations come from the same draws as the risk, with all the reservations of section 7.2.6.


![Surplus frontier: expected gain of the surplus (in millions of dollars) against its annual standard deviation, for the allocation with the largest gain at a given risk budget (curve), and for four reference allocations (dots). The four reference allocations are **below** the frontier: for the same risk, an optimized allocation earns more. "Markowitz, no liability" is the furthest away: it takes surplus risk for a negative expected gain.](figures/ch07-surplus-frontier.png)

> ⚠️ **Pitfall: a frontier that depends on the liability model.** Everything above assumes that the liability is known: fixed benefits, frozen mortality. If the benefits depend on interest rates (minimum rate guarantee, lapses), the liability contains **options** and the best asset changes. The result of an asset-liability optimization is never better than the liability model it rests on.

### 7.3.3 VaR and expected shortfall of the surplus

Management does not look at the standard deviation; it looks at **extreme losses**: how far would the surplus fall in a "1 in 200" year? The answers are the one-year 99.5% VaR (the quantile of the loss, which is the idea behind the capital requirement of the Solvency II regime, section 4.2) and the expected shortfall (the average loss in the tail, section 3.1). We calculate them on the one-year scenarios:

```text
change in the surplus over one year ($ million)
                         expected gain  std. dev.  VaR 99.5%  ES 99%  initial surplus / VaR
Market                             9.5       58.2      134.1   138.6                   0.34
Matched                            0.4          2        5.1     5.9                   8.94
Mixed                              3.7       18.2       40.8    42.1                   1.13
Optimized ($10M)                   3.7         10       18.5    19.1                   2.49
Markowitz, no liability           -0.8       22.2       62.6    66.6                   0.74
```


The same balance sheet, with the same initial surplus of \$46M, gives opposite diagnoses:

- with the "Market" allocation (45% equities, 15% real estate, 40% 5-year bonds), the 99.5% loss is **\$134M**, or 2.9 times the surplus: such an insurer **does not cover** its capital requirement in the sense of Solvency II, on this toy model (surplus / VaR = 0.34);
- with the "Matched" allocation, it is **\$5.1M** (surplus / VaR = 8.9);
- with the "Mixed" allocation (80% matched, 20% risky assets), it is \$41M (covered 1.1 times);
- the "Markowitz, no liability" portfolio, which minimizes the risk of the asset, has a 99.5% loss of \$63M for a **negative** expected gain (−\$0.8M): it is 12 times riskier than the "Matched" allocation, even though it is the least risky **of the assets**.


At 99.5%, a VaR estimated on 5,000 draws rests on a **tail of 25 observations**: it is uncertain. There are two distinct sources of uncertainty: the **sampling error** (we could have drawn other scenarios from the same history), which shrinks when we draw more; and the **history error** (we have observed only 119 monthly changes in rates), which does not. We measure them by **resampling** (the *bootstrap*).

```text
99.5% VaR of the Mixed allocation: $40.8M
95% interval, sampling error alone       : [39.0, 42.3]
95% interval, history of rates resampled : [34.8, 46.8]
```


The sampling error alone gives a narrow interval (from \$39M to \$42M for an estimate of \$41M). But if we also resample the **history of rates**, the interval widens to between \$35M and \$47M: the second source of uncertainty dominates. And neither of these intervals measures the **model error** (rates and equities independent, fixed liability). At 99.5%, **never present a VaR without its uncertainty**.


![Distribution of the annual change in the surplus (5,000 scenarios) for three allocations. Dashed line: minus the 99.5% VaR; red line: minus the initial surplus, which any larger loss wipes out. Left ("Market"), the tail goes beyond the surplus; right ("Matched"), the distribution is narrow around zero.](figures/ch07-surplus-var.png)

> 📐 **Why the VaR of the surplus is not the VaR of the asset.** The VaR of the asset says how much we can lose on the investments. That of the surplus says how much we can lose **of our room for maneuver**: a rise in rates that costs the bond portfolio \$20M is not a risk if it lightens the liability by \$20M. Regulatory frameworks (chapter 4) reason on the surplus, not on the asset.

### 7.3.4 A ten-year simulation

One-year risk does not say what happens in the long run: the liability gets paid, rates drift, markets have cycles. So we simulate ten years: each year, the yield curve evolves (twelve monthly changes drawn from the history, with rates kept from going negative), the assets earn an annual return drawn from the history, the benefit of the year is paid out of the assets, and the remaining liability is **revalued** on the new curve. We follow the **funding ratio** $A_k/L_k$: it falls below 1 when the asset is no longer enough to cover the liability.

```text
         median A/L at 10 years  5th percentile  P(A/L < 1 at 10 years) %  P(A/L < 1 ever) %
Market                     1.38            0.65                      21.8               48.4
Matched                    1.14            1.07                       0.2                0.2
Mixed                      1.24            0.98                       6.6                 14
```


Results for an initial funding ratio of 1.10 ("ever" means at the end of at least one of the ten years):

- the "Market" allocation has the **best median** (1.38) and the worst tail: in 48% of the paths, the funding ratio falls below 1 at least once, and in 22% it is below 1 at ten years;
- the "Matched" allocation has a lower median (1.14) but **almost no risk** (P(A/L < 1 ever) = 0.2%);
- the "Mixed" allocation lies in between: median 1.24, a 14% probability of ever falling below 1.


![Funding ratio (asset / liability) over ten years, 2,000 simulated paths, for three allocations: median (line), interquartile range (dark band), and 5–95% interval (light band). The red line is the funding threshold of 1.](figures/ch07-alm-ten-years.png)

Finally, **the initial surplus is an insurance policy**. We rerun the simulation of the "Mixed" allocation with an initial surplus of 5%, 10%, and 20% of the liability:

```text
     P(A/L < 1 ever) %  median A/L at 10 years
5%                  34                    1.16
10%                 14                    1.24
20%                1.8                    1.41
```


The probability of ever falling below 1 drops from 34% (initial surplus of 5%) to 1.8% (20%): **capital is the last line of defense when asset-liability management has not covered everything**, which is the spirit of the capital requirements of chapter 4.

### 7.3.5 What the model cannot do

We must be as precise about the limits as about the results. The numbers in this section depend on assumptions that are **all open to challenge**:

- **Rates and equities are independent** in the data (they were simulated separately). In reality they are correlated, and this correlation can change sign from one period to another: it changes the VaR of the surplus, in one direction or the other.
- **The scenarios are drawn from a history of 10 years for rates and 16 years for markets.** Resampling creates no event that is not already in the history. The cycle of months 60 to 120 (a rise in rates, then a fall, of about 2 points each) is the largest movement in the dataset; a larger one surely exists (section 3.2).
- **The liability is fixed.** No lapses (which depend on rates), no rate guarantees, no improvement in longevity, no expenses. These ingredients put **options** into the liability, and make durations calculated on fixed cash flows wrong.
- **No credit risk and no credit spread**: the bonds are default-free zero-coupon bonds.
- **No transaction costs and no dynamic rebalancing**: the portfolios are rebalanced once a year, free of charge.
- **Expected returns are historical** and therefore noisy (section 7.2.6).
- **VaR is a convention**: a threshold at 99.5% over one year, with wide uncertainty intervals (section 7.3.3).

A real ALM model is calibrated on generated economic scenarios (correlated models of rates, equities, and inflation), validated independently (section 3.4) and reviewed every year. The aim of this chapter was not to provide one, but to make clear **why** they are built the way they are.

> ✅ **Key takeaways.** (1) The criterion is the risk of the **surplus**, not that of the asset: the minimum-variance portfolio of the asset can be a very bad one for the surplus. (2) The best asset for a liability is the one that **replicates** it; risk is then added like a dial, and the expected gain grows much more slowly than the risk. (3) The VaR and ES of the surplus measure the loss of room for maneuver; their estimate at 99.5% is uncertain. (4) Over ten years, the initial surplus and matching protect; the "Market" allocation has the best median and the worst tail. (5) All these conclusions depend on model assumptions (independence, fixed liability, short history) that must be written down and challenged.

> 📒 **Practice.** Workbook, chapter 7: application 7.8 and exercise 7.11.


## Chapter 7 summary

You can now:

- **read a balance sheet as two schedules**, tell the **economic value** ($A-L$) from current earnings, and explain why the main risk of a life insurer is a **fall** in rates and that of a retail bank a **rise**;
- **calculate by hand** the present value, the **duration** (Macaulay and modified) and the **convexity** of a schedule, prove that $\Delta P/P\approx-D_{\text{mod}}\,\Delta y+\frac12\,C\,\Delta y^2$, and know when the approximation stops being valid (large shocks, curve that changes shape);
- **build the liability of a life insurance portfolio** from a life table and a ratio of actual to expected deaths, discount it on a yield curve and read its duration (16.2 years);
- **match an asset to a liability** in dollars ($D_A\,A=D_L\,L$), see why equal durations alone are a trap when $A\neq L$, state and check **Redington's conditions**, and understand the role of a **barbell**;
- **measure the exposure to the shape of the curve** (key rate durations, steepening, flattening) and **replay** a history of rates on a balance sheet; **read a bank's repricing schedule**;
- **calculate the return and risk of a portfolio** (matrix formulas), draw the **efficient frontier** with two and then five assets, find the **minimum-variance** and **tangency** portfolios, and break the risk down into **Euler contributions**;
- **explain the CAPM** as a language (beta, systematic risk) and **doubt the estimates**: standard error of returns, instability of weights, shrinkage of the covariance (useful for large $n$, useless for small $n$);
- **show that diversification weakens under stress** (rising correlations, heavy tails);
- **optimize for the surplus rather than for the asset** (replication, surplus frontier), estimate its **VaR and expected shortfall** with their uncertainty, and **simulate** the funding ratio over ten years.

A few numbers to keep from this chapter (the mutual insurer's toy balance sheet, simulated data):

| Question | Measured result |
|---|---|
| Modified duration of the liability | 16.2 years (convexity 408) |
| Surplus after a 1 point move in rates, 5-year portfolio | +\$42M for +1 point; −\$59M for −1 point |
| Surplus after ±3 points, dollar-matched barbell | from −\$1.2M to +\$0.8M |
| Volatility of the minimum-variance portfolio (5 assets) | 4.1% on average, 3.6% in calm times, 7.9% under stress |
| Weight of bonds in the tangency portfolio, by year | from 0% to 100% |
| 99.5% VaR of the surplus: "Market" against "Matched" | \$134M against \$5.1M |
| Probability of ever falling below 1 (10 years): "Market" against "Matched" | 48% against 0.2% |

The common thread of the chapter fits in one sentence: **the risk of a financial institution is that of the gap between its promises and its investments, and it can only be managed by looking at both at once**. A portfolio that is "optimal" for the asset can be very bad for the surplus; a portfolio matched today no longer is when the curve changes shape; a frontier estimated on sixteen years must be read with its error bars. The risk measures of chapter 3, the capital requirements of chapter 4, the mortality of chapter 5 and the reinsurance of chapter 6 are the bricks of a single building: this chapter has shown its **blueprint**.

> ⚠️ **An honest reminder.** All the data in this chapter are simulated, rates and equities are independent by construction, the liability is a fixed schedule without options, and the scenarios are drawn from a short history. The results illustrate **mechanisms**; they do not calibrate any real portfolio and are not investment advice.

> 📒 **Practice.** Workbook, chapter 7: applications 7.1 to 7.8 (price and duration of a bond, liability of a life portfolio, matching, curve shocks, efficient frontier, risk contributions, estimation and shrinkage, surplus and simulation) and exercises 7.1 to 7.12.


---

# Key points

> "A risk figure is useful only if we know by how much it can be wrong."

This short chapter sets down the essentials of the volume, chapter by chapter, then the ideas that connect them. The **volume project** (the tariff of a car insurance product, validated out of time, with its regulatory notes) and a **self-assessment** of forty questions are in the workbook.

> 📒 **Practice.** Workbook, volume project and self-assessment: eight steps, from the data audit to the report, a credit score variant, then forty questions with their solutions.

## The key points, chapter by chapter

| Chapter | What you should take away |
|----------|----------------------------------------|
| **1. Credit risk and scoring** | A score is **odds written in points**: bins, weight of evidence, logistic regression, scale (base score, PDO). We judge it by its **ranking** (AUC, **Gini = 2·AUC − 1**, KS), its **calibration** (is the announced probability the right one?) and its **stability** (PSI), **out of time** whenever the applications are dated. Declined applications bias the scorecard (4.4% announced against 6.0% in reality). ➕ WOE/IV; **expected loss = PD × LGD × EAD**, three IFRS 9 stages, scenarios; migration matrices distorted by the economy. |
| **2. Actuarial modeling** | The cost of a contract is a **frequency** (Poisson on the **exposure**, overdispersion) and a **severity** (Gamma, generalized Pareto tail); **pure premium = frequency × severity**, then loadings. A tariff is **validated out of time** (Lorenz, Gini, calibration) and read together with its **noise**: the tail is volatile. Reserving: triangle, **chain ladder**, tail, judgment in hindsight. ➕ GLMs, credibility; BF, Mack, bootstrap; health (adverse selection, moral hazard). |
| **3. Risk measures and stress tests** | The **VaR** is a quantile, the **expected shortfall** a tail average: the VaR is not subadditive, the ES is. The normal distribution **underestimates** the tail; the square-root rule assumes independent losses. A **stress test** links a scenario to losses; the **reverse** stress test starts from the unacceptable loss; in a crisis, **correlations rise**. ➕ A 99.9% quantile based on ten years is **unstable**; backtests (Kupiec, Christoffersen, traffic light) have **low power**; validation and **model risk**. |
| **4. Regulatory frameworks** | Capital covers the **unexpected loss**; the expected loss is provisioned. **Basel**: three pillars, ratios, the **IRB** formula (proved from a systematic factor). **Solvency**: best estimate, risk margin, **SCR aggregated by correlations** (exact for normal losses only). **Takaful**: two funds, an interest-free loan, Sharia supervision. ➕ IFRS 17 and the Basel III floor; the surplus (wakala, mudaraba, hybrid); **AML**: rules with a time window, graphs, anomalies, supervised learning. The texts must be **dated** and checked. |
| **➕ 5. Life insurance** | Death rate $m_x=D_x/E_x$, table ($\ell_x$, $d_x$, $e_x$), period or cohort, **Gompertz–Makeham**, **actual-to-expected** ratio with its interval. Actuarial present values: $A_x=1-d\,\ddot a_x$, equivalence premiums, reserves. **Lee–Carter**: $\ln m_{x,t}=a_x+b_xk_t$, projection of $k_t$; falling mortality **helps** death benefits and **hurts** annuities; individual risk (can be pooled) and trend risk (cannot). |
| **➕ 6. Reinsurance** | We reinsure to **stabilize**, gain **capacity** and save **capital**, not to reduce the average cost. **Proportional** (quota share) or **non-proportional** (excess of loss). Pricing a layer: *burning cost* (adjusted for exposure and inflation), **tail distribution**, exposure rating, with **high** uncertainty on the high layers. |
| **➕ 7. Asset-liability management and portfolios** | A balance sheet is two schedules: **duration**, **convexity**, immunization $D_A\,A=D_L\,L$ (in dollars, not in durations). **Markowitz**: efficient frontier, risk contributions, fragile estimation (shrinkage), diversification that **wears away under stress**. Optimize the **surplus** rather than the asset; VaR of the surplus, ten-year simulation. |
| **Project (workbook)** | Audit and split out of time → frequency (GLM) → severity (capped, pooled if the noise wins) → validated pure premium → tariff → scenarios, capital and reinsurance → regulatory notes → **go / no-go report** (criteria set before the results). |

## Six ideas that run through the whole volume

> 💡 **The six ideas.**
> 1. **A risk figure is a convention.** A 99% VaR, a 99.5% SCR, a 99.9% IRB formula: each one is read with its level, its horizon and its assumptions.
> 2. **The average is charged for, the tail is covered by capital.** The expected loss goes into the price or the provision; the unexpected loss requires capital, reinsurance or limits.
> 3. **We validate out of time, and we state the uncertainty.** A gap between predicted and actual is first of all noise: we simulate it before we conclude (deciles, quantiles, intervals).
> 4. **Models are most wrong in the tails, where it costs the most.** Normality, extreme quantiles, calm correlations, high layers: the model is less reliable precisely where the stakes are highest.
> 5. **Common factors do not diversify away.** Individual chance dies out in a large portfolio; the economy, inflation, longevity and crisis correlations remain.
> 6. **The model is a decision, and therefore a file.** Data, assumptions, independent validation, limits, decision criteria written in advance, dated texts: without these, the best model cannot be defended.

## And now?

You now know how to **put a number on a credit, claims, market or longevity risk, and defend that number**: measurement, validation, scenarios, capital, reinsurance. This volume closes the series. To keep practicing, the best way is to take **a portfolio you know** and go through the steps of the project: audit, model, out-of-time validation, scenarios, report.

> ✅ **Key takeaway, quite simply.** A risk model is not worth its goodness of fit, but the **quality of the decision it informs**: a price, a reserve, a capital requirement. Put a number on the risk, validate, doubt the tails, and write down what the number does not know.
