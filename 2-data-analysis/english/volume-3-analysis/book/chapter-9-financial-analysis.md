# Chapter 9: ➕ Financial Analysis

> 🧭 **Supplementary chapter.** This chapter is entirely optional: the rest of the volume does not assume it. It shows how an analyst reads the company's accounts, measures its profitability, and separates the costs that follow activity from those that do not.

> "Revenue is vanity, profit is sanity, cash is reality."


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

```text
year                   2023     2024       2025
Revenue before tax  949,111  991,218  1,103,969
Purchases of goods  604,855  632,650    684,952
Stock change          1,624    1,803     -1,888
Gross margin        345,879  360,369    417,129
```

Let us check the line: in 2025, $1{,}103{,}969-684{,}952-1{,}888=417{,}129$. Gross margin **increases** by \$56,760 between 2024 and 2025, or 50 cents for each additional dollar of revenue. It remains to be seen what expenses do with it.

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


![From 2025 revenue (\$1,104 thousand before tax) to operating income (\$40 thousand): the cost of goods (purchases net of the stock change) takes away \$687 thousand, then seven expenses each take away \$20 to \$141 thousand.](figures/ch09-waterfall-2025.png)

Purchases take 62.0% of revenue; staff 12.8%, marketing 6.6%, rent 5.9%, delivery 2.9%, depreciation 2.1%, other costs 2.2%, bank fees 1.8%. That leaves 3.6%. The reading is immediate: a **small change in a big item** (two points of margin on the goods, or \$22,080) brings in more than **removing a small item altogether** (bank fees, \$19,872). To earn more, the first question is "how can we improve what we earn on each item?" before "how can we cut the small expenses?".

The same statement, read **month by month**, reveals something else: the **season**.

```text
months with a loss: {2023: 5, 2024: 5, 2025: 4}
operating income, January and February 2025 ($): -8,071
operating income, December 2025 ($): 19,344 or 48.5% of the year's income
operating income, November and December 2025 ($): 25,777 or 64.6% of the year's income
```

Four to five months a year show a **loss** (January to April in 2025): the company loses \$8,071 in January and February, then makes up for it from May on and above all at the end of the year. **December brings in \$19,344, or 48.5% of the year's income**, and November and December together \$25,777 (64.6%). This profile has two consequences for the analyst: never judge a year on one quarter, and compare **a month with the same month of the previous year**, not with the month before. Rent, salaries, and depreciation fall due every month, whatever the activity; this is what makes the January lull so costly. We will measure this rigidity in section 9.3.

> 📒 **Practice.** Workbook, chapter 9: application 9.1 and exercises 9.1 to 9.3.


## 9.2 Profitability and ratios

A number on its own says almost nothing: \$39,879 of operating income, is that a lot? **Ratios** relate one number to another (income to revenue, inventory to purchases) to obtain measures that are **comparable** from one year to the next, from one company to another, from one channel to another. This section presents four families of them: margins, profitability, the management of the operating cycle (inventory, customers, suppliers), and financial strength.

### 9.2.1 Margins: what we keep of each dollar sold

The **gross margin rate** is gross margin divided by revenue before tax; the **operating margin rate** is operating income divided by that same revenue. The first measures what we earn **on the goods**, the second what is left **after all expenses**.

```text
year                                   2023  2024  2025
Gross margin rate (%)                  36.4  36.4  37.8
Operating margin rate (%)               1.8   1.8   3.6
Staff costs as a share of revenue (%)  13.6  13.1  12.8
```

The gross margin rate is stable from 2023 to 2024 (36.4%), then gains 1.4 points in 2025 (37.8%). **This is the good news in the accounts**: the same waterfall, on \$1,104 thousand, brings in about \$15,800 more than at the 2024 rate. Where does it come from? Probably from a 3% price increase at the beginning of 2025 and a slightly different mix of sales; variance analysis (chapter 7) shows how to demonstrate it. The operating margin rate doubles, from 1.8% to 3.6%: gross margin contributes 1.4 points, and expenses, which grew more slowly than sales, another 0.4 point (they go from 34.6% to 34.2% of revenue).

