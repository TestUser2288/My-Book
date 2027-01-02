## 9.1 Reading an income statement and a balance sheet

Two documents sum up a company. The **income statement** tells **what happened over a period** (we sold, we spent, we made or lost money); the **balance sheet** takes a **snapshot on a date** (what the company owns and what it owes). An analyst must know how to read both, and above all how to **check that they tell the same story as the sales**.

### 9.1.1 The income statement: a waterfall

The income statement reads from top to bottom like a **waterfall**: we start from revenue, take away the costs in a set order, and each subtotal answers a question.

- **Revenue before tax** is what customers paid, minus the sales tax, which does not belong to the company.
- **Purchases of goods** are what was bought during the period. We correct them for the **stock change** (closing inventory minus opening inventory), because buying is not selling: if inventory has grown, part of the purchases has not been sold yet, and we **remove** that increase from the cost; if it has shrunk, we add the decrease. The result, purchases minus stock change, is the **cost of goods sold**.
- **Gross margin** is revenue minus the cost of goods sold: it is what is left to pay for everything else.
- **Operating expenses** (staff, rent, marketing, delivery, bank fees, depreciation, other) are paid out of the gross margin. What is left is the **operating income**.

> 💡 **Intuition.** Think of a pie. Revenue is the whole pie; the goods take a big piece of it (62% here); the gross margin is the rest; each expense takes a slice; the income is the last crumb. A bigger pie is not enough: what matters is what is left once every slice has been served.

Here is the gross margin of the last three years, in dollars.

```python hide-code
t = ann[["revenue_before_tax", "purchases", "stock_change", "gross_margin"]].T
t.index = ["Revenue before tax", "Purchases of goods", "Stock change", "Gross margin"]
print(tab(t))
```
<!--output-->
```text
year                   2023     2024       2025
Revenue before tax  949,111  991,218  1,103,969
Purchases of goods  604,855  632,650    684,952
Stock change          1,624    1,803     -1,888
Gross margin        345,879  360,369    417,129
```

Let us check the line: in 2025, $1{,}103{,}969-684{,}952-1{,}888=417{,}129$. Gross margin **increases** by \$56,760 between 2024 and 2025, or 50 cents for each additional dollar of revenue. It remains to be seen what expenses do with it.

```python hide-code
t = ann[["staff_costs", "rent_utilities", "marketing", "delivery", "bank_fees", "depreciation", "other_costs", "total_expenses", "operating_income"]].T
t.index = ["Staff", "Rent and utilities", "Marketing", "Delivery", "Bank fees", "Depreciation", "Other costs", "Total expenses", "Operating income"]
print(tab(t))
```
<!--output-->
```text
year                   2023     2024     2025
Staff               128,930  129,781  141,121
Rent and utilities   61,200   61,200   64,800
Marketing            51,199   59,975   73,145
Delivery             23,109   26,940   31,517
Bank fees            17,084   17,842   19,872
Depreciation         22,800   22,800   22,800
Other costs          24,604   24,232   23,995
Total expenses      328,926  342,770  377,250
Operating income     16,953   17,599   39,879
```

Total expenses go from \$342,770 to \$377,250, which is **\$34,480 more** in one year. Gross margin gained \$56,760, expenses \$34,480: the difference, \$22,280, is the increase in operating income. This is the answer to the first half of the owner's question: **out of each additional dollar of revenue, only 19.8 cents are left** (22,280 / 112,751), because 50.3 cents of gross margin are eaten into by 30.6 cents of new expenses, including 11.7 cents of marketing and 10.1 cents of staff costs.

> ⚠️ **Pitfall: the word "margin."** The **markup rate** (margin divided by the **purchase cost**) and the **margin rate** (margin divided by the **selling price**) are two different things, and the two are often confused in conversation. An item bought for \$60 and sold for \$100 before tax has a markup rate of 66.7% and a margin rate of 40%. In this chapter, "gross margin rate" means gross margin **divided by revenue** (the margin rate, then), because it is the most useful one for comparing years; always state the denominator to the person reading you.

### 9.1.2 The balance sheet: what we own, what we owe

The balance sheet has two sides that **always balance**: the **assets** (what the company owns: equipment and fixtures, inventory, money owed by customers, cash) and the **liabilities and equity** (how all this is financed: equity, loans, debts to suppliers, and other debts). The equation, $\text{assets}=\text{liabilities}+\text{equity}$, is not a property of the company: it is a property of **accounting**, which records every transaction twice.

```python hide-code
t = bs[["net_fixed_assets", "inventory", "receivables", "cash", "equity", "loan", "payables", "other_liabilities"]].T
t.index = ["Net fixed assets", "Inventory", "Receivables", "Cash", "Equity", "Loan", "Payables", "Other liabilities"]
print(tab(t))
```
<!--output-->
```text
year                  2023     2024     2025
Net fixed assets    95,000   87,200   79,400
Inventory          137,467  146,660  161,898
Receivables         27,682   28,911   32,199
Cash               119,231  119,698  134,754
Equity             161,867  174,186  202,102
Loan                90,000   75,000   60,000
Payables            70,566   73,809   79,911
Other liabilities   56,947   59,473   66,238
```

The first four lines are the assets, the last four the liabilities and equity. Each line has a meaning that is useful to the analyst:

- **net fixed assets** are long-lived goods (fixtures, equipment) minus their wear as recorded in the accounts: they fall by \$7,800 a year, while depreciation is \$22,800, from which we deduce about \$15,000 of new investment each year;
- **inventory** is goods bought but not yet sold: it is money tied up;
- **receivables** are sales not yet collected (not much here, since people pay in the shop or online);
- **cash** is the money available;
- **equity** is the money brought in by the owners, plus the profits kept in the business;
- the **loan** decreases by \$15,000 a year;
- **payables** are goods received but not yet paid for.

