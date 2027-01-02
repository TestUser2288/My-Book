## 11.2 Inventory: turnover, stockouts, reorder point

This section deals with what the shop controls most directly: how much it keeps in stock and when it orders. It first measures **turnover** and **days of cover**, then **stockouts** and their cost, establishes the **reorder point** rule with its **safety stock**, **replays** the year under another rule to put figures on the trade-off between service and money tied up, and ends with the **economic order quantity**, whose limits it also shows.

### 11.2.1 Turnover and days of cover

Inventory has two faces. For the manager, it is money tied up; for the customer, it is the guarantee of finding the product. Two metrics connect them. **Days of cover** is the number of days of sales the stock can cover:

$$\text{days of cover}=\frac{\text{average stock}}{\text{average demand per day}}.$$

**Turnover** is its annualized inverse, that is, how many times a year the stock "renews itself":

$$\text{turnover}=\frac{\text{annual sales}}{\text{average stock}}\approx\frac{365}{\text{days of cover}}.$$

An example by hand: a product sells 1.5 units a day and the shop keeps 24 on average. Cover is 24 / 1.5 = 16 days, and turnover is 365 / 16 ≈ 22.8 times a year. The shorter the cover, the less money is tied up, but the more exposed you are to a stockout.

The file `daily_stock.csv` gives, for twenty products that sell well, the closing stock and the demand of each day of 2025.

```python
by_product = stk.groupby("product_id").agg(
    demand_d=("demand", "mean"), avg_stock=("closing_stock", "mean"), stockout=("stockout", "mean"))
by_product["cover_d"] = by_product["avg_stock"] / by_product["demand_d"]
by_product["turnover"] = 365 / by_product["cover_d"]
print(by_product.round(2).head(4))
```
<!--output-->
```text
            demand_d  avg_stock  stockout  cover_d  turnover
product_id                                                  
1               1.63      25.86      0.08    15.84     23.04
2               1.41      22.87      0.05    16.21     22.52
3               1.55      24.70      0.08    15.96     22.88
4               1.31      22.34      0.05    17.09     21.35
```

```python hide
NUM("dem_mean", by_product["demand_d"].mean(), 2)
NUM("cover_mean", by_product["cover_d"].mean(), 1); NUM("cover_min", by_product["cover_d"].min(), 1); NUM("cover_max", by_product["cover_d"].max(), 1)
NUM("turn_mean", by_product["turnover"].mean(), 1)
NUM("cover_overall", stk["closing_stock"].sum() / stk["demand"].sum(), 1)
```
<!--output-->
```text
NUM dem_mean 1.54
NUM cover_mean 16.1
NUM cover_min 15.1
NUM cover_max 17.3
NUM turn_mean 22.7
NUM cover_overall 16.1
```

Over these twenty products, average demand is 1.54 units per day and per product. Cover ranges from 15.1 to 17.3 days, with a mean of **16.1 days** (a turnover of about 22.7 times a year). Computed on all units together (total stock divided by total demand), cover is also 16.1 days.

> ⚠️ **Pitfall.** This turnover is that of twenty **flagship products**, much higher than that of the full range, where some products sit for a long time. Do not compare it with an industry average turnover (see section 8.2 on benchmarking) without comparing identical scopes.

### 11.2.2 Stockouts

A **stockout** is a day when demand could not be fully served. The file marks it with a flag; the mean of that flag is the **stockout rate** (the share of product-days with a stockout: one product on one day counts as one product-day).