> 📐 **For those who want the formula.** Operating income is written $R = \tau S - C$, where $S$ is revenue, $\tau$ the gross margin rate, and $C$ the total expenses. If revenue is multiplied by $(1+g)$ and expenses by $(1+h)$ with $h<g$, income increases by $\tau gS-hC$: we gain if the **additional gross margin** exceeds the **additional expenses**. Between 2024 and 2025: $0.5034\times112{,}751\approx56{,}760$ of gross margin (taking the margin on the **additional** revenue only) against $34{,}480$ of expenses. That 50.3% is far above the average rate (36 to 38%): the price increase applies to **all** sales, not only to the new ones.

### 9.2.2 Profitability: what does the money invested bring in?

A margin says what we keep of sales; **profitability** says what we earn relative to **the money invested** by the owners. The most common ratio is the **return on equity** (ROE): net income divided by equity.

Our accounts do not give net income; we **approximate** it as 70% of operating income (a simplifying assumption). The resulting return is 7.3% in 2023, 7.1% in 2024, and 13.8% in 2025.

```python
print("approximate net income ($):", {int(a): fmt(v) for a, v in rat["approx_net_income"].items()})
print("return on equity (%):", {int(a): fmt(v * 100, 1) for a, v in rat["return_on_equity"].items()})
```
<!--output-->
```text
approximate net income ($): {2023: '11,867', 2024: '12,319', 2025: '27,915'}
return on equity (%): {2023: '7.3', 2024: '7.1', 2025: '13.8'}
```

Return on equity almost doubled in 2025: income more than doubled, while equity grew by only 16%. **But** it also depends on the denominator: a company can show a handsome return because its equity is small (it is heavily in debt); so read it together with the debt ratios of section 9.2.4.

> ⚠️ **Pitfall: a return is not a performance.** A rate of 13.8% means nothing until you know **what** you are comparing it with: the rate of a risk-free investment, that of the industry, that of previous years. And it rests here on an **approximate** net income: never quote a rate from this chapter as that of a real company.

### 9.2.3 Inventory, customers, suppliers: the operating cycle

Between the moment we pay for goods and the moment we collect the money from their sale, cash is **tied up**. Three measures express this in days.

- **Inventory turnover** compares the year's purchases with the year-end inventory: 4.4 in 2023, 4.3 in 2024, and 4.2 in 2025, meaning that the inventory is renewed a little more than four times a year. In days, $365/4.23\approx86$ days of inventory in 2025, against 83 in 2023: **inventory is growing slightly faster than purchases**.
- The **customer payment period** divides receivables by revenue and multiplies by 365: 10.6 days (an average over all sales, including those paid on the spot).
- The **supplier payment period** divides payables by purchases: 42.6 days.

These last two periods are **identical** in all three years: this is not a constant of nature, it is a consequence of how the accounts were made up (receivables and payables proportional to sales and purchases). In real accounts, a drift in these periods would be a valuable signal.

The **working capital requirement** (WCR) sums up the cycle: what we must **finance** for the business to run. We define it here as $\text{inventory}+\text{receivables}-\text{payables}$.

```python
t = rat[["inventory_turnover", "inventory_days", "receivable_days", "payable_days", "wcr",
         "wcr_days_of_revenue"]].T
t.index = ["Inventory turnover (per year)", "Days of inventory", "Customer payment period (days)",
           "Supplier payment period (days)", "WCR ($)", "WCR in days of revenue"]
txt = t.astype(object).apply(lambda r: r.map(lambda v: fmt(v, 0 if r.name == "WCR ($)" else 1)), axis=1)
print(txt.to_string())
```
<!--output-->
```text
year                              2023     2024     2025
Inventory turnover (per year)      4.4      4.3      4.2
Days of inventory                 83.0     84.6     86.3
Customer payment period (days)    10.6     10.6     10.6
Supplier payment period (days)    42.6     42.6     42.6
WCR ($)                         94,583  101,762  114,186
WCR in days of revenue            36.4     37.5     37.8
```

