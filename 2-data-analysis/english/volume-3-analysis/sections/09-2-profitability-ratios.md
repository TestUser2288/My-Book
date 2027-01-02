## 9.2 Profitability and ratios

A number on its own says almost nothing: \$39,879 of operating income, is that a lot? **Ratios** relate one number to another (income to revenue, inventory to purchases) to obtain measures that are **comparable** from one year to the next, from one company to another, from one channel to another. This section presents four families of them: margins, profitability, the management of the operating cycle (inventory, customers, suppliers), and financial strength.

### 9.2.1 Margins: what we keep of each dollar sold

The **gross margin rate** is gross margin divided by revenue before tax; the **operating margin rate** is operating income divided by that same revenue. The first measures what we earn **on the goods**, the second what is left **after all expenses**.

```python hide-code
t = pd.DataFrame({"Gross margin rate (%)": rat["gross_margin_rate"] * 100, "Operating margin rate (%)": rat["operating_margin_rate"] * 100,
                  "Staff costs as a share of revenue (%)": rat["staff_share"] * 100}).T
print(tab(t, 1))
```
<!--output-->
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

```python hide-code
t = rat[["current_ratio", "cash_ratio", "loan_to_equity", "equity_ratio"]].T
t.index = ["Current ratio", "Cash ratio", "Loan / equity", "Equity ratio"]
print(tab(t, 2))
```
<!--output-->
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
