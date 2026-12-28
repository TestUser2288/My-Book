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

```python hide
import os, sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import style
style.setup()
from scipy.stats import norm
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from tools_ch04 import *

# --- the loan portfolio of chapter 1, recomputed here: one PD per loan (logistic), an average LGD, an EAD
loans = load("consumer_loans.csv")
recov = load("recoveries.csv")
Xc = pd.get_dummies(loans.drop(columns=["loan_id", "default_12m"]), drop_first=True).astype(float)
Xc = Xc.fillna(Xc.median())
Xa, Xb, ya, yb = train_test_split(Xc, loans["default_12m"], test_size=0.5, random_state=0)
mu_c, sd_c = Xa.mean(), Xa.std()
pd_model = LogisticRegression(max_iter=3000).fit((Xa - mu_c) / sd_c, ya)
pd_hat = pd_model.predict_proba((Xb - mu_c) / sd_c)[:, 1]
LGD = round(recov["realized_lgd"].mean(), 2)
pf = pd.DataFrame({"pd": np.clip(pd_hat, 0.0003, 0.60),
                   "ead": loans.loc[Xb.index, "amount"].values * 0.7,      # average balance: 70% of the initial amount
                   "default": yb.values})
pf["k"] = k_retail(pf["pd"], LGD)
pf["rwa"] = 12.5 * pf["k"] * pf["ead"]
EAD = pf["ead"].sum()
print("loans:", len(pf), "| EAD ($ million):", round(EAD / 1e6, 1), "| average PD:", round(pf["pd"].mean(), 4), "| LGD:", LGD)
```
<!--output-->
```text
loans: 20000 | EAD ($ million): 135.5 | average PD: 0.0582 | LGD: 0.46
```