The WCR goes from \$94,583 to \$114,186: the business needs **\$19,603 more financing** in two years, or more than a third of the combined operating income of 2024 and 2025 (\$57,478). In other words, **part of the income is not cash**: it is sitting in inventory. A positive income and falling cash are compatible, and this is a classic of growth.

> 💡 **Intuition.** Income says whether we are **profitable**; cash says whether we can **pay our bills**; the WCR links the two. A company that grows fast needs more inventory, hence more financing: it can run short of money while it is making money.

### 9.2.4 Liquidity and debt: is the company sound?

**Liquidity** measures the ability to pay short-term debts. We relate the assets that turn into money within the year (inventory, receivables, cash) to the debts due within the year (suppliers, other liabilities, and the part of the loan to be repaid, which we assume to be \$15,000 a year). The **current ratio** uses all these assets; the **cash ratio** uses cash alone.

The **debt ratio** used here compares the loan with equity, and the **equity ratio** is the share of equity in all the financing.

```text
year           2023  2024  2025
Current ratio  2.00  1.99  2.04
Cash ratio     0.84  0.81  0.84
Loan / equity  0.56  0.43  0.30
Equity ratio   0.43  0.46  0.50
```

The current ratio is stable, around 2.0: the company has two dollars of short-term assets for each dollar of short-term debt. The cash ratio is 0.84: cash alone does not cover **all** the debts due, but there are also receivables and an inventory that can be sold (in about 86 days). Above all, **debt is falling** (from 0.56 to 0.30) and the equity ratio is rising (from 0.43 to 0.50): the company is repaying its loan and keeping its profits. It is more and more solid, and this is another answer for the owner: profitability is low, but the **financial structure is improving**.

> 🧭 **In practice.** There is no universal threshold: an "acceptable" liquidity ratio depends on the industry, the season, and payment habits. Compare a company with **itself over time** and with **similar** companies, never with a magic value.

### 9.2.5 Horizontal and vertical analysis

Two very simple ways of reading accounts deserve a name.

- **Horizontal analysis** compares the same line **over time**: revenue grows by 11.4%, operating income by 126.6%, inventory by 10.4% (from \$146,660 to \$161,898), marketing by 22.0% (from \$59,975 to \$73,145).
- **Vertical analysis** expresses each line **as a percentage of a base** (revenue for the income statement, the total for the balance sheet): staff costs weigh 12.8% of revenue, inventory 39.7% of the balance sheet total.

```python
base = ann.loc[[2024, 2025], ["revenue_before_tax", "purchases", "staff_costs", "marketing", "delivery",
                              "operating_income"]]
print("change 2025 / 2024 (%):", {k: fmt(v, 1) for k,
                                  v in ((base.loc[2025] / base.loc[2024] - 1) * 100).items()})
print("inventory / balance sheet total 2025 (%):", fmt(bs.loc[2025, "inventory"] / assets[2025] * 100, 1))
```
<!--output-->
```text
change 2025 / 2024 (%): {'revenue_before_tax': '11.4', 'purchases': '8.3', 'staff_costs': '8.7', 'marketing': '22.0', 'delivery': '17.0', 'operating_income': '126.6'}
inventory / balance sheet total 2025 (%): 39.7
```

These changes point to the item to watch: **marketing is growing almost twice as fast as revenue** (+22.0% against +11.4%), delivery by 17.0%, staff costs by 8.7% (more slowly than sales), purchases by 8.3%. The differences between these rates, set against the size of each item, explain how the income is formed.

### 9.2.6 Comparing with an industry, without overinterpreting

An industry provides reference points: the median and quartiles of each indicator over a sample of companies. The values in `industry_benchmark.csv` are **fictitious**, but the reasoning is real.

