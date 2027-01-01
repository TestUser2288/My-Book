## 1.5 ➕ Going further: everyday business math

> 🧭 **Supplementary section.** It requires no statistics, only calculations that **every analyst does every week** and yet regularly gets wrong: percentages, growth rates, weighted averages, margins, rounding. Each calculation is first done by hand on a short example, then checked on the shop's data. You can read this section at any time, or come back to it when a number "does not add up".

### 1.5.1 Percentages: share, change, points

A **percentage** is a fraction expressed out of one hundred. It is used for two very different things that you must be able to tell apart:

- a **share**: "the website accounts for 47% of orders" (a part compared with a whole);
- a **change**: "revenue increased by 11%" (a change compared with the starting value), $\dfrac{\text{final value}-\text{initial value}}{\text{initial value}}$.

The classic confusion is between **percentage points** and **percent**. The share of orders placed on the website went from 37.4% in 2023 to 46.9% in 2025. We can say:

- "the website's share rose by **9.5 percentage points**": this is the difference between two percentages;
- "the website's share rose by **25%**": this is the **relative** change ((46.9 − 37.4) / 37.4).

Both are correct, and they do not say the same thing. In a report, always write **the unit** ("percentage points" or "%"): writing "+9.5%" for 9.5 points is one of the most common dashboard mistakes.

Three calculation pitfalls come back again and again.

- **Changes do not add up.** A 10% increase followed by a 10% decrease does not bring you back to where you started: $100\times1.10\times0.90=99$, that is, **−1%**. Likewise, to get back to the starting point after a 20% decrease, you need a **25%** increase ($0.80\times1.25=1$), not 20%.
- **A discount is not undone with the same percentage.** A \$60 price reduced by 20% becomes \$48; to get back to \$60, you add \$12 to \$48, that is, 25%.
- **To recover the base, divide; do not subtract.** A price of \$120 with tax, with a sales tax of 20% (an example rate), corresponds to a price before tax of $120/1.20=100$ dollars, **not** $120-0.20\times120=96$ dollars. The percentage applies to the **base**, that is, to the price before tax, not to the price with tax.

```python hide
cs = od.groupby(["year", "channel"]).size().unstack()
sh = cs.div(cs.sum(axis=1), axis=0) * 100
NUM("share_web_23", sh.loc[2023, "Website"]); NUM("share_web_25", sh.loc[2025, "Website"])
NUM("diff_pts", sh.loc[2025, "Website"] - sh.loc[2023, "Website"]); NUM("diff_rel", (sh.loc[2025, "Website"] / sh.loc[2023, "Website"] - 1) * 100)
assert round(100 * 1.10 * 0.90, 6) == 99 and abs(0.80 * 1.25 - 1) < 1e-12 and 60 * 0.8 == 48 and abs(120 / 1.2 - 100) < 1e-9
```
<!--output-->
```text
NUM share_web_23 37.41460851287441
NUM share_web_25 46.94886451413564
NUM diff_pts 9.534256001261234
NUM diff_rel 25.482709508988943
```

### 1.5.2 Growth rates

The shop's revenue was **\$1,138,932** in 2023, **\$1,189,461** in 2024, and **\$1,324,764** in 2025. How can we sum up this change?

**The growth rate** between two periods is the relative change: +4.4% from 2023 to 2024 and +11.4% from 2024 to 2025. But over two years, the total increase is **not** the sum of the two rates. Rates **compound** (we multiply them):

$$(1+g_{24})\,(1+g_{25})=1+g_{23\to25}.$$

Here, the product of the two factors is 1.1632, that is, **+16.3%** over two years.

To compare periods of different lengths, we use the **compound annual growth rate** (CAGR): the constant rate that would produce the same total growth.

$$\text{CAGR}=\left(\frac{\text{final value}}{\text{initial value}}\right)^{1/\text{number of years}}-1.$$

**By hand.** A figure that goes from 100 to 121 in two years has a CAGR of $\sqrt{1.21}-1=10\%$ a year (and not 21/2 = 10.5%): $100\times1.10\times1.10=121$. For the shop: (1,324,764 / 1,138,932)^(1/2) − 1 = **7.85%** a year, while the arithmetic mean of the two yearly rates is 7.91%. The two are close here (the yearly rates are not far apart); they diverge when the rates are very different.

