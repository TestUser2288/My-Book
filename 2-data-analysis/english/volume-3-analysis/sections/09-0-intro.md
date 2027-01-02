# Chapter 9: ➕ Financial Analysis

> 🧭 **Supplementary chapter.** This chapter is entirely optional: the rest of the volume does not assume it. It shows how an analyst reads the company's accounts, measures its profitability, and separates the costs that follow activity from those that do not.

> "Revenue is vanity, profit is sanity, cash is reality."

```python hide
import os, sys, warnings
import numpy as np, pandas as pd, statsmodels.api as sm
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import tools_ch09 as O
import matplotlib.pyplot as plt
from style import setup as style_setup, BLUE, ORANGE, AQUA, VIOLET, RED, MUTED
style_setup()
pd.options.display.width = 140
inc, bal, orders, lines, prod, camp, bm = O.load()
ann = O.annual(inc)
bs = bal.set_index("year")
rat = O.ratios(ann, bs)
reg = O.cost_regression(inc)
fmt = lambda x, nd=0: f"{x:,.{nd}f}"
def tab(df, nd=0):
    """table of amounts, with a comma for thousands"""
    return df.map(lambda x: fmt(x, nd)).to_string()
```

The owner asks the question at the end of the January meeting, tapping the sales sheet: "We sold **11% more** in 2025, and yet I have the feeling that we earn nothing. Where does the money go?"

It is a very good question, and the right answer is not "into expenses": it is a **chain of linked numbers**. Revenue does not turn straight into profit: it first pays for the goods, then the staff, the rent, the advertising, the delivery, the bank, and what is left is the income. Let us see what the accounts say.

```python
print("revenue before tax ($):", {int(a): fmt(v) for a, v in ann["revenue_before_tax"].items()})
print("revenue growth:", {int(a): fmt(v * 100, 1) + "%" for a,
                          v in ann["revenue_before_tax"].pct_change().dropna().items()})
print("operating income ($):", {int(a): fmt(v) for a, v in ann["operating_income"].items()})
print("operating income as a share of 2025 revenue:",
      fmt(ann.loc[2025, "operating_income"] / ann.loc[2025, "revenue_before_tax"] * 100, 1) + "%")
```
<!--output-->
```text
revenue before tax ($): {2023: '949,111', 2024: '991,218', 2025: '1,103,969'}
revenue growth: {2024: '4.4%', 2025: '11.4%'}
operating income ($): {2023: '16,953', 2024: '17,599', 2025: '39,879'}
operating income as a share of 2025 revenue: 3.6%
```

Revenue before tax grew by 11.4% in 2025 (after 4.4% in 2024), and operating income **more than doubled** (from \$17,599 to \$39,879, or +127%). Yet it makes up only **3.6%** of revenue: out of every \$100 sold before tax, \$3.60 stays in the business. The owner's impression is therefore well founded, and it needs explaining: that is the program of this chapter.

> ⚠️ **Warning: simulated and simplified accounts.** The accounts in this chapter are **made up** from the shop's sales: an example sales tax of 20%, already included in the shop's prices (in the United States, it is added on top at the register); purchases equal to the quantities sold multiplied by the purchase cost; net income **approximated** at 70% of operating income (to allow, roughly, for income tax and interest); a balance sheet that **balances by construction**. The real rules (chart of accounts, treatment of inventory, sales tax, depreciation, income tax) depend on **your country** and your company. This chapter teaches you to **read and question** accounts, not to prepare them, and nothing in it replaces the advice of an accountant.

## The path through this chapter

- **9.1 Reading an income statement and a balance sheet**: what each line measures, how to check that the accounts agree with the sales in the database, how to read a year and a month.
- **9.2 Profitability and ratios**: margins, return on equity, inventory turnover, payment periods, working capital requirement, liquidity, debt; comparison over time and with a fictitious industry.
- **9.3 Cost analysis and the break-even point**: fixed and variable costs estimated by regression, break-even point, margin of safety, operating leverage, profitability by channel and allocation keys, effect of an increase in price or in volume.

## The data for this chapter

> 📦 **The data.** `monthly_income_statement.csv` (36 months of the shop's accounts) and `annual_balance_sheet.csv` (2023 to 2025), the sales in the database (`orders.csv`, `order_lines.csv`, `products.csv`) to cross-check the accounts, `campaigns.csv` (marketing spend in 2025), and `industry_benchmark.csv` (**fictitious** median and quartiles for an industry). Everything is **simulated**; the built-in truths are in `build/analysis_data_a3.py`.