```python
ref = bm.set_index("indicator")
row = lambda name, value: (name, fmt(value, 1),
                           fmt(ref.loc[name, "quartile_1"], 1) + " – " + fmt(ref.loc[name, "quartile_3"], 1))
print(*[row("Gross margin rate (before tax)", rat.loc[2025, "gross_margin_rate"] * 100),
        row("Inventory turnover (per year)", rat.loc[2025, "inventory_turnover"]),
        row("Staff costs as a share of revenue", rat.loc[2025, "staff_share"] * 100)], sep="\n")
```
<!--output-->
```text
('Gross margin rate (before tax)', '37.8', '33.0 – 42.0')
('Inventory turnover (per year)', '4.2', '3.0 – 5.8')
('Staff costs as a share of revenue', '12.8', '19.0 – 29.0')
```

The shop is **within the range** of the industry for gross margin (37.8% for a median of 38.0%) and for inventory turnover (4.2 for a median of 4.2); its share of staff costs (12.8%) is **well below the first quartile** (19%). Should we be pleased? No, not without looking into it: the shop employs few people relative to its revenue (it is a small business, and other tasks may be handled by the owner or by a parent group), or its staff costs are reported incorrectly. **A gap from the industry is a question, not an answer.**

> ⚠️ **Pitfalls of comparison.** (1) Definitions vary from one source to another (turnover computed on purchases or on the cost of goods sold; margin before or after discounts). (2) The companies in an "industry" are very mixed (size, mix of channels). (3) A ratio at the median is not good in itself, and a ratio outside the range is not bad in itself. (4) The industry values here are fictitious; real values go out of date and must be checked.

> ✅ **Key takeaways.** Ratios make accounts comparable: **margins** (what we keep of sales), **profitability** (what we earn on the money invested), **operating cycle** (inventory, payment periods, WCR), and **strength** (liquidity, debt). Read them **over time** and **with reference points**, keeping in mind that each ratio has a definition that must be written down.

> 📒 **Practice.** Workbook, chapter 9: application 9.2 and exercises 9.4 to 9.6.


## 9.3 Cost analysis and the break-even point

Why did \$112,751 of additional revenue leave only \$22,280 of income? Because **not all costs react to activity in the same way**: some follow sales, others fall due every month whatever happens. Separating the two is the central move of cost analysis, and it leads to three practical questions: from what revenue do we start making money? What is the margin of safety? Which channel really brings in money?

### 9.3.1 Fixed costs and variable costs

A **variable cost** increases when activity increases (goods, payment fees, delivery); a **fixed cost** does not depend on activity in the short term (rent, depreciation, most salaries). The border is often blurred: a salary can be fixed by contract and variable through overtime; advertising spend is fixed **once it is decided**, but it is chosen according to the season.

Rather than sorting by intuition, we can **measure**: for each cost line, we look at how the monthly spending varies with the month's revenue, using a linear regression on the 36 months:

$$\text{cost}_{\text{month}} = a + b\times \text{revenue}_{\text{month}}.$$

The slope $b$ is the **variable part** (the cents of cost per dollar of revenue), the constant $a$ the **fixed part per month**.

```python
r = reg[["slope", "constant", "r2", "ci_low", "ci_high"]].copy()
r.index = ["Purchases", "Staff", "Rent", "Marketing", "Delivery", "Bank fees", "Depreciation", "Other costs"]
print(r.drop(index="Depreciation").round(3).to_string())
```
<!--output-->
```text
             slope  constant     r2  ci_low  ci_high
Purchases    0.610  1832.130  0.989   0.587    0.633
Staff        0.046  7178.626  0.923   0.042    0.051
Rent         0.002  5070.676  0.057  -0.001    0.004
Marketing    0.043  1524.341  0.595   0.030    0.055
Delivery     0.033  -486.180  0.929   0.029    0.036
Bank fees    0.018    -0.246  1.000   0.018    0.018
Other costs  0.003  1771.860  0.118   0.000    0.006
```