An **index** (base 100) makes reading easier: we set the starting value to 100. With 2023 as base 100, revenue is 104.4 in 2024 and 116.3 in 2025: we read the percentage changes since 2023 directly.

#### Comparing with the right month

Can we say "December sales are up 28%: an excellent month"? Only compared with November, and that is misleading: because of **seasonality**, December beats November every year. The figure shows the monthly revenue of each year (left), then, for 2025, the change **from the previous month** (blue bars) and **from the same month of the previous year** (orange bars).

```python hide
rev_m = li.assign(month=li["order_date"].dt.month).groupby(["year", "month"])["amount"].sum().unstack(0)
rev_y = li.groupby("year")["amount"].sum()
NUM("rev23", rev_y[2023]); NUM("rev24", rev_y[2024]); NUM("rev25", rev_y[2025])
g24 = rev_y[2024] / rev_y[2023] - 1; g25 = rev_y[2025] / rev_y[2024] - 1
NUM("g24", g24 * 100); NUM("g25", g25 * 100)
NUM("total_factor", (1 + g24) * (1 + g25)); NUM("g_total", ((1 + g24) * (1 + g25) - 1) * 100)
assert abs((1 + g24) * (1 + g25) - rev_y[2025] / rev_y[2023]) < 1e-12
cagr = (rev_y[2025] / rev_y[2023]) ** 0.5 - 1
NUM("cagr", cagr * 100); NUM("mean_g", (g24 + g25) / 2 * 100)
NUM("idx24", rev_y[2024] / rev_y[2023] * 100); NUM("idx25", rev_y[2025] / rev_y[2023] * 100)
assert abs(1.21 ** 0.5 - 1.10) < 1e-12 and (rev_m.loc[12] > rev_m.loc[11]).all()
mom = rev_m[2025].pct_change() * 100; yoy = (rev_m[2025] / rev_m[2024] - 1) * 100
NUM("mom_dec", mom[12]); NUM("yoy_dec", yoy[12]); NUM("mom_min", mom.min()); NUM("mom_max", mom.max()); NUM("yoy_min", yoy.min()); NUM("yoy_max", yoy.max())
month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
fig, axs = plt.subplots(1, 2, figsize=(10.4, 3.7), gridspec_kw={"width_ratios": [1, 1.25]}, constrained_layout=True)
ax = axs[0]
for yr, col in ((2023, MUTED), (2024, BLUE), (2025, ORANGE)):
    ax.plot(range(1, 13), rev_m[yr] / 1000, "o-", color=col, ms=3.5, label=str(yr))
ax.set_xticks(range(1, 13)); ax.set_xticklabels([m[0] for m in month_names], fontsize=8)
ax.set_ylabel("monthly revenue ($ thousand)"); ax.set_title("A very marked season"); ax.legend(fontsize=8.5, loc="upper left")
ax = axs[1]
xs_ = np.arange(1, 13); w = 0.38
ax.bar(xs_[1:] - w / 2, mom.values[1:], w, color=BLUE, label="from the previous month")
ax.bar(xs_ + w / 2, yoy.values, w, color=ORANGE, label="from the same month of 2024")
ax.axhline(0, color=INK2, lw=0.8)
ax.set_xticks(xs_); ax.set_xticklabels([m[0] for m in month_names], fontsize=8)
ax.set_ylim(-22, 38); ax.set_ylabel("change (%)"); ax.set_title("2025: two ways of comparing"); ax.legend(fontsize=8.5, loc="upper left")
style.save(fig, "ch01-growth.png")
```
<!--output-->
```text
NUM rev23 1138932.39
NUM rev24 1189461.17
NUM rev25 1324763.72
NUM g24 4.436503908717526
NUM g25 11.375112816839582
NUM total_factor 1.1631627405029723
NUM g_total 16.31627405029723
NUM cagr 7.850022740051954
NUM mean_g 7.905808362778554
NUM idx24 104.43650390871753
NUM idx25 116.31627405029722
NUM mom_dec 27.766252896799127
NUM yoy_dec 16.872349082032258
NUM mom_min -19.171320993982512
NUM mom_max 27.766252896799127
NUM yoy_min -1.1970163144260026
NUM yoy_max 18.51287221722828
figure: ch01-growth.png
```

