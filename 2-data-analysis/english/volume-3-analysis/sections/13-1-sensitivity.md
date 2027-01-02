## 13.1 Sensitivity analysis

This section answers the first half of the owner's question: **what really matters?** We build a model of annual operating income, **calibrate** it on 2025, **check** that it reproduces the accounts, then move the parameters one by one to see which ones shift the result.

### 13.1.1 A model small enough to be understood

A model that is useful for a decision fits on one page. The shop's model follows the chain the owner has in mind:

$$\underbrace{\text{sessions}\times\text{conversion}}_{\text{website orders}}\;\longrightarrow\;\text{orders}\times\text{order value}=\text{revenue}\;\longrightarrow\;\text{margin}\;\longrightarrow\;\text{income}$$

Each link depends on parameters we can **name**:

- **traffic** (number of sessions) and **conversion** (share of sessions that end in an order) for the website, **footfall** for the physical shop;
- the **order size** (number of items per order) and the selling **price**;
- the **purchase cost** of the products, which sets the margin per item;
- the **costs**: fixed (rent, base staff, depreciation), proportional to revenue (part of the staff costs, bank fees), proportional to the number of parcels (delivery), and **marketing**;
- the **returns**, that is, the refunds.

Two parameters need an explanation. The first is the **cost of a paid session**: advertising pays for visits, and a visit costs about \$2; if the cost goes up with a constant budget, we buy fewer visits. The second is the **price elasticity** of demand: if we raise the price by 1%, by what percentage do orders fall? The data do not tell us (the price changed only once, in January 2025, at the same time as many other things); we will set it to **1.2** by default and vary it: it is an **assumption**, and the chapter treats it as one.

> 💡 **Intuition.** A model of this kind is not an equation of the shop, it is a way of **putting what we know in order**: which quantities multiply, which add up, which are fixed. Even when it is wrong, it forces us to write the assumptions down, and those are what we will discuss with the owner.

### 13.1.2 Calibrate, then check

We **calibrate** by estimating each baseline parameter from the 2025 data: sessions and conversions come from the website's log, order values from the order lines, the average purchase cost of an item from the purchases divided by the items sold. For the costs that are not constants, we fit a regression on the 36 months of accounts: staff cost a fixed amount per month plus a share of revenue. The code takes two lines; the details are in the script `build/tools_ch13.py` and in application 13.1 of the workbook.

```python
b = O.calibrate(T)                          # baseline parameters, estimated on 2025
d = O.income(b, detail=True)                # the model, with no change at all: the situation of 2025
```

```python hide-code
c = pd.DataFrame({"Parameter": ["Website sessions", "Conversion (paid sessions)", "Conversion (other sessions)", "Average website order value (with tax)", "Orders in the physical shop", "Items per order",
                                "Average purchase cost of an item (before tax)", "Staff: fixed part per year", "Staff: variable part (of revenue before tax)", "Delivery cost of a parcel", "Cost of a paid session", "Refunds (share of revenue with tax)"],
                  "2025 value": [f"{b['sessions_paid'] + b['sessions_other']:,.0f}", f"{b['conv_paid'] * 100:.2f}%", f"{b['conv_other'] * 100:.2f}%", f"${b['order_web']:.2f}",
                                 f"{b['n_shop']:,.0f}", f"{b['items_per_order']:.2f}", f"${b['unit_cost']:.2f}", f"${b['staff_fixed']:,.0f}", f"{b['staff_var'] * 100:.2f}%", f"${b['cost_per_parcel']:.2f}",
                                 f"${b['cost_per_paid_session']:.2f}", f"{b['refund_share'] * 100:.2f}%"]})
print(c.to_string(index=False))
```
<!--output-->
```text
                                    Parameter 2025 value
                             Website sessions    127,022
                   Conversion (paid sessions)      2.62%
                  Conversion (other sessions)      5.55%
       Average website order value (with tax)    $101.63
                  Orders in the physical shop      5,442
                              Items per order       2.77
Average purchase cost of an item (before tax)     $19.13
                   Staff: fixed part per year    $92,604
 Staff: variable part (of revenue before tax)      4.39%
                    Delivery cost of a parcel      $4.20
                       Cost of a paid session      $1.97
          Refunds (share of revenue with tax)      6.38%
```

