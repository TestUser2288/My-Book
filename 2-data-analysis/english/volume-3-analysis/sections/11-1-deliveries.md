## 11.1 Deliveries and service level

The owner's first question is the customer's: *does it arrive on time?* This section breaks a delivery time down into steps, describes it by its distribution rather than by its mean, compares carriers while taking uncertainty into account, untangles the December effect, and then puts a figure on what a damaged parcel and a late delivery cost. It ends with a comparison with the built-in truth.

### 11.1.1 One delivery, two steps and a total

From the customer's click to their door, two things happen: the shop **prepares** the order (from order to shipment), then the carrier **transports** it (from shipment to delivery). Together they make up the **total** time the customer experienced. Each step has a different person in charge, so each step must be measured separately: a total time of six days does not say who lost time.

The file contains all three dates; we only have to subtract them. Times are counted in **whole days** (the file does not give the time of day), which makes the percentiles move in steps: we will come back to this.

```python
steps = deliv[["preparation", "transit", "total"]]
summary = steps.describe(percentiles=[0.5, 0.9, 0.95]).loc[["mean", "50%", "90%", "95%", "max"]]
print(summary.round(2))
```
<!--output-->
```text
      preparation  transit  total
mean         1.61     4.13   5.74
50%          1.00     4.00   6.00
90%          3.00     6.00   8.00
95%          3.00     6.00   8.00
max          8.00    10.00  14.00
```

```python hide
r = steps.describe(percentiles=[0.5, 0.9, 0.95])
NUM("prep_mean", r.loc["mean", "preparation"], 2); NUM("prep_med", r.loc["50%", "preparation"], 0)
NUM("trans_mean", r.loc["mean", "transit"], 2); NUM("trans_med", r.loc["50%", "transit"], 0)
NUM("tot_mean", r.loc["mean", "total"], 2); NUM("tot_med", r.loc["50%", "total"], 0); NUM("tot_p90", r.loc["90%", "total"], 0); NUM("tot_p95", r.loc["95%", "total"], 0); NUM("tot_max", r.loc["max", "total"], 0)
NUM("transit_share", r.loc["mean", "transit"] / r.loc["mean", "total"] * 100, 0)
```
<!--output-->
```text
NUM prep_mean 1.61
NUM prep_med 1
NUM trans_mean 4.13
NUM trans_med 4
NUM tot_mean 5.74
NUM tot_med 6
NUM tot_p90 8
NUM tot_p95 8
NUM tot_max 14
NUM transit_share 72
```

Preparation takes 1.61 days on average (median 1 day), transit 4.13 days (median 4 days): **transit accounts for about 72% of the total time**. The mean total is 5.74 days, the median 6 days, and the slowest 10% of deliveries take 8 days or more. The longest time observed is 14 days.

> 💡 **Intuition.** To find the step that costs the most time, compare the **means per step** (they are what adds up). To find out what the customer experiences, look at the **distribution of the total**.

### 11.1.2 The mean, the median, and the percentiles

A delivery time is a **skewed** variable: it is bounded below (here, nothing is delivered in less than two days) and can stretch out at the top (a lost parcel, a weekend, an overloaded carrier). For such a variable, the mean hides the tail, which is precisely what customers complain about. The right summary is a small set of **percentiles**: the median (at least half the customers wait that long or less), the 90th percentile (nine customers out of ten wait that long or less), and the 95th.

But a percentile alone says little to the owner, who **promised six days**. The quantity that speaks to the customer is the **on-time delivery rate**: the share of orders delivered within the promised time. Logisticians speak of OTIF (*on time, in full*) when they add completeness to it; here we only have the timing.

```python hide
NUM("rate_ok", (1 - deliv["late"].mean()) * 100, 1)
NUM("rate_late", deliv["late"].mean() * 100, 1)
NUM("share_exactly_6", (deliv["total"] == 6).mean() * 100, 1)
NUM("share_7_plus", (deliv["total"] >= 7).mean() * 100, 1)
```
<!--output-->
```text
NUM rate_ok 72.8
NUM rate_late 27.2
NUM share_exactly_6 25.8
NUM share_7_plus 27.2
```

Over the whole period, **72.8% of orders arrive within the promised six days** and **27.2% arrive late**. One detail shows how fragile the promise is: 25.8% of orders arrive **on the last day allowed**, and the slightest hitch would tip them over to join the 27.2% of late ones. A promise set at the median, as here, is broken more than one time in four: that is a choice, not a fatality.