![Left, the monthly revenue of each year: the season (summer dip, November-December peak) is the same from one year to the next, with a level that rises. Right, for 2025, the change from the previous month (blue) swings widely because of the season; the change from the same month of the previous year (orange) stays within a narrower range, around the yearly growth.](figures/ch01-growth.png)

The changes "from the previous month" go from −19% to +28%: they describe the **calendar**, not the health of the business. The changes "from the same month of 2024" go from −1% to +19%, a range less than half as wide, around the yearly growth of 11%: this is the comparison that **neutralizes the season**, and the one to prefer in a monthly report. December 2025, for example, is **16.9%** above December 2024.

### 1.5.3 Weighted averages and price-volume breakdown

#### The weighted average

When we average groups of **different sizes**, each group must count in proportion to its size. The **weighted average** is

$$\bar x_w=\frac{\sum_i w_i\,x_i}{\sum_i w_i},$$

where $w_i$ is the weight of group $i$ (the number of orders, the revenue…). **By hand.** Two channels: the website, with 300 orders averaging \$90, and the physical shop, with 100 orders averaging \$130. The simple average of the two is \$110, but the **weighted** average is $(300\times90+100\times130)/400=100$ dollars. That is the average order value of the whole.

In the shop's data for 2025, the three channels have the following average order values:

| Channel | Orders in 2025 | Average order value |
|---|---:|---:|
| Shop | 5,442 | \$103.08 |
| Social | 1,426 | \$102.44 |
| Website | 6,078 | \$101.63 |

The simple average of the three is \$102.38; the average weighted by the number of orders is **\$102.33**, which is exactly the average order value of 2025. The gap is tiny here because the three averages are almost equal, but the general rule stands: **to rebuild a total, weight**, and choose the **right** weight (here, the number of orders).

```python hide
c25 = od[od["year"] == 2025]
gc = c25.groupby("channel")["order_value"].agg(["size", "mean"])
for k, row in gc.iterrows():
    NUM(f"n_{k}25", row["size"]); NUM(f"m_{k}25", row["mean"])
NUM("simple_mean_channels", gc["mean"].mean()); NUM("weighted_mean_channels", (gc["size"] * gc["mean"]).sum() / gc["size"].sum()); NUM("mean25b", c25["order_value"].mean())
assert abs((gc["size"] * gc["mean"]).sum() / gc["size"].sum() - c25["order_value"].mean()) < 1e-9
assert (300 * 90 + 100 * 130) / 400 == 100
```
<!--output-->
```text
NUM n_Shop25 5442.0
NUM m_Shop25 103.08230613744948
NUM n_Social25 1426.0
NUM m_Social25 102.43643758765778
NUM n_Website25 6078.0
NUM m_Website25 101.6313672260612
NUM simple_mean_channels 102.38337031705616
NUM weighted_mean_channels 102.32996446778928
NUM mean25b 102.3299644677893
```

#### Price, volume, mix: why did revenue increase?

The owner asks: "Revenue for 2025 is up 11.4%: is it because we **sold more**, or because we **raised prices**?" Revenue is a **product**: $\text{revenue}=\text{units sold}\times\text{average revenue per unit}$. Its change therefore breaks down into two factors that **multiply**:

$$1+g_{\text{revenue}}=\underbrace{(1+g_{\text{volume}})}_{\text{units sold}}\times\underbrace{(1+g_{\text{price-mix}})}_{\text{average revenue per unit}}.$$

In 2025, the number of units sold rose by **7.4%** (from 33,323 to 35,801 units), and the average revenue per unit by **3.7%** (from \$35.69 to \$37.00). Check: 1.0744 × 1.0367 = 1.1138, which is indeed 1 + 11.4%. Catalog prices did go up by **3%** on January 1, 2025; the gap with the observed 3.7% comes from the **mix** (the share of each product in sales) and from **discounts** (the share of sales made under promotion). The moral: measured in logarithms, which turn the product into a sum, about **67%** of the growth of 2025 comes from **volume** and the rest from price and mix: a breakdown that neither number reveals on its own.

