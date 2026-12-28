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

```python hide-code
import os, sys
import numpy as np
import pandas as pd

sys.path.insert(0, "build")
import risk_data5

def read(name):
    return pd.read_csv(f"data/{name}.csv")

files = ["credit_default", "consumer_loans", "recoveries", "revolving_defaults", "ifrs9_portfolio", "ratings_panel",
         "macro_default_rates", "auto_policies", "auto_claims", "triangle_liability", "triangle_property", "triangle_shock",
         "health_members", "large_claims", "annual_cat", "market_returns", "yield_curve", "operational_losses",
         "population_mortality", "life_portfolio", "aml_transactions", "aml_accounts", "takaful_funds"]
D = {name: read(name) for name in files}
for name in files:
    t = D[name]
    print(f"{name:24s} {t.shape[0]:7d} rows {t.shape[1]:3d} columns {int(t.isna().sum().sum()):6d} missing")
```
<!--output-->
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

```python hide
c = D["consumer_loans"]
print("consumer_loans: rows", len(c), "| default", round(c["default_12m"].mean(), 4), "| defaults", int(c["default_12m"].sum()))
print("  missing: income", round(c["annual_income"].isna().mean(), 3), "| job tenure", round(c["job_tenure"].isna().mean(), 3))
print("  job tenure missing, by default status:", c.groupby("default_12m")["job_tenure"].apply(lambda s: round(s.isna().mean(), 3)).to_dict())
print("  age", int(c["age"].min()), "to", int(c["age"].max()), "| median amount", float(c["amount"].median()), "| median income", float(c["annual_income"].median()), "| median term", float(c["term_months"].median()))
print("  default by housing:", c.groupby("housing")["default_12m"].mean().round(3).to_dict())
print("  default by number of incidents (0, 1, 2, 3+):", c.groupby(c["incidents_12m"].clip(upper=3))["default_12m"].mean().round(3).to_dict())
cd = D["credit_default"]
print("credit_default: rows", len(cd), "| default", round(cd["default"].mean(), 4))
```
<!--output-->
```text
consumer_loans: rows 40000 | default 0.0597 | defaults 2387
  missing: income 0.05 | job tenure 0.069
  job tenure missing, by default status: {0: 0.065, 1: 0.14}
  age 21 to 75 | median amount 8100.0 | median income 31920.0 | median term 36.0
  default by housing: {'free': 0.075, 'lease': 0.066, 'own': 0.044}
  default by number of incidents (0, 1, 2, 3+): {0: 0.044, 1: 0.093, 2: 0.175, 3: 0.371}
credit_default: rows 30000 | default 0.2212
```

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

```python hide
r = D["recoveries"]; rv = D["revolving_defaults"]; p = D["ifrs9_portfolio"]; n = D["ratings_panel"]; m = D["macro_default_rates"]
print("recoveries: mean LGD", round(r["realized_lgd"].mean(), 3), "| share of zero LGD", round((r["realized_lgd"] == 0).mean(), 3), "| by security", r.groupby("security")["realized_lgd"].mean().round(2).to_dict())
print("revolving: mean CCF", round(rv["observed_ccf"].mean(), 3))
print("ifrs9: past due >= 30 d", round((p["days_past_due"] >= 30).mean(), 3), "| past due >= 90 d", round((p["days_past_due"] >= 90).mean(), 3), "| outstanding $ million", round(p["ead"].sum() / 1e6, 1), "| restructured", round(p["restructured"].mean(), 3), "| median PD at origination", round(p["origination_pd"].median(), 4))
print("ratings: rows", len(n), "| borrowers", n["borrower_id"].nunique(), "| defaults", int((n["end_rating"] == 8).sum()), "| withdrawals", int((n["end_rating"] == 0).sum()), "| years", int(n["year"].min()), "to", int(n["year"].max()))
print("macro: quarters", len(m), "| default rate: min", m["default_rate"].min(), "max", m["default_rate"].max(), "mean", round(m["default_rate"].mean(), 4), "| peak in quarter", int(m.loc[m["default_rate"].idxmax(), "quarter"]))
print("true matrix: row sums", risk_data5.true_matrix().sum(axis=1).round(6).tolist(), "| one-year PD of rating 7:", round(float(risk_data5.true_matrix()[6, 7]), 3))
```
<!--output-->
```text
recoveries: mean LGD 0.459 | share of zero LGD 0.12 | by security {'none': 0.61, 'personal_guarantee': 0.27, 'pledge': 0.37}
revolving: mean CCF 0.402
ifrs9: past due >= 30 d 0.059 | past due >= 90 d 0.024 | outstanding $ million 302.4 | restructured 0.026 | median PD at origination 0.0199
ratings: rows 39102 | borrowers 5000 | defaults 767 | withdrawals 1537 | years 0 to 9
macro: quarters 80 | default rate: min 0.00992 max 0.1283 mean 0.0306 | peak in quarter 52
true matrix: row sums [1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0] | one-year PD of rating 7: 0.283
```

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