Each line reads as follows: **purchases** follow revenue at \$0.610 per dollar (confidence interval from 0.587 to 0.633) with an $R^2$ of 0.99: these are **almost purely variable** costs. **Bank fees** are \$0.018 per dollar, with no noise at all ($R^2=1.00$): a proportional commission. **Delivery** is variable (\$0.033, $R^2=0.93$). **Staff costs** have a fixed part of \$7,179 a month and a variable part of \$0.046 per dollar (from 0.042 to 0.051), which can be read as bonuses or overtime. **Rent**, **other costs**, and **depreciation** have a zero or negligible slope: they are **fixed**.


**Marketing** calls for caution: its slope is \$0.043 per dollar, but its $R^2$ is only 0.60. This is not a mechanical link between sales and advertising: the spending is **decided according to the calendar** (higher in November, December, and the spring), precisely when sales are strong. Treating it as variable would amount to believing that sales **cause** the spending; we will therefore treat it as a **fixed** cost over the year (a budget decision), while keeping in mind that this is a modeling choice.

> ⚠️ **Pitfall: a slope is not a law.** The regression describes **what happened** over 36 months, with the roundings and the seasons. It assumes that the relationship is linear and stable; a new lease or a renegotiated commission would make it wrong. And, like any estimate, it has a confidence interval: that of staff costs goes from 0.042 to 0.051, a factor of 1.2 between the bounds. Finally, anything that changes **at the same time** as sales gets mixed in: staff costs and rent went up in January 2025, the year in which sales grew. If we isolate that step (with a variable equal to 1 in 2025), the slope of staff costs falls to 0.044 and that of rent to zero.

### 9.3.2 The contribution margin and the break-even point

With this separation, we obtain two quantities:

- the **variable costs** of 2025: purchases net of the stock change, delivery, bank fees, and the variable part of staff costs (\$0.046 per dollar of revenue), which add up to \$789,506, or **71.5%** of revenue;
- the **fixed costs** of 2025: everything else (rent, marketing, depreciation, other costs, and the fixed part of staff costs), or \$274,584.

The **contribution margin** is revenue minus variable costs: it is what is left **to pay the fixed costs**, and then to make the income. Its **rate** is $1-0.715=28.5\%$: out of each dollar sold, 28.5 cents contribute to the fixed costs.

The **break-even point** is the revenue at which the contribution margin exactly covers the fixed costs, in other words at which the income is zero:

$$\text{revenue}^{*}=\frac{\text{fixed costs}}{\text{contribution margin rate}}.$$

Why this formula? Write $S$ for revenue, $m$ for the contribution margin rate, and $F$ for the fixed costs. Operating income is $R=mS-F$. It is zero when $S=F/m$.

```python
x = ann.loc[2025]
staff_var = reg.loc["staff_costs", "slope"] * x["revenue_before_tax"]          # variable part of staff costs
vc = (x["purchases"] - x["stock_change"]) + x["delivery"] + x["bank_fees"] + staff_var
fc = x["total_expenses"] - x["delivery"] - x["bank_fees"] - staff_var
be = O.break_even(x["revenue_before_tax"], vc, fc)
vc_share, cm_pct = fmt(vc / x["revenue_before_tax"] * 100, 1), fmt(be["cm_rate"] * 100, 1)
print("variable costs: $" + fmt(vc), "(" + vc_share + "% of revenue) | fixed costs: $" + fmt(fc))
print("contribution margin rate:", cm_pct + "% | break-even point: $" + fmt(be["break_even"]),
      "| check, operating income: $" + fmt(x["revenue_before_tax"] - vc - fc))
```
<!--output-->
```text
variable costs: $789,506 (71.5% of revenue) | fixed costs: $274,584
contribution margin rate: 28.5% | break-even point: $963,968 | check, operating income: $39,879
```

The break-even point of 2025 is **\$963,968** of revenue, against \$1,103,969 achieved. The check does return the operating income (\$39,879). In orders: with an average order value of \$85.27 before tax (\$1,103,969 for 12,946 orders), the break-even point corresponds to about **11,304 orders**, against 12,946 achieved.