```python hide
u = li.groupby("year")["quantity"].sum()
NUM("u24", u[2024]); NUM("u25", u[2025])
NUM("rpu24", rev_y[2024] / u[2024]); NUM("rpu25", rev_y[2025] / u[2025])
gv = u[2025] / u[2024] - 1; gp = (rev_y[2025] / u[2025]) / (rev_y[2024] / u[2024]) - 1
NUM("g_vol", gv * 100); NUM("g_pm", gp * 100)
NUM("factor_vol", 1 + gv); NUM("factor_pm", 1 + gp); NUM("factor_rev", rev_y[2025] / rev_y[2024])
assert abs((1 + gv) * (1 + gp) - rev_y[2025] / rev_y[2024]) < 1e-12
NUM("share_vol", np.log(1 + gv) / np.log(rev_y[2025] / rev_y[2024]) * 100)
```
<!--output-->
```text
NUM u24 33323
NUM u25 35801
NUM rpu24 35.69490051916094
NUM rpu25 37.00353956593391
NUM g_vol 7.436305254628928
NUM g_pm 3.6661792797839654
NUM factor_vol 1.0743630525462893
NUM factor_pm 1.0366617927978397
NUM factor_rev 1.1137511281683958
NUM share_vol 66.57895183195005
```

### 1.5.4 Margin, markup, and sales tax

In our shop, the price on the tag is **with tax**; accounting revenue, on the other hand, is **before tax**, because the sales tax is handed over to the government. To talk about profitability, we must therefore first go back to amounts before tax: price before tax = price with tax / (1 + tax rate). In this book, the sales tax is **20%**: this is an example rate; the real one depends on the country and the product.

Three ideas look alike and must not be confused:

- the **gross margin** (in dollars): selling price before tax − purchase cost before tax;
- the **margin rate**: gross margin / **selling price before tax** (the share of the price that remains);
- the **markup rate**: gross margin / **purchase cost** (the percentage added to the cost).

**By hand.** A product sold for \$30.00 with tax, bought for \$15.00 before tax. Price before tax: $30/1.2=25.00$ dollars. Gross margin: $25-15=10$ dollars. Margin rate: $10/25=\mathbf{40\%}$. Markup rate: $10/15\approx\mathbf{66.7\%}$. The two are linked by:

$$\text{margin rate}=\frac{\text{markup rate}}{1+\text{markup rate}}\qquad\Longleftrightarrow\qquad\text{markup rate}=\frac{\text{margin rate}}{1-\text{margin rate}}.$$

> ⚠️ **The markup mistake.** You want a margin rate of 40% on a product bought for \$15 before tax. Applying "+40%" to the cost gives a price before tax of $15\times1.4=21$ dollars, hence a margin rate of only $6/21\approx28.6\%$. The right price before tax is $15/(1-0.40)=25$ dollars. **Always specify** which rate you are quoting: depending on the company and the country, "margin" and "markup" are used for one another.

On the shop's data, let us compute the margin rate for 2025, by category (revenue before tax = amount / 1.2; cost = quantity × purchase cost before tax).

```python
ln25 = lines.merge(orders[["order_id", "order_date"]], on="order_id").query("order_date >= '2025-01-01'")
products = pd.read_csv("data/products.csv")
ln25 = ln25.merge(products[["product_id", "category", "purchase_cost"]], on="product_id")
ln25["revenue_bt"] = ln25["amount"] / 1.2                         # before tax
ln25["cost"] = ln25["quantity"] * ln25["purchase_cost"]
cat = ln25.groupby("category")[["revenue_bt", "cost"]].sum()
cat["margin_rate_%"] = ((cat["revenue_bt"] - cat["cost"]) / cat["revenue_bt"] * 100).round(1)
print(cat["margin_rate_%"].to_dict())
print("overall:", round((cat["revenue_bt"].sum() - cat["cost"].sum()) / cat["revenue_bt"].sum() * 100, 1), "%")
```
<!--output-->
```text
{'Bath': 35.1, 'Cookware': 37.3, 'Décor': 39.7, 'Garden': 38.3, 'Home': 37.9, 'Stationery': 36.9}
overall: 38.0 %
```