```python hide
fig, ax = plt.subplots(figsize=(6.6, 3.4))
vc = deliv["total"].value_counts(normalize=True).sort_index() * 100
ax.bar(vc.index, vc.values, color=[BLUE if j <= 6 else ORANGE for j in vc.index], width=0.8)
ax.axvline(6.5, color=INK2, lw=1.2, ls="--")
ax.text(6.6, vc.max() * 0.92, "promise: 6 days", fontsize=9, color=INK2)
ax.set_xlabel("Total time (days)"); ax.set_ylabel("Share of orders (%)")
ax.set_title("More than a quarter of deliveries break the promise", loc="left")
fig.savefig("figures/ch11-delivery-times.png", dpi=200, bbox_inches="tight"); plt.close(fig)
```

![Distribution of total delivery times: the blue bars keep the six-day promise, the orange bars break it.](figures/ch11-delivery-times.png)

> ⚠️ **Pitfall.** Times in whole days give percentiles that jump (here the 90th and 95th percentiles are the same number). Do not compare the percentiles of two periods to within one day without looking at the histogram.

> 📒 **Practice.** Workbook, chapter 11: application 11.1, exercises 11.1 and 11.2.

### 11.1.3 Who is late? Comparing carriers

Three carriers share the shipments. The owner's question becomes: *do their late rates really differ, or is it chance?* The answer relies on what you learned in Volume I (section 1.3): a rate computed on a sample comes with a **sampling error**, measured by a confidence interval. For a proportion, the **Wilson** interval is more reliable than the basic formula when the proportion is close to 0 or 1; the `wilson` function in `build/tools_ch11.py` computes it.

```python
rows = []
for name, g in deliv.groupby("carrier"):
    p, low, high = O.wilson(g["late"].sum(), len(g))
    rows.append((name, len(g), round(p * 100, 1), round(low * 100, 1), round(high * 100, 1)))
cols = ["carrier", "shipments", "late %", "lower bound", "upper bound"]
print(pd.DataFrame(rows, columns=cols).to_string(index=False))
```
<!--output-->
```text
  carrier  shipments  late %  lower bound  upper bound
Carrier A       8107    16.4         15.6         17.2
Carrier B       6444    27.3         26.2         28.4
Carrier C       3496    51.9         50.3         53.6
```

```python hide
from statsmodels.stats.proportion import proportions_ztest
g = deliv.groupby("carrier")["late"].agg(["sum", "count"])
for t, key in (("Carrier A", "a"), ("Carrier B", "b"), ("Carrier C", "c")):
    p, low, high = O.wilson(g.loc[t, "sum"], g.loc[t, "count"])
    NUM(f"late_{key}", p * 100, 1); NUM(f"late_{key}_low", low * 100, 1); NUM(f"late_{key}_high", high * 100, 1); NUM(f"n_{key}", int(g.loc[t, "count"]))
z, pv = proportions_ztest([g.loc["Carrier B", "sum"], g.loc["Carrier A", "sum"]], [g.loc["Carrier B", "count"], g.loc["Carrier A", "count"]])
NUM("z_ba", z, 1)
NUM("share_c", g.loc["Carrier C", "count"] / g["count"].sum() * 100, 0)
NUM("share_a", g.loc["Carrier A", "count"] / g["count"].sum() * 100, 0)
NUM("share_b", g.loc["Carrier B", "count"] / g["count"].sum() * 100, 0)
```
<!--output-->
```text
NUM late_a 16.4
NUM late_a_low 15.6
NUM late_a_high 17.2
NUM n_a 8,107
NUM late_b 27.3
NUM late_b_low 26.2
NUM late_b_high 28.4
NUM n_b 6,444
NUM late_c 51.9
NUM late_c_low 50.3
NUM late_c_high 53.6
NUM n_c 3,496
NUM z_ba 16.0
NUM share_c 19
NUM share_a 45
NUM share_b 36
```

Carrier A is late on **16.4%** of its 8,107 shipments (interval from 15.6% to 17.2%), B on **27.3%** (26.2% to 28.4%), and C on **51.9%** (50.3% to 53.6%). The intervals **do not overlap**: the gap is not a sampling accident. The classic test comparing two proportions (the one in section 2.1) confirms it for A versus B: the $z$ statistic is 16.0, very far from the values chance produces (beyond about 2, equality is already rejected at the 5% level). Carrier C, which handles 19% of the shipments, is late **one time in two**.

Another factor slips into the data: the **delivery mode**. A pickup point adds time to the journey, and we expect more late parcels than with home delivery.