```python hide
po = D["auto_policies"]; s = read("auto_claims"); sa = D["health_members"]
print("policies: rows", len(po), "| total exposure", round(po["exposure"].sum()), "| claims", int(po["n_claims"].sum()), "| annual frequency", round(po["n_claims"].sum() / po["exposure"].sum(), 4), "| rows by year", po.groupby("year").size().to_dict())
print("claims: n", len(s), "| split", s["type"].value_counts().to_dict(), "| mean cost", s.groupby("type")["amount"].mean().round(0).to_dict(), "| maximum", int(s["amount"].max()), "| median", float(s["amount"].median()))
for k in ["liability", "property", "shock"]:
    o = read("triangle_" + k); v = read("triangle_" + k + "_truth")
    left = v.groupby("accident_year")["incremental_payment"].sum() - o.groupby("accident_year")["incremental_payment"].sum()
    print(f"triangle {k:9s}: cells observed {len(o):3d} | full square {len(v):3d} | delays {int(v['delay'].max()) + 1:2d} | paid by the end of 2024 ${o['incremental_payment'].sum() / 1e6:6.1f}M | actually left to pay ${left.sum() / 1e6:6.1f}M")
print("health: rows", len(sa), "| members", sa["member_id"].nunique(), "| mean cost", round(sa["total_cost"].mean()), "| share with a chronic condition", round(sa["chronic"].mean(), 3), "| mean cost by level", sa.groupby("level")["total_cost"].mean().round(0).to_dict())
```
<!--output-->
```text
policies: rows 100000 | total exposure 86602 | claims 5722 | annual frequency 0.0661 | rows by year {2022: 30244, 2023: 32741, 2024: 37015}
claims: n 5722 | split {'property': 5146, 'bodily': 576} | mean cost {'bodily': 53099.0, 'property': 2638.0} | maximum 2477620 | median 2399.5
triangle liability: cells observed  55 | full square 130 | delays 13 | paid by the end of 2024 $ 423.7M | actually left to pay $ 242.1M
triangle property : cells observed  45 | full square  60 | delays  6 | paid by the end of 2024 $ 410.4M | actually left to pay $  32.3M
triangle shock    : cells observed  55 | full square 130 | delays 13 | paid by the end of 2024 $ 427.9M | actually left to pay $ 243.5M
health: rows 39112 | members 15884 | mean cost 1292 | share with a chronic condition 0.173 | mean cost by level {'basic': 962.0, 'comfort': 1304.0, 'premium': 2051.0}
```

The car insurance portfolio has 100,000 policy-years (86,602 vehicle-years of exposure) and **5,722 claims**, an annual frequency of 6.6%. Most are property damage (5,146, with a mean cost of \$2,638); 576 are bodily injury, with a mean cost of \$53,099 and a maximum of more than \$2.4M: **a small number of claims carries most of the cost**, hence the value of a heavy-tailed distribution (section 2.1). The triangles show how much the lines of business differ: at the end of 2024, **\$242.1M** is still to be paid on the liability line (long tail, thirteen delays) against **\$32.3M** on property (short tail, six delays), for payments already made of the same order (about \$424M and \$410M). In the third triangle (`shock`), an inflation shock hit the 2022 diagonal: the amount actually left to pay (\$243.5M) is of the same order, but the chain ladder method will get it wrong (section 2.5).

### Markets, the economy and operational losses

For the risk measures (chapter 3), `market_returns.csv` gives the daily returns of five assets (`equities_A`, `equities_B`, `bonds`, `real_estate`, `commodities`) over 4,000 business days starting on January 4, 2010. The generator programmed **regimes** into it (calm, stress); `market_truth.csv` gives the true regime of each day. `yield_curve.csv` gives, month by month (120 months), the rates for nine maturities from 3 months to 30 years. `operational_losses.csv` lists ten years of operational risk events (`category`, `business_line`, `gross_loss`, `recovery`, `net_loss`).