```python hide
cat_ = cat
NUM("margin_all", (cat_["revenue_bt"].sum() - cat_["cost"].sum()) / cat_["revenue_bt"].sum() * 100)
NUM("margin_simple", cat_["margin_rate_%"].mean())
NUM("margin_min", cat_["margin_rate_%"].min()); NUM("margin_max", cat_["margin_rate_%"].max())
NUM("margin_min_cat", cat_["margin_rate_%"].idxmin()); NUM("margin_max_cat", cat_["margin_rate_%"].idxmax())
NUM("markup_all", (cat_["revenue_bt"].sum() - cat_["cost"].sum()) / cat_["cost"].sum() * 100)
NUM("revenue_bt25", cat_["revenue_bt"].sum())
assert abs(30 / 1.2 - 25) < 1e-12 and abs((25 - 15) / 25 - 0.4) < 1e-12 and abs((25 - 15) / 15 - 2 / 3) < 1e-12 and abs(0.4 / 0.6 - 2 / 3) < 1e-12
assert abs(15 / (1 - 0.4) - 25) < 1e-12 and abs((21 - 15) / 21 - 0.2857) < 1e-4
```
<!--output-->
```text
NUM margin_all 37.95547118394818
NUM margin_simple 37.53333333333334
NUM margin_min 35.1
NUM margin_max 39.7
NUM margin_min_cat Bath
NUM margin_max_cat Décor
NUM markup_all 61.17456592583316
NUM revenue_bt25 1103969.7666666666
```

Margin rates go from **35.1%** (`Bath`) to **39.7%** (`Décor`); the **overall** rate is **38.0%** (that is, a markup rate of 61%), on revenue before tax of \$1,103,970. The **simple** average of the category rates (37.5%) does not match the overall rate: once again, it is an average of ratios, which must be weighted by revenue. (This margin is "gross": it ignores refunded returns, shipping, staff, and rent.)

### 1.5.5 Rounding: where and when

Rounding seems harmless, until a total does not add up. There are two difficulties.

**The sum of the rounded values is not the rounded sum.** Take an order of three items at \$1.04 before tax each. If we compute the sales tax line by line, each line gives $1.04\times0.20=0.208$ dollars, rounded to **\$0.21**, or **\$0.63** in total; if we compute it on the total, $3.12\times0.20=0.624$, rounded to **\$0.62**. A one-cent gap. Over many different lines, the gaps largely cancel out; but when the rounding always goes the same way (one very common price, for example), they can reach **thousands of dollars** over a few million lines. The rule: **round as late as possible** (when displaying), keep the decimals in the calculations, and when an accounting rule requires rounding line by line, **write it in the documentation**.

**Tools do not all round the same way.** Excel rounds ties (a 5 exactly) **away from zero** (2.5 → 3; −2.5 → −3). Python (the `round` function) and pandas round ties **to the nearest even digit** (2.5 → 2; 3.5 → 4), and on top of that comes the binary representation of decimal numbers (2.675 cannot be represented exactly). Let us compare, with formulas checked by LibreOffice Calc:

```python hide
import tempfile, os, shutil
tmp = tempfile.mkdtemp(prefix="ch01_rnd_", dir=os.environ.get("TMPDIR"))
cases = [("2.5 to 0 decimals", "=ROUND(2.5,0)", round(2.5, 0)), ("3.5 to 0 decimals", "=ROUND(3.5,0)", round(3.5, 0)),
         ("−2.5 to 0 decimals", "=ROUND(-2.5,0)", round(-2.5, 0)), ("0.125 to 2 decimals", "=ROUND(0.125,2)", round(0.125, 2)),
         ("2.675 to 2 decimals", "=ROUND(2.675,2)", round(2.675, 2))]
rows_a = [[c[1]] for c in cases] + [[None]] * 3 + [[1.04], [1.04], [1.04], ["=SUMPRODUCT(ROUND(A9:A11*0.2,2))"], ["=ROUND(SUM(A9:A11)*0.2,2)"]]
fx = X.workbook(os.path.join(tmp, "rounding.xlsx"), {"Sheet1": rows_a})
va = X.values(X.recalculate(fx, tmp))
res = [va[i][0] for i in range(5)]
tax_line, tax_total = va[11][0], va[12][0]
NUM("xl_25", res[0]); NUM("xl_35", res[1]); NUM("xl_m25", res[2]); NUM("xl_0125", res[3]); NUM("xl_2675", res[4])
NUM("py_25", cases[0][2]); NUM("py_35", cases[1][2]); NUM("py_m25", cases[2][2]); NUM("py_0125", cases[3][2]); NUM("py_2675", cases[4][2])
NUM("tax_line", tax_line); NUM("tax_total", tax_total)
assert res[:3] == [3, 4, -3] and abs(tax_line - 0.63) < 1e-9 and abs(tax_total - 0.62) < 1e-9
assert [cases[i][2] for i in range(3)] == [2, 4, -2]
NUM("form_line", X.show("=SUMPRODUCT(ROUND(A9:A11*0.2,2))")); NUM("form_total", X.show("=ROUND(SUM(A9:A11)*0.2,2)"))
NUM("f_25", X.show("=ROUND(2.5,0)")); NUM("f_0125", X.show("=ROUND(0.125,2)"))
shutil.rmtree(tmp, ignore_errors=True)
```
<!--output-->
```text
NUM xl_25 3
NUM xl_35 4
NUM xl_m25 -3
NUM xl_0125 0.13
NUM xl_2675 2.68
NUM py_25 2.0
NUM py_35 4.0
NUM py_m25 -2.0
NUM py_0125 0.12
NUM py_2675 2.67
NUM tax_line 0.63
NUM tax_total 0.62
NUM form_line =SUMPRODUCT(ROUND(A9:A11*0.2,2))
NUM form_total =ROUND(SUM(A9:A11)*0.2,2)
NUM f_25 =ROUND(2.5,0)
NUM f_0125 =ROUND(0.125,2)
```

| Case | Excel (`ROUND`) | Python (`round`) |
|---|---:|---:|
| 2.5 to 0 decimals | 3 | 2 |
| 3.5 to 0 decimals | 4 | 4 |
| −2.5 to 0 decimals | −3 | −2 |
| 0.125 to 2 decimals | 0.13 | 0.12 |
| 2.675 to 2 decimals | 2.68 | 2.67 |

On the "0.125 to 2 decimals" row, Excel returns 0.13 ("commercial" rounding, away from zero); Python returns 0.12 because 0.125 can be represented exactly in binary and the tie is broken **to even**. For 2.675, Excel returns 2.68 (it reasons on the decimal number as you typed it) and Python 2.67 (the binary value actually stored is slightly below 2.675). The sales tax computed line by line or on the total can also be checked with formulas: `=SUMPRODUCT(ROUND(A9:A11*0.2,2))` gives **0.63** and `=ROUND(SUM(A9:A11)*0.2,2)` gives **0.62**.

> ⚠️ **Two tools, two roundings.** When an Excel total and a Python total differ by a cent, look for **the rounding rule** before you look for an error in the data. In a financial report, the rule (away from zero, to even, by line, on the total) is part of the method.

> ✅ **Key takeaways.** (1) Tell **percentage points** from **percent**, and a **share** from a **change**; recover a base by **dividing**. (2) Changes **multiply**; the CAGR is the $n$-th root of the final-to-initial ratio, minus 1; compare with the **same month** of last year. (3) To rebuild a total, **weight**; revenue = units × average revenue per unit, and growth breaks down into volume and price-mix. (4) Margin (on the price) and markup (on the cost) are not interchangeable: say which one you are quoting; go back to amounts before tax before talking about profitability. (5) Round as late as possible and write down the rule.

> 📒 **Practice.** Workbook, chapter 1: application 1.8, exercises 1.13 and 1.14.