![Revenue line (blue) and total cost line (red) against annual revenue in 2025: they cross at the break-even point, at \$964 thousand; the shop achieved \$1,104 thousand, above that point. Fixed costs (dashed), \$275 thousand, are the same whatever the revenue.](figures/ch09-break-even-2025.png)

> 💡 **Intuition.** Below the break-even point, each dollar of revenue **reduces the loss** by 28.5 cents; above it, each dollar **increases the profit** by 28.5 cents. The total cost line is less steep than the revenue line because variable costs take only 71.5% of each dollar: the difference is the margin that builds the income.

### 9.3.3 Margin of safety and operating leverage

Two indicators complete the break-even point.

The **margin of safety** is the share of revenue that could disappear before we reach the break-even point: $(S-S^{*})/S$, where $S^{*}$ is the break-even revenue. In 2025, it is **12.7%**: if revenue falls by more than 12.7% because we sell **fewer items**, the company loses money (with lower selling prices, the break-even point would come much sooner, because purchases would not decrease).

The **operating leverage** (or degree of operating leverage) is the ratio of the contribution margin to operating income: it says **by what percentage income moves when revenue moves by 1%**. In 2025, it is 7.9: +1% of revenue gives about +7.9% of income (and −1% gives −7.9%). The heavier the fixed costs and the closer we are to the break-even point, the larger the effect, in both directions.

```python
comp = {}
for yr in (2023, 2024, 2025):
    y = ann.loc[yr]
    sv_ = reg.loc["staff_costs", "slope"] * y["revenue_before_tax"]
    vc_ = (y["purchases"] - y["stock_change"]) + y["delivery"] + y["bank_fees"] + sv_
    fc_ = y["total_expenses"] - y["delivery"] - y["bank_fees"] - sv_
    comp[yr] = O.break_even(y["revenue_before_tax"], vc_, fc_) | {"fixed_costs": fc_,
                                                                  "revenue": y["revenue_before_tax"]}
print(pd.DataFrame(comp).T[["revenue", "fixed_costs", "break_even", "margin_of_safety",
                            "leverage"]].round(3).to_string())
```
<!--output-->
```text
        revenue  fixed_costs  break_even  margin_of_safety  leverage
2023   949111.0   244648.722  887600.830             0.065    15.430
2024   991218.0   251947.937  926493.471             0.065    15.314
2025  1103969.0   274583.882  963967.803             0.127     7.885
```

The three years can be compared: the break-even point goes from \$887,601 to \$963,968 (+8.6%), fixed costs from \$244,649 to \$274,584 (+12.2%), but revenue grew faster, so that the margin of safety **almost doubles** (from 6.5% to 12.7%) and operating leverage **is halved** (from 15.4 to 7.9). This is the second answer to the owner, and it says more than the margin rate alone: **the company has moved away from the cliff edge**. In 2023 and 2024, a 6.5% fall in sales would have been enough to wipe out the income; in 2025, it would take nearly twice that. What looks like a small profit is in fact a **less fragile** profit.

> 🧭 **In practice.** Operating leverage is a **magnifying glass**: it amplifies the good years and the bad ones. A seasonal business with heavy fixed costs (rent, salaries) is very sensitive: a failed December weighs on the whole year, because December alone brings in nearly half of the income.

### 9.3.4 Profitability by channel: the trap of allocation keys

The owner wants to know which channel (the shop, the website, social media) makes money. For each one, we compute the gross margin (sales before tax minus the purchase cost of the goods sold), then we take away its costs.

- Some costs are **direct**: delivery (the website and social media only), bank fees (in proportion to sales), marketing (we assign paid advertising and email spending to the website, and social media spending to the `Social` channel: this is an **assumption** of the chapter).
- Others are **shared**: staff, rent, depreciation, other costs. To charge them to the channels, we need an **allocation key**, in other words a choice.

The **contribution** of a channel is its gross margin minus its direct costs: it is what the channel brings toward paying the shared costs. The **income** of a channel is its contribution minus its share of the shared costs, which depends on the key.