```python hide
mode = deliv.groupby("delivery_mode")["late"].agg(["sum", "count"])
for m, key in (("Home delivery", "home"), ("Pickup point", "pickup")):
    NUM(f"late_{key}", mode.loc[m, "sum"] / mode.loc[m, "count"] * 100, 1)
    NUM(f"n_{key}", int(mode.loc[m, "count"]))
ct = pd.crosstab(deliv["delivery_mode"], deliv["carrier"], normalize="columns") * 100
NUM("pickup_in_c", ct.loc["Pickup point", "Carrier C"], 0); NUM("pickup_in_a", ct.loc["Pickup point", "Carrier A"], 0)
```
<!--output-->
```text
NUM late_home 20.6
NUM n_home 10,737
NUM late_pickup 36.9
NUM n_pickup 7,310
NUM pickup_in_c 40
NUM pickup_in_a 41
```

Home deliveries are late in 20.6% of cases, pickup-point deliveries in **36.9%**. Should we worry that the difference between carriers comes from their split between home and pickup point? No: pickup points make up 41% of carrier A's shipments and 40% of C's, practically the same thing. When another factor is **spread in the same way** across the groups being compared, it does not distort the simple comparison; it is when its spread differs that you must stratify, as in the next subsection.

> 📒 **Practice.** Workbook, chapter 11: application 11.2, exercise 11.3.

### 11.1.4 December: stratify before concluding

The late rate is not stable over the year. A curve by month shows it immediately: the base level is close to 22%, and **December explodes**.

```python hide
monthly = deliv.groupby("month")["late"].mean() * 100
NUM("late_dec", monthly.loc[12], 1)
NUM("late_not_dec", deliv.loc[deliv["month"] != 12, "late"].mean() * 100, 1)
NUM("share_dec", (deliv["month"] == 12).mean() * 100, 1)
NUM("prep_dec", deliv.loc[deliv["month"] == 12, "preparation"].mean(), 2); NUM("prep_other", deliv.loc[deliv["month"] != 12, "preparation"].mean(), 2)
NUM("trans_dec", deliv.loc[deliv["month"] == 12, "transit"].mean(), 2); NUM("trans_other", deliv.loc[deliv["month"] != 12, "transit"].mean(), 2)
fig, ax = plt.subplots(figsize=(6.6, 3.4))
ax.plot(monthly.index, monthly.values, color=BLUE, marker="o", lw=1.6)
ax.axhline(deliv.loc[deliv["month"] != 12, "late"].mean() * 100, color=MUTED, lw=1, ls=":")
ax.annotate("December", (12, monthly.loc[12]), textcoords="offset points", xytext=(-62, -3), fontsize=9, color=ORANGE)
ax.set_xticks(range(1, 13)); ax.set_xlabel("Month of the order"); ax.set_ylabel("Late orders (%)")
ax.set_title("The late rate more than doubles in December", loc="left")
fig.savefig("figures/ch11-late-by-month.png", dpi=200, bbox_inches="tight"); plt.close(fig)
```
<!--output-->
```text
NUM late_dec 56.7
NUM late_not_dec 22.1
NUM share_dec 14.7
NUM prep_dec 2.04
NUM prep_other 1.54
NUM trans_dec 4.80
NUM trans_other 4.01
```

![Share of orders delivered late by month of the order: between a fifth and a quarter from January to November, more than half in December.](figures/ch11-late-by-month.png)

In December, **56.7%** of orders are late, against 22.1% the rest of the year. Both steps get worse: preparation goes from 1.54 to 2.04 days on average, transit from 4.01 to 4.80 days. December orders are only 14.7% of shipments, but they weigh heavily on the overall rate.

The practical question is: *does the ranking of the carriers hold in December and outside December?* This is **stratification**: you compute the same measure within subgroups where the troublesome factor is constant, then you compare.

```python
strata = deliv.assign(period=np.where(deliv["month"] == 12, "December", "other months"))
rates = strata.pivot_table(index="carrier", columns="period", values="late", aggfunc="mean")
print((rates[["other months", "December"]] * 100).round(1))
```
<!--output-->
```text
period     other months  December
carrier                          
Carrier A          12.1      41.0
Carrier B          21.9      59.9
Carrier C          45.7      87.0
```

```python hide
pt = strata.pivot_table(index="carrier", columns="period", values="late", aggfunc="mean") * 100
for t, key in (("Carrier A", "a"), ("Carrier B", "b"), ("Carrier C", "c")):
    NUM(f"strata_{key}_dec", pt.loc[t, "December"], 1); NUM(f"strata_{key}_other", pt.loc[t, "other months"], 1)
mp = pd.crosstab(deliv["month"], deliv["carrier"], normalize="index") * 100
NUM("share_range_max", (mp.max() - mp.min()).max(), 1)
```
<!--output-->
```text
NUM strata_a_dec 41.0
NUM strata_a_other 12.1
NUM strata_b_dec 59.9
NUM strata_b_other 21.9
NUM strata_c_dec 87.0
NUM strata_c_other 45.7
NUM share_range_max 4.0
```