```python hide
NUM("stockout_rate", stk["stockout"].mean() * 100, 1)
tr = stk.groupby("product_id")["stockout"].mean() * 100
NUM("out_min", tr.min(), 1); NUM("out_max", tr.max(), 1)
# episodes: runs of consecutive days with a stockout; cycles: periods between two arrivals of goods
ep = []
n_cycles_out = 0
for _, g in stk.sort_values("date").groupby("product_id"):
    r = g["stockout"].values
    d = np.diff(np.r_[0, r, 0])
    start, end = np.where(d == 1)[0], np.where(d == -1)[0]
    ep += list(end - start)
    arr = np.where(np.diff(g["closing_stock"].values) > 5)[0] + 1
    n_cycles_out += sum(int(c.any()) for c in np.split(r, arr))
ep = np.array(ep)
NUM("n_episodes", len(ep)); NUM("ep_length", ep.mean(), 1); NUM("share_ep_1d", (ep == 1).mean() * 100, 0); NUM("ep_max", ep.max())
NUM("days_out", int(stk["stockout"].sum())); NUM("n_cycles_out", n_cycles_out)
```
<!--output-->
```text
NUM stockout_rate 7.4
NUM out_min 4.7
NUM out_max 10.4
NUM n_episodes 186
NUM ep_length 2.9
NUM share_ep_1d 38
NUM ep_max 15
NUM days_out 537
NUM n_cycles_out 120
```

**7.4% of product-days have a stockout**, from 4.7% to 10.4% depending on the product: the problem is not confined to one badly managed product, it is **general**. Stockouts come in **episodes**: 186 episodes over the year for 537 stockout days, or 2.9 days per episode on average (38% of episodes last only one day, the longest lasts 15 days). An episode is the sign that an order to a supplier arrived too late. Beware of the count, though: a day without any demand is never flagged, even when the shelf is empty, so a single empty shelf can be cut into several episodes. Counted by restocking cycle (from one arrival of goods to the next), the 186 episodes come from 120 cycles.

**How much does a stockout cost?** The file does not say how many units were **lost**: on a stockout day, we know that demand was not fully served, not by how much. We therefore bracket the loss between two bounds. At the least, **one unit** per stockout day; at the most, **the whole day's demand** (if the stock was already at zero in the morning). Each lost unit is valued at its **unit margin before tax** (selling price before tax minus purchase cost; the shop's prices include sales tax at our example rate of 20%, hence the division by 1.2).

```python
p = prod.set_index("product_id")
unit_margin = p["selling_price"] / 1.2 - p["purchase_cost"]
stk["unit_margin"] = stk["product_id"].map(unit_margin)
out_days = stk[stk["stockout"] == 1]
low_bound = (out_days["unit_margin"] * 1).sum()
high_bound = (out_days["unit_margin"] * out_days["demand"]).sum()
print(round(low_bound), round(high_bound))
```
<!--output-->
```text
5723 17333
```

```python hide
NUM("unit_margin_mean", unit_margin.loc[stk["product_id"].unique()].mean(), 1)
NUM("loss_low", low_bound, 0); NUM("loss_high", high_bound, 0)
NUM("total_margin_20", (stk["demand"] * stk["unit_margin"]).sum(), 0)
NUM("loss_high_pct", high_bound / (stk["demand"] * stk["unit_margin"]).sum() * 100, 1)
fig, ax = plt.subplots(figsize=(6.6, 3.3))
o = tr.sort_values()
ax.bar(range(len(o)), o.values, color=BLUE)
ax.axhline(5, color=ORANGE, lw=1.2, ls="--", label="5% target"); ax.legend(frameon=False, loc="upper left")
ax.set_xticks(range(len(o))); ax.set_xticklabels([f"P{p}" for p in o.index], rotation=90, fontsize=7)
ax.set_ylabel("Days with a stockout (%)"); ax.set_title("No product is spared by stockouts", loc="left")
fig.savefig("figures/ch11-stockouts.png", dpi=200, bbox_inches="tight"); plt.close(fig)
```
<!--output-->
```text
NUM unit_margin_mean 10.4
NUM loss_low 5,723
NUM loss_high 17,333
NUM total_margin_20 115,874
NUM loss_high_pct 15.0
```

The average unit margin of these products is \$10.4 before tax. The margin lost to stockouts therefore lies between **\$5,723** and **\$17,333** for 2025, or at most 15.0% of the margin these twenty products would have brought in if all the demand had been served (\$115,874). The range is wide, and that is normal: **it says honestly what the file does not know**. We do not give the owner a single "precise" figure that would hide this gap in measurement; instead, we suggest **measuring** lost sales (for example, by recording unserved demand at the checkout and on the website).