```python
g, tot = O.channel_profitability(orders, lines, prod, inc, camp)
t = g[["revenue_before_tax", "gross_margin", "contribution", "income_revenue_key",
       "income_orders_key"]].round(0).astype(int)
t.columns = ["Revenue", "Gross margin", "Contribution", "Income (revenue key)", "Income (orders key)"]
print(t.to_string())
```
<!--output-->
```text
         Revenue  Gross margin  Contribution  Income (revenue key)  Income (orders key)
channel                                                                                
Shop      467478        177622        169207                 62194                62975
Social    121729         46392         15683                -12183               -12154
Website   514763        195003        109595                 -8242                -9052
```


![Contribution and income by channel in 2025, with two allocation keys for the shared costs. The shop makes money in every case; the Social and Website channels show a loss with each key, while bringing in a positive contribution.](figures/ch09-channels.png)

The **shop** brings in \$169,207 of contribution and \$62,194 of income with the "revenue" key (\$62,975 with the "orders" key). **Social media** and the **website** each have a positive contribution (\$15,683 and \$109,595) but a **negative income** once their share of the shared costs is charged (−\$12,183 and −\$8,242 with the "revenue" key). The choice of key changes the numbers by a few hundred dollars (here, a loss of \$9,052 for the website with the "orders" key), but **not the conclusion**, because the two keys allocate the shared costs in almost the same way: the average order value is similar from one channel to the next (about \$85 before tax).

The question "should we close the social media channel?" shows the danger of reading income by channel: closing it **would remove its contribution of \$15,683**; the shared costs charged to it (\$27,866) would not disappear for all that (the rent stays the same). The company's income **would fall** by \$15,683 (less if some of these customers then bought through another channel), and would not rise by \$12,183. Conversely, if a reorganization makes it possible to remove a real part of the shared costs, the calculation changes. The practical rule: **to decide whether to keep or close a channel, look at the contribution (and what can really be saved), not at the income after allocation.**

The sum of the incomes by channel (\$41,769) differs from the company's operating income (\$39,879) by \$1,890: this is the **stock change** of −\$1,888, which is not assigned to any channel, plus \$2 of rounding.

> ⚠️ **Pitfall: allocation keys manufacture results.** Allocating by revenue amounts to saying that each dollar sold costs the same in staff and rent; allocating by orders says that each order costs the same. No key is "true." If two reasonable keys give opposite conclusions, the right question is not "which one should we choose?" but "**what does the contribution, which depends on no key, tell me?**".

### 9.3.5 A price increase or a volume increase?

The fixed cost / variable cost model lets us put numbers on two very different levers. A **1% price increase** at constant volume adds 1% to revenue **without adding** any purchases or deliveries; only the costs proportional to sales (bank fees, variable part of staff costs) increase. A **1% volume increase** adds 1% to revenue **and** 1% to all variable costs.

```python
rev25 = x["revenue_before_tax"]
tied_to_rev = x["bank_fees"] + reg.loc["staff_costs", "slope"] * rev25          # costs proportional to revenue
price = 0.01 * rev25 - 0.01 * tied_to_rev
volume = 0.01 * (rev25 - vc)
pct = lambda v: "(+" + fmt(v / x["operating_income"] * 100, 1) + "%)"
print("effect on operating income: +1% of price: $" + fmt(price), pct(price),
      "| +1% of volume: $" + fmt(volume), pct(volume))
```
<!--output-->
```text
effect on operating income: +1% of price: $10,328 (+25.9%) | +1% of volume: $3,145 (+7.9%)
```

**One point of price is worth three points of volume**: +1% of price brings in \$10,328 (+25.9% of income), +1% of volume \$3,145 (+7.9%), a ratio of 3.3. This is the most useful result of the chapter for a discussion with the owner: the 3% price increase made in 2025 probably contributed more to income than the rise in the number of orders. Be careful, though: a price increase **is not free**, because it can reduce volume; we then look for the fall in volume that cancels the gain, and that is the subject of sensitivity analysis (chapter 13).