Outside December, the rates are 12.1% (A), 21.9% (B), and 45.7% (C); in December, 41.0%, 59.9%, and 87.0%. The **ranking is the same** in both strata (A, then B, then C). Nor does the gap between carriers come from how their shipments are spread over the year: each carrier's share of the month's shipments varies by at most 4.0 points between its lowest month and its highest. On the other hand, **December makes things worse for everyone**: even the best carrier sees its late rate more than triple.

> 🧪 **Remark.** Here stratification confirms the simple comparison, which is not always the case. If carrier C had handled half of December's shipments and almost none the rest of the year, its bad grade would have been partly December's: a classic "Simpson's paradox" (Volume I, section 1.1). Computing by stratum is the **safe reflex**, even when it does not change the conclusion.

> 📒 **Practice.** Workbook, chapter 11: application 11.2, exercise 11.4.

### 11.1.5 Damaged parcels and the cost of a late delivery

A damaged parcel is another, rarer, service failure. The method is the same: a rate per carrier, with an interval.

```python hide
dmg = deliv.groupby("carrier")["damaged"].agg(["sum", "count"])
for t, key in (("Carrier A", "a"), ("Carrier B", "b"), ("Carrier C", "c")):
    p, low, high = O.wilson(dmg.loc[t, "sum"], dmg.loc[t, "count"])
    NUM(f"dmg_{key}", p * 100, 1); NUM(f"dmg_{key}_low", low * 100, 1); NUM(f"dmg_{key}_high", high * 100, 1)
n_c = int(dmg.loc["Carrier C", "count"]); k_c = int(dmg.loc["Carrier C", "sum"])
excess = k_c - n_c * dmg.loc["Carrier A", "sum"] / dmg.loc["Carrier A", "count"]
NUM("n_damaged_c", k_c); NUM("excess_damaged", excess, 0)
lines = pd.read_csv("data/order_lines.csv")
order_value = lines.groupby("order_id")["amount"].sum()
NUM("order_value_deliv", deliv["order_id"].map(order_value).mean(), 0)
NUM("excess_cost", excess * deliv["order_id"].map(order_value).mean(), 0)
```
<!--output-->
```text
NUM dmg_a 0.9
NUM dmg_a_low 0.7
NUM dmg_a_high 1.1
NUM dmg_b 1.4
NUM dmg_b_low 1.2
NUM dmg_b_high 1.8
NUM dmg_c 4.2
NUM dmg_c_low 3.6
NUM dmg_c_high 4.9
NUM n_damaged_c 147
NUM excess_damaged 116
NUM order_value_deliv 100
NUM excess_cost 11,616
```

Carrier A damages 0.9% of its parcels (interval from 0.7% to 1.1%), B 1.4%, and C **4.2%** (3.6% to 4.9%): between four and five times the best carrier's rate. In raw numbers, carrier C damaged 147 parcels; at carrier A's rate, it would have damaged about 116 fewer. If we assume that a damaged parcel costs the value of an average order (\$100 here, a full refund; this is an assumption to check with the owner), carrier C's excess damage comes to about **\$11,600** over three years, not counting the dissatisfaction.

What about **late** deliveries? Putting a figure on them is trickier, because the direct cost is not visible in the deliveries. One analyst's reflex is to look for a signal in the **returns**: if customers who were served late return more, that is a measurable cost; if they say they are returning "because of a late delivery", that is a clue. The returns file contains a "Late delivery" reason: let us see what it is worth.