![Share of days with a stockout by product: almost all exceed the 5% target set for the illustration.](figures/ch11-stockouts.png)

> 📒 **Practice.** Workbook, chapter 11: application 11.4, exercise 11.6.

### 11.2.3 The reorder point and the safety stock

Why the stockouts? To understand, we must look at the **rule** that triggers orders. Many small retailers use a **reorder point**: as soon as the stock falls to level $R$, they order a quantity $Q$. What remains is to choose $R$. The right reasoning is this: between the moment you order and the moment the goods arrive, customers keep buying. The reorder point must therefore cover **demand during the lead time** (the time between the order and its arrival), plus a cushion for the unexpected, the **safety stock**:

$$R=\underbrace{\bar d\,\bar L}_{\text{expected demand during the lead time}}+\underbrace{z\,\sigma_{DL}}_{\text{safety stock}},$$

$$\sigma_{DL}=\sqrt{\bar L\,\sigma_d^{2}+\bar d^{2}\,\sigma_L^{2}}.$$

Here $\bar d$ and $\sigma_d$ are the mean and standard deviation of **daily** demand, $\bar L$ and $\sigma_L$ the mean and standard deviation of the **lead time** (in days), and $z$ the coefficient of the desired service level (1.645 for 95% of restocking cycles without a stockout). The term under the root adds two sources of uncertainty: demand, which varies from one day to the next during the $L$ days, and the lead time itself, which also varies and lengthens or shortens the whole period to be covered.

> 📐 **Where does the formula come from?** During a lead time of $L$ days, total demand is the sum of $L$ independent daily demands with variance $\sigma_d^2$: its variance is $L\,\sigma_d^2$ if $L$ is known. If $L$ is itself random, the law of total variance adds the term $\bar d^{\,2}\sigma_L^{2}$ (the variance of the lead time, multiplied by the square of mean demand). If this demand during the lead time is roughly normal, its quantile for the chosen service level lies $z$ standard deviations above its mean: that quantile is the reorder point, and the distance $z\,\sigma_{DL}$ is the safety stock.

An example by hand: $\bar d=1.5$, $\sigma_d=1.7$, $\bar L=11$ days, $\sigma_L=3.7$ days. Expected demand during the lead time is $1.5\times 11=16.5$ units. The standard deviation is $\sqrt{11\times 1.7^2+1.5^2\times 3.7^2}=\sqrt{31.8+30.8}\approx 7.9$. For 95% service, the safety stock is $1.645\times 7.9\approx 13$, and $R\approx 30$ units. **The variability of the lead time weighs as much as that of demand**: this is why an unreliable supplier (section 11.3) is expensive in stock.

These quantities still have to be estimated. Demand can be read in the file. The restocking lead time is not in `daily_stock.csv`, but we can **reconstruct** it: an arrival of goods shows up as a sudden rise in stock, and the order was triggered on the day the stock crossed the reorder point. The number of days between the two is the observed lead time.

```python
lead_times = O.reconstructed_lead_times(stk)
dstats = stk.groupby("product_id")["demand"].agg(["mean", "std"])
d_mean, d_std = dstats["mean"].mean(), dstats["std"].mean()
L_mean, L_std = lead_times.mean(), lead_times.std(ddof=1)
print(len(lead_times), round(L_mean, 1), round(L_std, 1), round(d_mean, 2), round(d_std, 2))
```
<!--output-->
```text
186 11.1 3.7 1.54 1.68
```