> ✅ **Key takeaways.** Separating **fixed** and **variable** costs (by regression, with an interval) gives the **break-even point**, the **margin of safety**, and the **operating leverage**. To judge a channel or a product, look at its **contribution** rather than its income after an allocation key, and keep in mind that **one point of price is worth far more than one point of volume** when variable costs are high.

> 📒 **Practice.** Workbook, chapter 9: applications 9.3 to 9.5 and exercises 9.7 to 9.9.


## Chapter 9 summary

You can now:

- **read** an income statement as a waterfall (revenue, gross margin, expenses, operating income) and a balance sheet as an equality (assets = liabilities + equity), and **check** their consistency: the revenue in the accounts found again in the sales of the database to within 50 cents, a balance sheet that balances to within \$1 of rounding;
- **explain** a change by comparing two waterfalls: between 2024 and 2025, +\$112,751 of revenue, +\$56,760 of gross margin, +\$34,480 of expenses, hence +\$22,280 of operating income, or **19.8 cents** per additional dollar sold;
- **compute** and interpret the ratios of margin (gross margin rate from 36.4% to 37.8%, operating margin rate from 1.8% to 3.6%), of profitability (approximate return on equity from 7.1% to 13.8%), of the operating cycle (86 days of inventory, working capital requirement of \$114,186), and of strength (current ratio of 2.0, loan-to-equity from 0.56 to 0.30);
- **compare** with an industry without overinterpreting: a gap is a question, not an answer;
- **separate** fixed and variable costs by regression (purchases at \$0.610 per dollar of revenue, bank fees at \$0.018, staff costs with a fixed part and a variable part), and deduce the **break-even point** (\$963,968), the **margin of safety** (12.7%), and the **operating leverage** (7.9);
- **judge a channel** by its contribution rather than by an income that depends on the allocation key, and put a number on the effect of a price increase (+1%: \$10,328) against a volume increase (+1%: \$3,145).

The following table sums up the answer to the owner: "why do we earn so little?"

| Question | What we measured |
|---|---|
| How much is left of \$100 sold? | \$3.60 of operating income; \$62 goes to the goods |
| Why so little gain for 11% more sales? | Out of each additional dollar, 50.3 cents of gross margin and 30.6 cents of new expenses (including 11.7 of marketing and 10.1 of staff costs): 19.8 cents are left, apart from rounding |
| Is income growing all the same? | Yes: +127%; gross margin gains 1.4 points (price, mix) |
| Is the company more fragile or more solid? | More solid: margin of safety from 6.5% to 12.7%, leverage halved, loan-to-equity from 0.56 to 0.30 |
| Where is the money? | Part of it is sitting in inventory: the working capital requirement grew by \$19,603 in two years |
| Which lever counts most? | One point of price brings in 3.3 times as much as one point of volume |

Three ideas to take away. **First, income is a waterfall, not a number**: we explain it by comparing two waterfalls item by item. **Next, profitability, strength, and cash are three different questions**: a company can make money and run short of it (inventory), or make little and grow stronger. **Finally, not all costs respond to activity in the same way**: it is the separation between fixed and variable that explains operating leverage, the break-even point, and the direction of a decision (price, volume, channel).

> ⚠️ **An honest reminder.** The accounts in this chapter are **simulated and simplified** (example sales tax, approximate net income, balance sheet balanced by construction, constant payment periods, stock change unrelated to the balance sheet), the industry is fictitious, and the separation of costs is that of a **model**: a real accountant or financial controller has more information (detailed accounts, treatment of inventory, taxes) and rules specific to your country. Nothing here is accounting or tax advice.

The next chapters extend this reading: chapter 10 links marketing spend to sales (acquisition cost, return on investment), and chapter 13 takes sensitivity analysis further (for example, by how much volume can fall after a price increase).

> 📒 **Practice.** Workbook, chapter 9: applications 9.1 to 9.5 (cross-checking the accounts, ratios, fixed and variable costs, profitability by channel, price increase or volume increase) and exercises 9.1 to 9.9.