> 🧭 **In practice.** A balance sheet is read with an **order of magnitude in mind**: here, inventory (\$161,898 in 2025) weighs almost as much as cash and receivables combined, and annual revenue is about 2.7 times the balance sheet total (\$408,251). A shop is an **inventory** business before it is an equipment business.

### 9.1.3 Checking consistency: do the accounts say the same thing as the sales?

Before analyzing accounts, we make sure that they are **consistent with what we know from elsewhere**. This is the habit from Volume II (reconciliation) applied to accounting, and it takes two forms.

**The revenue in the income statement must be found again in the sales of the database**, apart from sales tax. The sales in the database all include tax; we divide them by 1.2 (the chapter's example sales tax) and compare, month by month.

```python
sales = O.monthly_sales(orders, lines)      # revenue before tax by month, rebuilt from the database
gap = inc.set_index("month")["revenue_before_tax"] - sales
print("months compared:", len(gap), "| largest absolute gap: $" + fmt(gap.abs().max(), 2))
```
<!--output-->
```text
months compared: 36 | largest absolute gap: $0.49
```

The 36 months agree to within **50 cents** (the accounts are rounded to the dollar). Had the gap been several percent, we would have had to search: a promotion counted wrongly, sales from another channel left out, a different tax rate.

**The balance sheet must balance.** We compute assets minus liabilities and equity, year by year.

```python
assets = bs["net_fixed_assets"] + bs["inventory"] + bs["receivables"] + bs["cash"]
liab_equity = bs["equity"] + bs["loan"] + bs["payables"] + bs["other_liabilities"]
print("assets - liabilities and equity ($):", {int(a): int(v) for a, v in (assets - liab_equity).items()},
      "| 2025 total: $" + fmt(assets[2025]))
```
<!--output-->
```text
assets - liabilities and equity ($): {2023: 0, 2024: 1, 2025: 0} | 2025 total: $408,251
```

The gap is zero in 2023 and 2025 and **\$1** in 2024: each line of the balance sheet is rounded to the dollar, and these roundings do not always cancel out. A rounding gap of one dollar is normal; a thousand dollars would not be.

> ⚠️ **A cross-check that fails: the stock change.** The two documents also meet through inventory: the stock change in the income statement should equal the difference between two inventories on the balance sheet. Here, the balance sheet gives $161{,}898-146{,}660=+15{,}238$ dollars in 2025, and the income statement −\$1,888. This is a **limit of our simulated accounts**: purchases are already computed from the quantities sold, and the small stock change is drawn at random. In real accounts, such a gap would have to be explained before any analysis, because it changes the gross margin directly.

> ✅ **Key takeaways.** An income statement reads like a waterfall (revenue → gross margin → operating income), a balance sheet like an equality (assets = liabilities + equity). Before any analysis, **cross-check**: revenue against the sales, the balance sheet against its own balance. A gap of a few dollars can be put down to rounding; beyond that, look for the cause.

### 9.1.4 Reading a year and reading a month

The 2025 waterfall can be read at a glance in the next figure.

```python hide
O.fig_waterfall(ann.loc[2025], "figures/ch09-waterfall-2025.png")
```

![From 2025 revenue (\$1,104 thousand before tax) to operating income (\$40 thousand): the cost of goods (purchases net of the stock change) takes away \$687 thousand, then seven expenses each take away \$20 to \$141 thousand.](figures/ch09-waterfall-2025.png)

Purchases take 62.0% of revenue; staff 12.8%, marketing 6.6%, rent 5.9%, delivery 2.9%, depreciation 2.1%, other costs 2.2%, bank fees 1.8%. That leaves 3.6%. The reading is immediate: a **small change in a big item** (two points of margin on the goods, or \$22,080) brings in more than **removing a small item altogether** (bank fees, \$19,872). To earn more, the first question is "how can we improve what we earn on each item?" before "how can we cut the small expenses?".

The same statement, read **month by month**, reveals something else: the **season**.

```python hide-code
m25 = inc[inc["year"] == 2025].set_index("month")
n_neg = inc[inc["operating_income"] < 0].groupby("year").size()
oi, year_oi = m25["operating_income"], ann.loc[2025, "operating_income"]
print("months with a loss:", {int(a): int(v) for a, v in n_neg.items()})
print("operating income, January and February 2025 ($):", fmt(oi.loc["2025-01":"2025-02"].sum()))
print("operating income, December 2025 ($):", fmt(oi.loc["2025-12"]), "or", fmt(oi.loc["2025-12"] / year_oi * 100, 1) + "% of the year's income")
print("operating income, November and December 2025 ($):", fmt(oi.loc["2025-11":"2025-12"].sum()), "or", fmt(oi.loc["2025-11":"2025-12"].sum() / year_oi * 100, 1) + "% of the year's income")
```
<!--output-->
```text
months with a loss: {2023: 5, 2024: 5, 2025: 4}
operating income, January and February 2025 ($): -8,071
operating income, December 2025 ($): 19,344 or 48.5% of the year's income
operating income, November and December 2025 ($): 25,777 or 64.6% of the year's income
```

Four to five months a year show a **loss** (January to April in 2025): the company loses \$8,071 in January and February, then makes up for it from May on and above all at the end of the year. **December brings in \$19,344, or 48.5% of the year's income**, and November and December together \$25,777 (64.6%). This profile has two consequences for the analyst: never judge a year on one quarter, and compare **a month with the same month of the previous year**, not with the month before. Rent, salaries, and depreciation fall due every month, whatever the activity; this is what makes the January lull so costly. We will measure this rigidity in section 9.3.

> 📒 **Practice.** Workbook, chapter 9: application 9.1 and exercises 9.1 to 9.3.