```python hide
rm = D["market_returns"]; mv = read("market_truth"); ct = D["yield_curve"]; po2 = D["operational_losses"]
print("market: days", len(rm), "|", rm["date"].iloc[0], "to", rm["date"].iloc[-1], "| share of stress days", round((mv["regime"] == "stress").mean(), 3))
print("  daily standard deviation:", rm.iloc[:, 1:].std().round(4).to_dict())
print("  worst day:", rm.iloc[:, 1:].min().round(3).to_dict())
print("curve: rows", len(ct), "| maturities", ct.shape[1] - 1, "| 10-year rate in months 1, 60, 90, 120:", ct["rate_10_0y"].iloc[[0, 59, 89, 119]].round(4).tolist())
print("operational: events", len(po2), "| from", po2["event_date"].min(), "to", po2["event_date"].max(), "| mean net loss", round(po2["net_loss"].mean()), "| maximum", int(po2["net_loss"].max()), "| total $ million", round(po2["net_loss"].sum() / 1e6, 1))
```
<!--output-->
```text
market: days 4000 | 2010-01-04 to 2025-05-02 | share of stress days 0.07
  daily standard deviation: {'equities_A': 0.0118, 'equities_B': 0.0143, 'bonds': 0.0028, 'real_estate': 0.0083, 'commodities': 0.0139}
  worst day: {'equities_A': -0.089, 'equities_B': -0.109, 'bonds': -0.025, 'real_estate': -0.057, 'commodities': -0.139}
curve: rows 120 | maturities 9 | 10-year rate in months 1, 60, 90, 120: [0.0234, 0.027, 0.0435, 0.0246]
operational: events 1802 | from 2015-01-02 to 2024-12-29 | mean net loss 14238 | maximum 1798860 | total $ million 25.7
```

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

```python hide
mo = D["population_mortality"]; pv = D["life_portfolio"]; sg = D["large_claims"]; ca = D["annual_cat"]
tx = D["aml_transactions"]; cl = D["aml_accounts"]; ve = read("aml_truth"); tk = D["takaful_funds"]
print("mortality: rows", len(mo), "| deaths", int(mo["deaths"].sum()), "| years", int(mo["year"].min()), "to", int(mo["year"].max()))
print("life: contracts", len(pv), "| deaths", int(pv["deaths"].sum()), "| exposure", round(pv["exposure_2015_2019"].sum()), "| contracts", pv["contract"].value_counts().to_dict())
print("large claims: n", len(sg), "|", int(sg["accident_year"].min()), "to", int(sg["accident_year"].max()), "| maximum", int(sg["amount"].max()), "| catastrophes: years", len(ca), "of which with an event", int((ca["cat_loss"] > 0).sum()), "| maximum", int(ca["cat_loss"].max()))
print("AML: transactions", len(tx), "| accounts", len(cl), "| suspicious", int(ve["suspicious"].sum()), round(ve["suspicious"].mean(), 3), "| schemes", ve["scheme"].value_counts().to_dict(), "| share of cash", round((tx["type"] == "cash").mean(), 3))
print("takaful: rows", len(tk), "| funds", tk["fund"].unique().tolist(), "| years", int(tk["year"].min()), "to", int(tk["year"].max()))
```
<!--output-->
```text
mortality: rows 8000 | deaths 6596675 | years 1980 to 2019
life: contracts 20000 | deaths 832 | exposure 84909 | contracts {'whole_life': 7009, 'term_20': 6954, 'term_10': 6037}
large claims: n 2898 | 2010 to 2024 | maximum 4310320 | catastrophes: years 40 of which with an event 17 | maximum 35614167
AML: transactions 110223 | accounts 3000 | suspicious 57 0.019 | schemes {'none': 2943, 'transit': 15, 'structuring': 15, 'to_risk_country': 15, 'circular': 12} | share of cash 0.206
takaful: rows 45 | funds ['family', 'auto', 'health'] | years 2010 to 2024
```

The life insurance portfolio has 20,000 contracts for 84,909 years of exposure and 832 deaths; the population mortality covers more than 6.5 million deaths. There are 2,898 large fire claims over fifteen years, the largest above \$4.3M; among the 40 catastrophe years, 17 had an event (the maximum reaches \$35.6M). As for anti-money laundering, 57 accounts out of 3,000 (1.9%) carry a planted suspicious scheme (structuring, transit, circular transfers, flows to high-risk countries), drowned in 110,223 transactions, along with legitimate businesses that deposit a lot of cash and will be difficult **false positives**.

> 📦 **Regenerating the data.** The files are versioned with the volume, but the command `python build/risk_data5.py` regenerates them identically (about ten seconds). The docstring of this script contains the whole programmed truth; `risk_data5.true_matrix()` gives the rating transition matrix that produced `ratings_panel.csv`.

## The working environment

This volume uses only tools you have already met (Python and its scientific stack, statsmodels for the GLMs, `arch` for the GARCH models), with no pretrained model and no external service. The versions are **pinned** (file `requirements.txt`): the numerical stack must stay the same as in the earlier volumes, otherwise some results may change in the last decimal.

```bash noexec
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt           # pinned versions (pandas 3.0.6, numpy 2.5.3, scikit-learn 1.9.1, statsmodels 0.15...)
python build/risk_data5.py                # regenerates the simulated datasets; credit_default.csv (real, UCI CC0) is supplied
```

```python hide-code
import platform
from importlib.metadata import version
print("Python        :", platform.python_version())
for name in ["numpy", "pandas", "scipy", "scikit-learn", "statsmodels", "arch", "lifelines", "lightgbm", "xgboost", "shap", "matplotlib", "pyarrow"]:
    print(f"{name:13s} :", version(name))
```
<!--output-->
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