```python hide
NUM("n_lead_times", len(lead_times)); NUM("L_mean", L_mean, 1); NUM("L_std", L_std, 1); NUM("d_mean", d_mean, 2); NUM("d_std", d_std, 2)
vc = pd.Series(lead_times).value_counts().sort_index()
NUM("share_7_10_14", vc.reindex([7, 10, 14]).sum() / len(lead_times) * 100, 0)
NUM("share_L_over_9", (lead_times > 9).mean() * 100, 0)
NUM("L_max", lead_times.max())
fig, ax = plt.subplots(figsize=(6.6, 3.2))
ax.bar(vc.index, vc.values, color=BLUE)
ax.set_xticks(range(7, 24, 2)); ax.set_xlabel("Reconstructed restocking lead time (days)"); ax.set_ylabel("Restockings")
ax.set_title("Lead times of 7, 10, or 14 days, and a tail of late ones", loc="left")
fig.savefig("figures/ch11-restocking-times.png", dpi=200, bbox_inches="tight"); plt.close(fig)
```
<!--output-->
```text
NUM n_lead_times 186
NUM L_mean 11.1
NUM L_std 3.7
NUM d_mean 1.54
NUM d_std 1.68
NUM share_7_10_14 89
NUM share_L_over_9 71
NUM L_max 23
```