A calibrated model **is not** a checked model. Checking means asking it to **reproduce a known figure that it was not given directly**: here, the operating income in the 2025 accounts. If the model cannot find it, something has been left out.

```python hide-code
gap = d["income_before_returns"] - b["accounts_income"]
stock = T["accounts"].loc[T["accounts"]["month"].str.startswith("2025"), "stock_change"].sum()
print(f"operating income in the 2025 accounts : {b['accounts_income']:>9,.0f} dollars")
print(f"operating income of the model         : {d['income_before_returns']:>9,.0f} dollars (before returns)")
print(f"gap                                   : {gap:>9,.0f} dollars ({gap / b['accounts_income'] * 100:.1f}%)")
print(f"stock change ignored by the model     : {stock:>9,.0f} dollars")
```
<!--output-->
```text
operating income in the 2025 accounts :    39,879 dollars
operating income of the model         :    41,769 dollars (before returns)
gap                                   :     1,890 dollars (4.7%)
stock change ignored by the model     :    -1,888 dollars
```

The model finds the operating income of the accounts to within **4.7%**, or \$1,890. There is nothing mysterious about the gap: to within \$2, it equals the **stock change** of the year (−\$1,888), which the model deliberately ignores. An explained gap is the best evidence of a sound calibration; an unexplained gap of the same size would have been a warning sign. Do not ask more of this check than it can give: since the costs come from the same accounts, it shows that the model **forgets no item** of 2025, not that it can predict another year.

One important point remains, which the check revealed in passing. The simulated income statement records **gross sales**: it does not deduct the **refunds** on returns. The model adds them: the refunds of 2025 amount to 6.38% of revenue with tax, and each dollar refunded costs the shop its lost margin, plus the purchase cost of the items that cannot be put back on sale (we assume that **85%** of the returned items can be sold again: another assumption).

```python hide-code
print(f"operating income before returns: {d['income_before_returns']:>9,.0f} dollars")
print(f"net cost of returns            : {d['returns_cost']:>9,.0f} dollars")
print(f"operating income after returns : {d['income']:>9,.0f} dollars")
```
<!--output-->
```text
operating income before returns:    41,769 dollars
net cost of returns            :    33,268 dollars
operating income after returns :     8,501 dollars
```

> ⚠️ **Pitfall.** Ignoring returns would suggest an operating income of **\$41,769** instead of **\$8,501**. A model that forgets a cost item is not off by a few percent: it changes the conclusion. That is why the **operating income after returns** (\$8,501) is the reference figure for the rest of the chapter, and why we **check** before varying anything.

### 13.1.3 One parameter at a time: the tornado chart

The method could not be simpler: start from the baseline, **vary a single parameter** downward then upward, note the effect on operating income, and start again for each parameter. Then rank the parameters by decreasing **amplitude**: the resulting chart is called a **tornado** (it looks like a tornado seen from the side, wide at the top, narrow at the bottom).

```python
ranges = O.UNIFORM_RANGES                   # ±10% traffic, ±5% price, ±2 points of returns...
tor, ref = O.tornado(b, ranges)             # effect of each parameter on operating income, in $
```

```python hide
fig, ax = plt.subplots(figsize=(7.4, 4.2))
ax.set_axisbelow(True)
t = tor.iloc[::-1]
y = np.arange(len(t))
ax.barh(y, t["high_effect"], color=AQUA, height=0.62, label="parameter up")
ax.barh(y, t["low_effect"], color=ORANGE, height=0.62, label="parameter down")
ax.set_yticks(y)
ax.set_yticklabels([f"{l} (±{w:g} pt)" if k == "returns_pts" else f"{l} (±{w * 100:g}%)" for l, w, k in zip(t["label"], t["range"], t["parameter"])], fontsize=8.5)
ax.axvline(0, color=INK2, lw=0.8)
ax.xaxis.set_major_formatter(lambda v, p: f"{v:,.0f}".replace("-", "−"))
ax.set_xlabel("Change in operating income ($)")
ax.set_title("Tornado: effect of each parameter on its own, around 2025", loc="left")
ax.grid(axis="y", visible=False)
ax.legend(loc="lower right", fontsize=8)
save(fig, "ch13-tornado.png")
```
<!--output-->
```text
figure: ch13-tornado.png
```

