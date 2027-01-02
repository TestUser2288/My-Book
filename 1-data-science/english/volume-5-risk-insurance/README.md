# Volume V: Risk and Insurance

*Scoring, actuarial modeling, risk measures and regulatory frameworks.* English edition, the main version of the series: a book (216 pages) and an exercises and applications workbook (137 pages). The French version is in `../../french/volume-5-risque-assurance`.

- `sections/`: source of the book. `workbook/`: source of the exercises and applications.
- `book/`: generated files (assembled Markdown and PDFs). Do not edit by hand.
- `build/`: scripts. `figures/`: charts. Terms and names follow `../GLOSSARY.md`.
- `data/`: datasets, generated with fixed seeds by `build/risk_data5.py` (its docstring gives the programmed truth). One file is real: `credit_default.csv` (UCI, CC0). All results are the same as in the French version.

**Contents**

| Chapter | Topics |
|---|---|
| Introduction | why risk modeling is a discipline of its own; map of the volume; data (all simulated except one real dataset) |
| 1. Credit risk and scoring | scorecard, default models, Gini/KS/calibration; ➕ WOE/IV, PD-LGD-EAD and expected losses (IFRS 9), migration matrices |
| 2. Actuarial modeling | frequency and severity, pricing, claims reserving; ➕ GLMs and credibility, chain ladder/BF/Mack/bootstrap, health insurance |
| 3. Risk measures and stress tests | VaR and expected shortfall, stress tests; ➕ operational/market/liquidity risk, backtesting and validation |
| 4. Regulatory frameworks | Basel (IRB formula), Solvency (SCR), Takaful; ➕ IFRS 17 and Basel III, Takaful surplus, anti-money laundering |
| ➕ 5. Life insurance | life tables, life insurance mathematics, Lee–Carter |
| ➕ 6. Reinsurance | forms, pricing a treaty, choosing a cover |
| ➕ 7. Asset-liability management and portfolios | duration and immunization, Markowitz, surplus |
| Closing pages (book) | key points |
| Workbook | exercises and applications for every chapter; a project, "a car insurance tariff validated out of time, with regulatory notes" (plus a credit score variant); 40 self-assessment questions |

```bash
bash setup-env.sh   # once: Python environment (same versions as volumes II to IV), system tools
make check          # reruns all the code without writing anything (0 errors expected; about 6 min)
make pdf            # assembles book/ and builds both PDFs
```

**Warning**: the regulatory texts are dated and were not verified at the source. Nothing in this volume is legal, accounting or financial advice.