Over 186 reconstructed restockings (the same number as the episodes above, by pure coincidence), the mean lead time is **11.1 days** with a standard deviation of **3.7 days**: 89% of lead times are exactly 7, 10, or 14 days (the suppliers' usual times) and the rest form a **tail of late deliveries** reaching 23 days. Mean daily demand is 1.54 units, with a standard deviation of 1.68: larger than the mean, because some days sell nothing and others several units.

![Distribution of restocking lead times reconstructed from the rises in stock: three usual values and some late ones.](figures/ch11-restocking-times.png)

```python
z = 1.645
sigma_dl = np.sqrt(L_mean * dstats["std"] ** 2 + dstats["mean"] ** 2 * L_std ** 2)
rop_formula = np.ceil(dstats["mean"] * L_mean + z * sigma_dl)
rop_current = stk.groupby("product_id")["reorder_point"].first()
print(round(rop_current.mean(), 1), round(rop_formula.mean(), 1))
```
<!--output-->
```text
13.3 30.6
```

```python hide
NUM("rop_current", rop_current.mean(), 1); NUM("rop_formula", rop_formula.mean(), 1)
NUM("rop_current_days", (rop_current / dstats["mean"]).mean(), 1)
NUM("ss_formula", (z * sigma_dl).mean(), 1)
NUM("expected_lead", (dstats["mean"] * L_mean).mean(), 1)
```
<!--output-->
```text
NUM rop_current 13.3
NUM rop_formula 30.6
NUM rop_current_days 8.6
NUM ss_formula 13.1
NUM expected_lead 17.1
```

The reorder point **currently applied** is 13.3 units on average, or about **8.6 days of demand**. Yet the mean lead time is 11.1 days: the shop places its orders **too late, before we even talk about variability**. The formula's safety stock would be 13.1 units on average (on top of 17.1 units of expected demand during the lead time), and the recommended reorder point **30.6 units**, more than double the current rule. Moreover, 71% of lead times exceed 9 days, roughly the cover the current rule provides. That is a direct explanation of the stockouts.

> 📒 **Practice.** Workbook, chapter 11: application 11.4, exercise 11.7.

### 11.2.4 Replaying history: the trade-off between service and stock

A formula says what should be done; the analyst must also say **what it would cost**. We can do that by **replaying** the year 2025: we take each product's actual demand day by day, apply an ordering rule, with lead times drawn from the observed distribution, and measure the resulting stockout rate and average stock. The `replay` function in `build/tools_ch11.py` does this; the quantity ordered is the shop's own (about 30 days of demand).

```python
Q = {p: int(dstats.loc[p, "mean"] * 30) + 5 for p in dstats.index}
current = O.replay(stk, rop_current.to_dict(), Q, lead_times)
proposed = O.replay(stk, rop_formula.to_dict(), Q, lead_times)
# share of days with a stockout, average stock (days of demand), orders per product and per year
print([round(float(x), 3) for x in current], [round(float(x), 3) for x in proposed])
```
<!--output-->
```text
[0.07, 16.147, 9.857] [0.013, 26.032, 11.012]
```

```python hide
NUM("rep_out_current", current[0] * 100, 1); NUM("rep_cover_current", current[1], 1); NUM("rep_ord_current", current[2], 1)
NUM("rep_out_proposed", proposed[0] * 100, 1); NUM("rep_cover_proposed", proposed[1], 1); NUM("rep_ord_proposed", proposed[2], 1)
NUM("stock_increase", (proposed[1] / current[1] - 1) * 100, 0)
NUM("replay_gap", abs(current[0] - stk["stockout"].mean()) * 100, 1)
```
<!--output-->
```text
NUM rep_out_current 7.0
NUM rep_cover_current 16.1
NUM rep_ord_current 9.9
NUM rep_out_proposed 1.3
NUM rep_cover_proposed 26.0
NUM rep_ord_proposed 11.0
NUM stock_increase 61
NUM replay_gap 0.3
```

First check: **does the model reproduce reality?** With the current rule, the replay gives 7.0% of days with a stockout, against 7.4% observed: a gap of about 0.3 points (before rounding). We can trust the replay to compare rules. With the formula's reorder point, the stockout rate falls to **1.3%** (our target was around 5%, but the formula aims at 95% service **per cycle**, hence far fewer days with a stockout). The price to pay is cover that goes from 16.1 to **26.0 days** of demand: **61% more stock**.

We can travel along the whole trade-off by multiplying the current reorder point by a coefficient, from 0.5 to 2.5.

```python hide
rows = []
for m in (0.5, 0.75, 1.0, 1.25, 1.5, 2.0, 2.5):
    r = O.replay(stk, {p: int(round(rop_current[p] * m)) for p in rop_current.index}, Q, lead_times, n_rep=10)
    rows.append((m, r[0] * 100, r[1]))
cp = pd.DataFrame(rows, columns=["m", "stockout", "cover"])
NUM("m_double_out", cp.loc[cp["m"] == 2.0, "stockout"].iloc[0], 1); NUM("m_double_cover", cp.loc[cp["m"] == 2.0, "cover"].iloc[0], 1)
fig, ax = plt.subplots(figsize=(6.6, 3.5))
ax.plot(cp["cover"], cp["stockout"], color=BLUE, marker="o", lw=1.6)
ax.scatter([current[1]], [current[0] * 100], color=ORANGE, zorder=5); ax.annotate("current rule", (current[1], current[0] * 100), textcoords="offset points", xytext=(8, 6), fontsize=9, color=ORANGE)
ax.scatter([proposed[1]], [proposed[0] * 100], color=AQUA, zorder=5); ax.annotate("formula's rule", (proposed[1], proposed[0] * 100), textcoords="offset points", xytext=(8, 8), fontsize=9, color=AQUA)
ax.set_xlabel("Average stock (days of demand)"); ax.set_ylabel("Days with a stockout (%)")
ax.set_title("Each point of stockouts avoided costs stock", loc="left")
fig.savefig("figures/ch11-tradeoff.png", dpi=200, bbox_inches="tight"); plt.close(fig)
```
<!--output-->
```text
NUM m_double_out 1.9
NUM m_double_cover 23.4
```

![Trade-off between average stock and stockout rate, replayed on 2025: the curve goes down as the reorder point is raised; the two rules compared are marked.](figures/ch11-tradeoff.png)

The curve has the usual shape: **the first days of stock added avoid many stockouts, the last ones almost none**. Doubling the current reorder point brings the stockout rate to 1.9% for a cover of 23.4 days. Choosing a level on this curve is not a statistical question, it is a **management decision**: how many days of stock will the owner agree to finance to gain one point of service?

To put it to her usefully, we must translate it into dollars. Suppose that money tied up costs 20% a year (financing, insurance, aging): this is an **assumption**, which the owner must confirm.

```python
unit_cost = prod.set_index("product_id")["purchase_cost"]
extra_units = dstats["mean"] * (proposed[1] - current[1])        # extra units tied up, by product
extra_value = (extra_units * unit_cost.loc[dstats.index]).sum()
print(round(extra_units.sum()), round(extra_value), round(0.20 * extra_value))
```
<!--output-->
```text
304 4937 987
```

```python hide
NUM("extra_units", extra_units.sum(), 0); NUM("extra_value", extra_value, 0); NUM("holding_cost_yr", 0.20 * extra_value, 0)
NUM("margin_gain_low", low_bound * (1 - proposed[0] / current[0]), 0); NUM("margin_gain_high", high_bound * (1 - proposed[0] / current[0]), 0)
NUM("gain_cost_ratio", low_bound * (1 - proposed[0] / current[0]) / (0.20 * extra_value), 1)
extra_orders = (proposed[2] - current[2]) * len(dstats)
NUM("extra_orders", extra_orders, 0); NUM("extra_order_cost", extra_orders * 25, 0)
NUM("gain_cost_ratio2", low_bound * (1 - proposed[0] / current[0]) / (0.20 * extra_value + extra_orders * 25), 1)
```
<!--output-->
```text
NUM extra_units 304
NUM extra_value 4,937
NUM holding_cost_yr 987
NUM margin_gain_low 4,641
NUM margin_gain_high 14,055
NUM gain_cost_ratio 4.7
NUM extra_orders 23
NUM extra_order_cost 577
NUM gain_cost_ratio2 3.0
```

The extra stock is about **304 units**, or \$4,937 at purchase cost, and a holding cost of **\$987 a year**. On the other side, the margin saved by avoiding stockouts lies (using the two bounds of section 11.2.2) between **\$4,641** and **\$14,055** a year. Even with the lower bound, the margin saved is **4.7 times** the holding cost. The replay also places about 23 more orders a year over the twenty products, since it serves more sales; at \$25 an order (the assumption of the next subsection), that adds about \$580, and the ratio is still 3.0. The decision holds **at both ends of the range of lost sales**, which is precisely what we want from a recommendation made with an incomplete measurement. Measuring lost sales, rather than bracketing them, remains the first improvement to make to the data: it would help choose the **level** of the rule, not its principle.

> ⚠️ **Pitfall.** A replay is a **model**: demand is assumed unchanged when the policy changes, which is reasonable here, but we also assume that past stockouts did not "hide" any demand. It does not replace a test in real conditions on a few products.

> 📒 **Practice.** Workbook, chapter 11: application 11.5, exercise 11.7.

### 11.2.5 The economic order quantity

There remains the second half of the rule: **how much** to order? Ordering often costs fixed fees (preparing the order, transport); ordering a lot ties up stock. The **economic order quantity** (EOQ, or Wilson's formula) minimizes the sum of the two costs:

$$Q^{*}=\sqrt{\frac{2\,D\,S}{H}},\qquad \text{annual cost}(Q)=\frac{D}{Q}\,S+\frac{Q}{2}\,H,$$

where $D$ is annual demand, $S$ the cost of placing one order, and $H$ the cost of holding one unit for a year.

> 📐 **Where does the formula come from?** The first term is the number of orders per year multiplied by their fixed cost; it decreases with $Q$. The second is the average stock ($Q/2$, because the stock goes down from $Q$ to 0) multiplied by the holding cost; it increases with $Q$. The sum is smallest when the two terms are equal, that is, for $Q^{*}=\sqrt{2DS/H}$, and the minimum cost is then $\sqrt{2DSH}$.

An example by hand: a product sells $D=560$ units a year and costs \$12 to buy; we assume fees of \$25 per order and a holding cost of 20%, so $H=0.20\times 12=2.40$ dollars per unit per year. Then $Q^{*}=\sqrt{2\times 560\times 25/2.40}\approx 108$ units, or 70 days of demand. Ordering 51 units instead (the current practice, about 33 days of demand) costs $560/51\times 25+51/2\times 2.4\approx 336$ dollars, against $560/108\times 25+108/2\times 2.4\approx 259$ dollars at the optimum: 30% more for a quantity half as large, but only \$77 a year.

```python hide
S, hold_rate = 25.0, 0.20
D = dstats["mean"] * 365
H = hold_rate * unit_cost.loc[dstats.index]
q_eoq = np.sqrt(2 * D * S / H)
q_cur = pd.Series(Q).loc[dstats.index].astype(float)
c = lambda q: D / q * S + q / 2 * H
NUM("qeoq_mean", q_eoq.mean(), 0); NUM("qeoq_days", (q_eoq / dstats["mean"]).mean(), 0); NUM("qcur_mean", q_cur.mean(), 0); NUM("qcur_days", (q_cur / dstats["mean"]).mean(), 0)
NUM("cost_current_q", c(q_cur).sum(), 0); NUM("cost_eoq_q", c(q_eoq).sum(), 0); NUM("gain_eoq", c(q_cur).sum() - c(q_eoq).sum(), 0)
NUM("gain_eoq_pct", (1 - c(q_eoq).sum() / c(q_cur).sum()) * 100, 0)
qd = q_eoq * 2
NUM("c_p25", (c(q_eoq * 1.25).sum() / c(q_eoq).sum() - 1) * 100, 1); NUM("c_m25", (c(q_eoq * 0.75).sum() / c(q_eoq).sum() - 1) * 100, 1)
NUM("over_order_pct", (c(qd).sum() / c(q_eoq).sum() - 1) * 100, 0)
NUM("c_x3", (c(q_eoq * 3).sum() / c(q_eoq).sum() - 1) * 100, 0)
```
<!--output-->
```text
NUM qeoq_mean 119
NUM qeoq_days 79
NUM qcur_mean 51
NUM qcur_days 33
NUM cost_current_q 7,176
NUM cost_eoq_q 5,651
NUM gain_eoq 1,525
NUM gain_eoq_pct 21
NUM c_p25 2.5
NUM c_m25 4.2
NUM over_order_pct 25
NUM c_x3 67
```

Over our twenty products, the mean economic quantity is 119 units (79 days of demand), against 51 units (33 days) in practice. The annual cost of ordering and holding would be \$5,651 at the optimum against \$7,176, a saving of **\$1,525** (21%). Two lessons. The gain is **modest** next to what a better reorder point would bring. And the cost is **flat near** the optimum: a quantity 25% too large costs only 2.5% more, 25% too small 4.2% more; it only climbs far from the optimum (twice the optimal quantity: 25% more; three times: 67%). The precision of the calculation therefore matters little; the order of magnitude is enough.

> ⚠️ **Limits of the formula.** It assumes **steady** demand, **known** costs $S$ and $H$ (in practice, very uncertain: the "\$25" above is an assumption), no quantity discount, no space or expiry constraint, and a **known lead time**. It gives the size of the order, not its trigger; and it is silent on what matters most here, the **reliability of the suppliers**: that is the subject of the next section.

> 📒 **Practice.** Workbook, chapter 11: application 11.5, exercise 11.8.

### 11.2.6 What the built-in truth says

The shop's policy was programmed as follows: a reorder point equal to **9 days** of average demand, an order quantity of **30 days** of demand plus 5 units, lead times of **7, 10, or 14 days** with, in 15% of cases, an extra delay of 3 to 9 days. Our analysis recovers these parameters without knowing them: the reorder point of 8.6 days is read in the file, the lead times of 7, 10, and 14 days are reconstructed (89% of cases), and their mean of 11.1 days is consistent with the 10.3 days of the three base lead times plus the effect of the 15% of late ones (about 11.2 days on average). The replay lands within about 0.3 points of the observed stockout rate: this is the best sign that the model is good enough to compare rules.

> ✅ **Key takeaways.**
> - **Days of cover** = average stock / demand per day; **turnover** = 365 / days of cover. Compare identical scopes.
> - A **stockout** is measured by the demand that was not served; when you do not know how much that is, **bracket** the loss between two bounds rather than invent a figure.
> - **Reorder point** = demand during the lead time + safety stock; the variability of the **lead time** weighs as much as that of demand.
> - A **replay** of history puts figures on the service/stock trade-off; it must first reproduce the observed reality.
> - The **economic order quantity** gives an order of magnitude for the size of an order; the cost is flat around the optimum.