```python hide
ret = pd.read_csv("data/returns.csv")
rl = ret.merge(lines[["line_id", "order_id"]], on="line_id")
by_order = rl.groupby("order_id")["refund_amount"].sum().rename("refunded")
x = deliv.merge(by_order, on="order_id", how="left")
x["returned"] = x["refunded"].notna()
tx = x.groupby("late")["returned"].agg(["mean", "size"])
NUM("ret_rate_ok", tx.loc[0, "mean"] * 100, 1); NUM("ret_rate_late", tx.loc[1, "mean"] * 100, 1)
late_r = rl[rl["reason"] == "Late delivery"].merge(deliv[["order_id", "late"]], on="order_id", how="left")
NUM("n_reason_late", len(rl[rl["reason"] == "Late delivery"])); NUM("share_reason_late", (rl["reason"] == "Late delivery").mean() * 100, 1)
NUM("usd_reason_late", rl.loc[rl["reason"] == "Late delivery", "refund_amount"].sum(), 0)
NUM("share_reason_ontime", (1 - late_r["late"].dropna().mean()) * 100, 0)
NUM("n_reason_deliv", int(late_r["late"].notna().sum()))
d_ret = tx.loc[1, "mean"] - tx.loc[0, "mean"]
se_ret = np.sqrt((tx["mean"] * (1 - tx["mean"]) / tx["size"]).sum())
NUM("ret_diff_low", (d_ret - 1.96 * se_ret) * 100, 1); NUM("ret_diff_high", (d_ret + 1.96 * se_ret) * 100, 1)
```
<!--output-->
```text
NUM ret_rate_ok 18.2
NUM ret_rate_late 18.0
NUM n_reason_late 605
NUM share_reason_late 12.1
NUM usd_reason_late 26,941
NUM share_reason_ontime 73
NUM n_reason_deliv 424
NUM ret_diff_low -1.5
NUM ret_diff_high 1.1
```

Among orders delivered on time, 18.2% lead to a return; among orders delivered late, 18.0%. **We detect no link between lateness and returns**: the 95% interval of the difference runs from −1.5 to +1.1 points, so a large effect is ruled out, a small one is not. Yet the "Late delivery" reason does exist: 605 returns (12.1% of all returns) for \$26,941 refunded over three years. But among the returns of this type that we can link to an online delivery (424), **73% concern an order delivered on time**, exactly the share of on-time deliveries among all orders: the stated reason tells us nothing about the actual delay.

> ⚠️ **Pitfall.** A return reason is a **statement**, not an observation. It may hide another reason (people blame the delivery rather than say "I changed my mind"), reflect a data entry error, or come from a perception ("six days is long"). Before putting a figure on "the cost of late deliveries" from the reasons, compare them with the measured reality, as we do here. These data therefore show **no measurable cost in refunds**; the real cost may lie elsewhere (reputation, repurchase), and it is measured with other data (satisfaction survey, repurchase rate).

> 📒 **Practice.** Workbook, chapter 11: application 11.3, exercise 11.5.

### 11.1.6 What the built-in truth says

The data were built with known parameters. Here is what our analysis recovers.

```python hide
tt = deliv.groupby("carrier")["transit"].mean()
NUM("dt_ba", tt["Carrier B"] - tt["Carrier A"], 2); NUM("dt_ca", tt["Carrier C"] - tt["Carrier A"], 2)
NUM("dt_pickup", deliv.groupby("delivery_mode")["transit"].mean().diff().iloc[-1], 2)
```
<!--output-->
```text
NUM dt_ba 0.62
NUM dt_ca 1.45
NUM dt_pickup 0.77
```

| Quantity | Built-in truth | Observed |
|------|----|----|
| Transit of B relative to A | +0.6 days | +0.62 days |
| Transit of C relative to A | +1.4 days | +1.45 days |
| Pickup point relative to home delivery | +0.8 days | +0.77 days |
| Damaged parcels (A, B, C) | 1.0%, 1.4%, 3.5% | 0.9%, 1.4%, 4.2% |
| December: preparation, transit | +0.5 days, +0.8 days | +0.50 days, +0.79 days |

The differences in time are recovered to within a few hundredths of a day. Carrier C's damage rate (4.2%) is a little above the built-in rate (3.5%), and the interval from 3.6% to 4.9% narrowly misses the built-in value. This is not a contradiction: a 95% interval misses the true value about one time in twenty, and we have computed several of them in this section. **Even with 3,496 shipments, a damage rate is known only to within a few tenths of a point**.

```python hide
NUM("prep_dec_delta", deliv.loc[deliv["month"] == 12, "preparation"].mean() - deliv.loc[deliv["month"] != 12, "preparation"].mean(), 2)
NUM("trans_dec_delta", deliv.loc[deliv["month"] == 12, "transit"].mean() - deliv.loc[deliv["month"] != 12, "transit"].mean(), 2)
```
<!--output-->
```text
NUM prep_dec_delta 0.50
NUM trans_dec_delta 0.79
```

> ✅ **Key takeaways.**
> - A delivery time is measured **step by step** (preparation, transit) and summarized by a **median and percentiles**, never by the mean alone.
> - The **on-time delivery rate** is the customer's metric: it depends on the promise you chose.
> - A comparison of rates between carriers comes with **confidence intervals**; **stratification** (by month, by mode) checks that it does not come from another factor.
> - A **stated reason** is not a measurement: check it against the facts before drawing a cost from it.