![Tornado chart of the shop's operating income: effect of each parameter, varied on its own downward or upward, around the situation of 2025. The parameters are ranked by amplitude. The ranges (±10%, ±5%...) are choices, not measurements.](figures/ch13-tornado.png)

```python hide-code
t = tor.copy()
t["Low effect ($)"] = t["low_effect"].round(0).astype(int); t["High effect ($)"] = t["high_effect"].round(0).astype(int)
t["Range"] = [f"±{w:g} points" if k == "returns_pts" else f"±{w * 100:g}%" for k, w in zip(t["parameter"], t["range"])]
print(t[["label", "Range", "Low effect ($)", "High effect ($)"]].rename(columns={"label": "Parameter"}).to_string(index=False))
```
<!--output-->
```text
                        Parameter     Range  Low effect ($)  High effect ($)
                    Selling price       ±5%          -33176            29260
        Purchase cost of products       ±5%           32391           -32391
                  Items per order       ±5%          -15868            15868
    Footfall in the physical shop      ±10%          -13639            13639
       Website traffic (sessions)      ±10%          -12038            12038
          Website conversion rate      ±10%          -12038            12038
             Return rate (points) ±2 points           10435           -10435
Fixed costs (rent, base staff...)       ±5%           10210           -10210
         Delivery cost per parcel      ±20%            6304            -6304
           Cost of a paid session      ±20%            4278            -2852
```

One warning about units first: except for returns, every percentage is **relative**. "±10% on conversion" means that the overall rate goes from 4.8% to 5.3% (or 4.3%), not that it gains 10 percentage points.

Three readings. **Price and purchase cost dominate**: ±5% on either one shifts operating income by about \$30,000, far more than operating income itself (\$8,501). **Traffic and conversion weigh exactly the same**: website orders are their product, so +10% of one is worth +10% of the other. **The cost of advertising matters very little with a constant budget**, which is surprising: when a session costs 20% more, we buy 17% fewer of them, but these paid sessions convert poorly (2.6% against 5.5% for the others), so the loss of orders is modest. This last result depends entirely on that lower conversion: a surprising result is something to verify in the data, not to take on trust.

> ✅ **Key takeaways.** A tornado chart ranks the parameters **for given ranges**. It does not say which one *will* vary the most, only which one *would have* the largest effect if it were varied by that amount.

### 13.1.4 What is 1% worth? Elasticities and thresholds

The tornado compares arbitrary ranges. To compare the parameters **on equal terms**, we compute the effect of a **1%** change (or of one point of returns) in each, in dollars: this is the local sensitivity, which you can give the owner in one sentence.

```python hide-code
one = {"price": R(price=0.01) - base, "purchase_cost": R(purchase_cost=0.01) - base, "order_size": R(order_size=0.01) - base, "footfall": R(footfall=0.01) - base, "traffic": R(traffic=0.01) - base,
       "conv": R(conv=0.01) - base, "fixed": R(fixed=0.01) - base, "delivery": R(delivery=0.01) - base, "ad_cost": R(ad_cost=0.01) - base, "returns_pts": R(returns_pts=1.0) - base}
u = pd.DataFrame({"Parameter": [O.LABELS[k] for k in one], "Effect of +1% (or +1 point) on income, in $": [f"{v:+,.0f}" for v in one.values()]})
print(u.to_string(index=False))
```
<!--output-->
```text
                        Parameter Effect of +1% (or +1 point) on income, in $
                    Selling price                                      +6,145
        Purchase cost of products                                      -6,478
                  Items per order                                      +3,174
    Footfall in the physical shop                                      +1,364
       Website traffic (sessions)                                      +1,204
          Website conversion rate                                      +1,204
Fixed costs (rent, base staff...)                                      -2,042
         Delivery cost per parcel                                        -315
           Cost of a paid session                                        -169
             Return rate (points)                                      -5,218
```

```python hide
print("NUM price_1pct_no_volume_loss", round(R(price=0.01, elasticity=0) - base))
```
<!--output-->
```text
NUM price_1pct_no_volume_loss 9652
```

We read: **1% more on purchase costs takes away \$6,478; 1% more on prices brings in \$6,145**. The two effects look almost symmetrical, but this is a coincidence due to the elasticity chosen: with no loss of orders, 1% on prices would bring in \$9,652; the 1.2% of orders lost cancel more than a third of the gain. **One more point of returns costs \$5,218**, almost as much as 1% of purchase cost: this is not a detail of after-sales service, it is a line of the income statement. By contrast, 1% of traffic or conversion is worth only \$1,204, and 1% of delivery cost \$315.

There is one parameter that the data cannot bracket: the price **elasticity** of demand. The owner's question (cutting prices by 5%) depends entirely on it. So we treat it through a **threshold**: from what elasticity would the price cut stop hurting operating income?

```python
# same income as today
threshold_elasticity = brentq(lambda e: R(price=-0.05, elasticity=e) - base, 0.1, 15)
```

```python hide
es = np.linspace(0.2, 5.0, 60)
fig, ax = plt.subplots(figsize=(6.4, 3.4))
ax.plot(es, [R(price=-0.05, elasticity=e) / 1000 for e in es], color=BLUE, label="5% price cut")
ax.axhline(base / 1000, color=MUTED, lw=1.2, ls="--")
ax.text(0.25, base / 1000 + 2, "income without a price cut", fontsize=8, color=MUTED)
ax.axvline(threshold_elasticity, color=RED, lw=1.0)
ax.text(threshold_elasticity + 0.08, -22, f"threshold: {threshold_elasticity:.1f}", color=RED, fontsize=8.5)
ax.set_xlabel("Price elasticity of demand (assumption)")
ax.set_ylabel("Operating income ($ thousand)")
ax.set_title("A 5% price cut pays off only if demand is very elastic", loc="left")
ax.legend(loc="upper left", fontsize=8)
save(fig, "ch13-elasticity-threshold.png")
```
<!--output-->
```text
figure: ch13-elasticity-threshold.png
```

![Operating income as a function of the elasticity of demand, for a 5% price cut. The dashed line is the income without a cut. The threshold (in red) is the elasticity from which the cut stops hurting operating income.](figures/ch13-elasticity-threshold.png)

```python hide-code
print(f"threshold elasticity: {threshold_elasticity:.2f}")
for e in (0.6, 1.2, 1.8, 3.0):
    print(f"elasticity {e:.1f}: effect of the 5% cut = {R(price=-0.05, elasticity=e) - base:>+9,.0f} dollars")
```
<!--output-->
```text
threshold elasticity: 3.61
elasticity 0.6: effect of the 5% cut =   -40,834 dollars
elasticity 1.2: effect of the 5% cut =   -33,176 dollars
elasticity 1.8: effect of the 5% cut =   -25,279 dollars
elasticity 3.0: effect of the 5% cut =    -8,737 dollars
```

**Each 1% price cut would have to bring in more than 3.6% extra orders** for the cut to stop damaging operating income. In retail, elasticities of this size exist for heavily compared, traffic-building products; for decorative items that are rarely bought by comparison, a value around 1 seems more plausible (a judgment, not a measurement). The conclusion is not "do not cut your prices": it is "**the cut is justified only if you have good reasons to believe in an elasticity above 3.6**". We have turned a disagreement of opinions into a value that can be tested (for example with an A/B test on a few products, chapter 2).

### 13.1.5 Two parameters at a time

One parameter at a time does not show **interactions**: a price cut and a rise in volume offset each other, and it is their **combination** that counts. The cross table is the tool for this: one parameter in rows, another in columns, operating income in the cells. Here we separate the two effects: we set the elasticity to zero (the price does not change the volume by itself) and vary the **volume** independently, to read "what rise in volume would offset what price cut".

```python hide-code
volumes = [-0.10, -0.05, 0.0, 0.05, 0.10]
prices = [-0.10, -0.05, 0.0, 0.05, 0.10]
tab = pd.DataFrame([[R(price=p, elasticity=0, volume=v) / 1000 for v in volumes] for p in prices], index=[f"price {p * 100:+.0f}%" for p in prices], columns=[f"volume {v * 100:+.0f}%" for v in volumes])
print(tab.round(0).astype(int).to_string())
offset_volume = brentq(lambda v: R(price=-0.05, elasticity=0, volume=v) - base, 0, 0.6)
```
<!--output-->
```text
            volume -10%  volume -5%  volume +0%  volume +5%  volume +10%
price -10%         -107         -97         -88         -79          -69
price -5%           -64         -52         -40         -28          -16
price +0%           -20          -6           9          23           37
price +5%            23          40          57          73           90
price +10%           67          86         105         124          143
```

*Operating income in thousands of dollars; the central cell (price +0%, volume +0%) is the current situation, about \$9 thousand once rounded.*

The table reads like a map. The **central column** (volume unchanged) is the pure effect of the price: −5% on prices costs more than \$48,000 if volume does not move (operating income goes from \$8,501 to −\$39,758). Moving along the "price −5%" row to the right, we see that even **+10% in volume** leaves an income of about −\$16,000: the extra volume that would exactly restore the current income is **20.3%**. No reasonable combination of a 5% price cut and a rise in volume makes it profitable; it is the same story as the elasticity, told differently (+20.3% in volume for −5% on prices is exactly the threshold elasticity of 3.6: the two calculations say the same thing).

### 13.1.6 Three pitfalls of sensitivity analysis

> ⚠️ **Pitfall 1: arbitrary ranges.** The tornado above gives the same range (±10%) to traffic and conversion, and ±5% to price and purchase cost: these are the analyst's choices. If we take more **realistic** ranges, drawn from the observed variability when we have it and otherwise from declared assumptions (section 13.2.2), the ranking changes.

```python hide-code
tor_r, _ = O.tornado(b, O.REALISTIC_RANGES)
t2 = tor_r.copy()
t2["Range"] = [f"±{w:g} points" if k == "returns_pts" else f"±{w * 100:g}%" for k, w in zip(t2["parameter"], t2["range"])]
t2["Amplitude ($)"] = t2["amplitude"].round(0).astype(int)
print(t2[["label", "Range", "Amplitude ($)"]].rename(columns={"label": "Parameter"}).to_string(index=False))
```
<!--output-->
```text
                        Parameter       Range  Amplitude ($)
                    Selling price         ±5%          33176
        Purchase cost of products         ±3%          19435
       Website traffic (sessions)         ±6%           7223
                  Items per order       ±2.1%           6665
    Footfall in the physical shop         ±4%           5456
          Website conversion rate       ±4.4%           5297
             Return rate (points) ±0.4 points           2087
Fixed costs (rent, base staff...)         ±1%           2042
           Cost of a paid session        ±10%           1901
         Delivery cost per parcel         ±5%           1576
```

With these realistic ranges, the **purchase cost** (±3%) comes far ahead of traffic, conversion, and order size, and the costs of advertising, delivery, and the fixed costs become almost negligible. Price stays at the top, but it is a **decision** (the owner chooses the price), not an uncertainty. The moral: **always ask where the range comes from**. A tornado with uniform ranges ranks *potential* importance; a tornado with realistic ranges ranks **risk**.

> ⚠️ **Pitfall 2: assuming linearity.** "+1% on prices is worth \$X" is a local slope. For large changes, the response is not proportional: −5% on prices costs \$33,176, but +5% brings in only \$29,260, because a cut applies to orders that have become more numerous, whereas an increase benefits only from the orders that remain. The slope changes with the level.

> ⚠️ **Pitfall 3: parameters that are not independent.** The tornado varies them **separately**, whereas in reality they move together: a rise in paid traffic often dilutes conversion, a rise in prices often comes with a rise in costs. Ignoring these links can underestimate or overestimate the risk. Section 13.2 handles them with simulation.

> ✅ **Key takeaways.** (1) A model is **calibrated**, then **checked** against a figure it was not given: the gap must be **explained**. (2) The tornado ranks the parameters for given ranges; **the ranges decide the ranking**. (3) Never compare parameters without saying how much each one varies; express the effect in dollars for 1% (or one point). (4) A parameter that the data do not give (the elasticity) is handled through a **threshold**, not through a value you assert.

> 📒 **Practice.** Workbook, chapter 13: applications 13.1 and 13.2, exercises 13.1 to 13.4.
