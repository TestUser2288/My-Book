# Chapter 11: ➕ Operations and Supply Chain Analytics

> "A customer does not judge your warehouse: they judge the day the parcel arrives."

> 🧭 **Supplementary chapter.** It is entirely optional: the rest of the volume does not rely on it. It applies the tools of chapters 1 and 2 (distributions, confidence intervals, comparing proportions) to questions of **operations**: delivering on time, not running out of stock, choosing reliable suppliers.

The owner of the shop writes to you one Tuesday, sounding a little weary: "*Several customers are complaining about late deliveries, and on my side I keep running out of products that sell well. I don't know whether the problem comes from the carriers, from my suppliers, or from the way I order. Can you take a look?*"

It is a question for an analyst, and it has a peculiarity: **three problems hide behind a single complaint**. A late parcel may come from preparation (the shop), from transit (the carrier), or from a period of high demand (December). A stockout may come from a slow supplier, from a reorder point set too low, or from demand that has risen. These causes blur together in an average, and separating them is precisely the analyst's job.

The chapter follows the chain starting from the end, the one the customer sees: first what the customer experienced (the delivery, section 11.1), then what the shop controls the most (its inventory, section 11.2), and finally what it controls the least (its suppliers, section 11.3). Three ideas organize it. The first is that **a delay is described by its distribution, not by its average**: the customer who waits eight days is not comforted by an average of six. The second is that inventory is a **trade-off you can put a number on**, between the service provided and the money tied up: each point of stockouts avoided has a price. The third is that a comparison between suppliers or between carriers only makes sense with its **uncertainty**: over a few dozen orders, everyone looks good or bad depending on the week.

> ⚠️ **What this chapter is not.** It is not a logistics course: we do not optimize delivery routes, size a warehouse, or model networks. We measure what the shop's data allow us to measure, with simple formulas and honesty about their limits.

## The path through this chapter

Each section answers one question from the owner.

| Section | Question | Central idea |
|---|------|------------|
| 11.1 | Are deliveries late, and because of whom? | Time per step, percentiles rather than the mean, comparing carriers with intervals, the December effect |
| 11.2 | Why are there stockouts, and how can we reduce them? | Turnover and days of cover, reorder point and safety stock, economic order quantity, service/stock trade-off replayed on the data |
| 11.3 | Which suppliers are reliable? | Promised versus actual lead time, fill rate, scorecard with intervals, impact on stockouts |

## The chapter's data

> 📦 **Simulated data.** All the files are **simulated** (fixed seeds, generator `build/analysis_data_a3.py`): the shop is fictional. We therefore know the **built-in truth**, and we will reveal it at the end of each study, so that you can see what the analysis recovers and what it misses.

- `deliveries.csv`: one row per order sent (Website and Social channels, 2023 to 2025), with the carrier, the ship and delivery dates, the time promised to the customer (six days), a late flag, and a damaged-parcel flag (section 11.1).
- `daily_stock.csv`: the stock level, the demand, and any stockout of **twenty products**, **every day of 2025**, with the reorder point in force (section 11.2).
- `purchase_orders.csv`: **1,500 purchase orders** from 2023 to 2025, with the supplier, the promised and actual lead times, and the quantities ordered and received (section 11.3).
- `products.csv`, `order_lines.csv`, `returns.csv`: the price and cost of the products, the order lines, and the returns, to link a late delivery to a cost (sections 11.1 and 11.2).

The deliveries file also contains "Store pickup" orders: the customer comes to collect the parcel, and yet a carrier appears in the file (a transfer from warehouse to store, or a default entry). A pickup is not a delivery in the customer's sense: we set these orders aside from the start, and that is our first analyst's decision to document.


In the raw file, 1,373 of the 19,420 rows are store pickups; that leaves **18,047 deliveries** to analyze.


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


Preparation takes 1.61 days on average (median 1 day), transit 4.13 days (median 4 days): **transit accounts for about 72% of the total time**. The mean total is 5.74 days, the median 6 days, and the slowest 10% of deliveries take 8 days or more. The longest time observed is 14 days.

> 💡 **Intuition.** To find the step that costs the most time, compare the **means per step** (they are what adds up). To find out what the customer experiences, look at the **distribution of the total**.

### 11.1.2 The mean, the median, and the percentiles

A delivery time is a **skewed** variable: it is bounded below (here, nothing is delivered in less than two days) and can stretch out at the top (a lost parcel, a weekend, an overloaded carrier). For such a variable, the mean hides the tail, which is precisely what customers complain about. The right summary is a small set of **percentiles**: the median (at least half the customers wait that long or less), the 90th percentile (nine customers out of ten wait that long or less), and the 95th.

But a percentile alone says little to the owner, who **promised six days**. The quantity that speaks to the customer is the **on-time delivery rate**: the share of orders delivered within the promised time. Logisticians speak of OTIF (*on time, in full*) when they add completeness to it; here we only have the timing.


Over the whole period, **72.8% of orders arrive within the promised six days** and **27.2% arrive late**. One detail shows how fragile the promise is: 25.8% of orders arrive **on the last day allowed**, and the slightest hitch would tip them over to join the 27.2% of late ones. A promise set at the median, as here, is broken more than one time in four: that is a choice, not a fatality.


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


Carrier A is late on **16.4%** of its 8,107 shipments (interval from 15.6% to 17.2%), B on **27.3%** (26.2% to 28.4%), and C on **51.9%** (50.3% to 53.6%). The intervals **do not overlap**: the gap is not a sampling accident. The classic test comparing two proportions (the one in section 2.1) confirms it for A versus B: the $z$ statistic is 16.0, very far from the values chance produces (beyond about 2, equality is already rejected at the 5% level). Carrier C, which handles 19% of the shipments, is late **one time in two**.

Another factor slips into the data: the **delivery mode**. A pickup point adds time to the journey, and we expect more late parcels than with home delivery.


Home deliveries are late in 20.6% of cases, pickup-point deliveries in **36.9%**. Should we worry that the difference between carriers comes from their split between home and pickup point? No: pickup points make up 41% of carrier A's shipments and 40% of C's, practically the same thing. When another factor is **spread in the same way** across the groups being compared, it does not distort the simple comparison; it is when its spread differs that you must stratify, as in the next subsection.

> 📒 **Practice.** Workbook, chapter 11: application 11.2, exercise 11.3.

### 11.1.4 December: stratify before concluding

The late rate is not stable over the year. A curve by month shows it immediately: the base level is close to 22%, and **December explodes**.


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


Outside December, the rates are 12.1% (A), 21.9% (B), and 45.7% (C); in December, 41.0%, 59.9%, and 87.0%. The **ranking is the same** in both strata (A, then B, then C). Nor does the gap between carriers come from how their shipments are spread over the year: each carrier's share of the month's shipments varies by at most 4.0 points between its lowest month and its highest. On the other hand, **December makes things worse for everyone**: even the best carrier sees its late rate more than triple.

> 🧪 **Remark.** Here stratification confirms the simple comparison, which is not always the case. If carrier C had handled half of December's shipments and almost none the rest of the year, its bad grade would have been partly December's: a classic "Simpson's paradox" (Volume I, section 1.1). Computing by stratum is the **safe reflex**, even when it does not change the conclusion.

> 📒 **Practice.** Workbook, chapter 11: application 11.2, exercise 11.4.

### 11.1.5 Damaged parcels and the cost of a late delivery

A damaged parcel is another, rarer, service failure. The method is the same: a rate per carrier, with an interval.


Carrier A damages 0.9% of its parcels (interval from 0.7% to 1.1%), B 1.4%, and C **4.2%** (3.6% to 4.9%): between four and five times the best carrier's rate. In raw numbers, carrier C damaged 147 parcels; at carrier A's rate, it would have damaged about 116 fewer. If we assume that a damaged parcel costs the value of an average order (\$100 here, a full refund; this is an assumption to check with the owner), carrier C's excess damage comes to about **\$11,600** over three years, not counting the dissatisfaction.

What about **late** deliveries? Putting a figure on them is trickier, because the direct cost is not visible in the deliveries. One analyst's reflex is to look for a signal in the **returns**: if customers who were served late return more, that is a measurable cost; if they say they are returning "because of a late delivery", that is a clue. The returns file contains a "Late delivery" reason: let us see what it is worth.


Among orders delivered on time, 18.2% lead to a return; among orders delivered late, 18.0%. **We detect no link between lateness and returns**: the 95% interval of the difference runs from −1.5 to +1.1 points, so a large effect is ruled out, a small one is not. Yet the "Late delivery" reason does exist: 605 returns (12.1% of all returns) for \$26,941 refunded over three years. But among the returns of this type that we can link to an online delivery (424), **73% concern an order delivered on time**, exactly the share of on-time deliveries among all orders: the stated reason tells us nothing about the actual delay.

> ⚠️ **Pitfall.** A return reason is a **statement**, not an observation. It may hide another reason (people blame the delivery rather than say "I changed my mind"), reflect a data entry error, or come from a perception ("six days is long"). Before putting a figure on "the cost of late deliveries" from the reasons, compare them with the measured reality, as we do here. These data therefore show **no measurable cost in refunds**; the real cost may lie elsewhere (reputation, repurchase), and it is measured with other data (satisfaction survey, repurchase rate).

> 📒 **Practice.** Workbook, chapter 11: application 11.3, exercise 11.5.

### 11.1.6 What the built-in truth says

The data were built with known parameters. Here is what our analysis recovers.


| Quantity | Built-in truth | Observed |
|------|----|----|
| Transit of B relative to A | +0.6 days | +0.62 days |
| Transit of C relative to A | +1.4 days | +1.45 days |
| Pickup point relative to home delivery | +0.8 days | +0.77 days |
| Damaged parcels (A, B, C) | 1.0%, 1.4%, 3.5% | 0.9%, 1.4%, 4.2% |
| December: preparation, transit | +0.5 days, +0.8 days | +0.50 days, +0.79 days |

The differences in time are recovered to within a few hundredths of a day. Carrier C's damage rate (4.2%) is a little above the built-in rate (3.5%), and the interval from 3.6% to 4.9% narrowly misses the built-in value. This is not a contradiction: a 95% interval misses the true value about one time in twenty, and we have computed several of them in this section. **Even with 3,496 shipments, a damage rate is known only to within a few tenths of a point**.


> ✅ **Key takeaways.**
> - A delivery time is measured **step by step** (preparation, transit) and summarized by a **median and percentiles**, never by the mean alone.
> - The **on-time delivery rate** is the customer's metric: it depends on the promise you chose.
> - A comparison of rates between carriers comes with **confidence intervals**; **stratification** (by month, by mode) checks that it does not come from another factor.
> - A **stated reason** is not a measurement: check it against the facts before drawing a cost from it.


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


Over these twenty products, average demand is 1.54 units per day and per product. Cover ranges from 15.1 to 17.3 days, with a mean of **16.1 days** (a turnover of about 22.7 times a year). Computed on all units together (total stock divided by total demand), cover is also 16.1 days.

> ⚠️ **Pitfall.** This turnover is that of twenty **flagship products**, much higher than that of the full range, where some products sit for a long time. Do not compare it with an industry average turnover (see section 8.2 on benchmarking) without comparing identical scopes.

### 11.2.2 Stockouts

A **stockout** is a day when demand could not be fully served. The file marks it with a flag; the mean of that flag is the **stockout rate** (the share of product-days with a stockout: one product on one day counts as one product-day).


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


First check: **does the model reproduce reality?** With the current rule, the replay gives 7.0% of days with a stockout, against 7.4% observed: a gap of about 0.3 points (before rounding). We can trust the replay to compare rules. With the formula's reorder point, the stockout rate falls to **1.3%** (our target was around 5%, but the formula aims at 95% service **per cycle**, hence far fewer days with a stockout). The price to pay is cover that goes from 16.1 to **26.0 days** of demand: **61% more stock**.

We can travel along the whole trade-off by multiplying the current reorder point by a coefficient, from 0.5 to 2.5.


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


The extra stock is about **304 units**, or \$4,937 at purchase cost, and a holding cost of **\$987 a year**. On the other side, the margin saved by avoiding stockouts lies (using the two bounds of section 11.2.2) between **\$4,641** and **\$14,055** a year. Even with the lower bound, the margin saved is **4.7 times** the holding cost. The replay also places about 23 more orders a year over the twenty products, since it serves more sales; at \$25 an order (the assumption of the next subsection), that adds about \$580, and the ratio is still 3.0. The decision holds **at both ends of the range of lost sales**, which is precisely what we want from a recommendation made with an incomplete measurement. Measuring lost sales, rather than bracketing them, remains the first improvement to make to the data: it would help choose the **level** of the rule, not its principle.

> ⚠️ **Pitfall.** A replay is a **model**: demand is assumed unchanged when the policy changes, which is reasonable here, but we also assume that past stockouts did not "hide" any demand. It does not replace a test in real conditions on a few products.

> 📒 **Practice.** Workbook, chapter 11: application 11.5, exercise 11.7.

### 11.2.5 The economic order quantity

There remains the second half of the rule: **how much** to order? Ordering often costs fixed fees (preparing the order, transport); ordering a lot ties up stock. The **economic order quantity** (EOQ, or Wilson's formula) minimizes the sum of the two costs:

$$Q^{*}=\sqrt{\frac{2\,D\,S}{H}},\qquad \text{annual cost}(Q)=\frac{D}{Q}\,S+\frac{Q}{2}\,H,$$

where $D$ is annual demand, $S$ the cost of placing one order, and $H$ the cost of holding one unit for a year.

> 📐 **Where does the formula come from?** The first term is the number of orders per year multiplied by their fixed cost; it decreases with $Q$. The second is the average stock ($Q/2$, because the stock goes down from $Q$ to 0) multiplied by the holding cost; it increases with $Q$. The sum is smallest when the two terms are equal, that is, for $Q^{*}=\sqrt{2DS/H}$, and the minimum cost is then $\sqrt{2DSH}$.

An example by hand: a product sells $D=560$ units a year and costs \$12 to buy; we assume fees of \$25 per order and a holding cost of 20%, so $H=0.20\times 12=2.40$ dollars per unit per year. Then $Q^{*}=\sqrt{2\times 560\times 25/2.40}\approx 108$ units, or 70 days of demand. Ordering 51 units instead (the current practice, about 33 days of demand) costs $560/51\times 25+51/2\times 2.4\approx 336$ dollars, against $560/108\times 25+108/2\times 2.4\approx 259$ dollars at the optimum: 30% more for a quantity half as large, but only \$77 a year.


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


## 11.3 Suppliers: reliability and lead times

Well-tuned inventory assumes that the supplier delivers when they said they would. This section measures the **reliability** of the shop's eight suppliers on two fronts, **time** (promised versus actual) and **quantity** (ordered versus received), compares them with confidence intervals, sums them up in a **scorecard**, and then estimates by simulation what an unreliable supplier costs in stockouts.

### 11.3.1 Promised versus actual: two ways to measure lateness

Each purchase order carries a **promised lead time** (7, 10, 14, or 21 days) and an **actual lead time**. The **gap** is the difference: positive, the supplier is late; zero or negative, they are on time or early. But how should we count the "late" ones? One day late does not mean the same thing as one week late. Two conventions complement each other: the **strict late rate** (any order with a positive gap) and the **significant late rate**, with a tolerance set **before** looking at the results, here **3 days or more**.

```python
purch["late_3d"] = (purch["gap_days"] >= 3).astype(int)
print(purch[["gap_days"]].describe().loc[["mean", "50%", "max"]].round(2).T)
print("strictly late:", round(purch["is_late"].mean() * 100, 1),
      "% | 3 days late or more:", round(purch["late_3d"].mean() * 100, 1), "%")
```
<!--output-->
```text
          mean  50%   max
gap_days  1.34  0.0  18.0
strictly late: 41.2 % | 3 days late or more: 18.1 %
```


Over 1,500 orders, the mean gap is 1.34 days (median 0, maximum 18): 30.1% of orders arrive on the promised day, 28.7% early. Strict lateness affects 41.2% of orders, but lateness of **3 days or more** only 18.1%. The distance between the two numbers is a reminder: **the definition of "late" is a decision**, to be settled with the people who place the orders (three days late on an everyday product: is that serious?).

### 11.3.2 Received versus ordered: the fill rate

A supplier can be punctual and still deliver less than expected. The **fill rate** is the ratio of the quantity received to the quantity ordered (what is missing is the complement); an order is **complete** if at least 98% of the quantity ordered was received (a tolerance set in advance).


Across all suppliers, the mean fill rate is **96.2%**, and 54.3% of orders are received **complete** (to within 2%). An overall figure hides two things: the differences between suppliers and the differences between orders. That is what the scorecard shows.

### 11.3.3 The scorecard, with its intervals

For each supplier, we compute the three measures **and their uncertainty**: the rate of orders 3 days late or more with a Wilson interval (section 11.1.3), and the mean gap and fill rate with a confidence interval of the mean (Volume I, section 1.3.3).

```python
def mean_ci(x):
    low, high = stats.t.interval(0.95, len(x) - 1, x.mean(), stats.sem(x))
    return [x.mean(), low, high]

rows = []
for name, g in purch.groupby("supplier"):
    late = [100 * v for v in O.wilson(g["late_3d"].sum(), len(g))]
    fill = [100 * v for v in mean_ci(g["fill_rate"])]
    rows.append([name[-1], len(g)] + late + mean_ci(g["gap_days"]) + fill)
card = pd.DataFrame(rows, columns=["s", "n", "late3", "l_low", "l_high",
                                   "gap", "g_low", "g_high", "fill", "f_low", "f_high"])
print(card[["s", "n", "late3", "gap", "fill"]].round(1).to_string(index=False))
```
<!--output-->
```text
s   n  late3  gap  fill
A 174   14.4  0.7  98.1
B 170   12.4  1.1  97.9
C 191   13.6  1.1  97.9
D 200   15.0  1.1  97.9
E 205   45.9  3.9  85.1
F 188   15.4  1.3  98.1
G 190   10.5  0.5  97.9
H 182   14.3  0.9  98.0
```


![Scorecard of the eight suppliers with 95% confidence intervals: orders three days late or more, mean lead-time gap, and fill rate. Supplier E clearly stands apart.](figures/ch11-suppliers.png)

Supplier **E** stands apart on all three measures: 45.9% of orders 3 days late or more (interval from 39.2% to 52.7%), a mean gap of 3.89 days, and a fill rate of 85.1%. The other seven are **bunched together**: their late rates range from 10.5% to 15.4% and their fill rates from 97.9% to 98.1%. Among them, the intervals overlap widely: with 170 to 205 orders each, **we cannot say** that supplier G is better than A, or that H is worse than B. Even the pair furthest apart on the mean gap (F and G) gives a p-value of 0.03 only, which is nothing remarkable once you have looked at 21 possible pairs (multiple comparisons, section 2.2.5). Ranking eight suppliers by the raw value of a measure invents ranks that the data do not support.

> 🧪 **Remark.** Student's t-test on the mean gap (E against the others) is overwhelming, but it adds nothing to the figure: when intervals are this far apart, the analyst can skip the test and **show the picture**. The test is useful for borderline cases, such as a possible difference between H and G.

### 11.3.4 A multi-criteria score, and its fragility

The owner asks for "one score per supplier". We can build it by combining the criteria with **weights**. A simple method: rescale each criterion between 0 (worst supplier) and 1 (best), then compute a weighted average, for example 40% for punctuality, 40% for quantity, and 20% for regularity (standard deviation of the lead time). Here are the suppliers' ranks under four sets of weights.

```python
reg = purch.groupby("supplier")["actual_days"].std()
crit = pd.DataFrame({"punctuality": -card["late3"].values, "quantity": card["fill"].values,
                     "regularity": -reg.values}, index=card["s"])
norm = (crit - crit.min()) / (crit.max() - crit.min())
weights = {"40/40/20": [0.4, 0.4, 0.2], "60/20/20": [0.6, 0.2, 0.2],
           "20/60/20": [0.2, 0.6, 0.2], "34/33/33": [0.34, 0.33, 0.33]}
ranks = pd.DataFrame({k: (norm @ pd.Series(w, index=norm.columns)).rank(ascending=False).astype(int)
                      for k, w in weights.items()})
print(ranks.T)
```
<!--output-->
```text
s         A  B  C  D  E  F  G  H
40/40/20  3  6  4  7  8  5  1  2
60/20/20  3  5  4  7  8  6  1  2
20/60/20  3  6  5  7  8  4  1  2
34/33/33  3  6  4  7  8  5  1  2
```


Supplier E is **last (rank 8) whatever the weights**. For the other seven, the ranks move little, but they do move: supplier F, for example, goes from **4th to 6th** depending on the weights, a difference of 2 places, while its intervals overlap those of its neighbors. The choice of the measure counts as much as the weights: the standard deviation of the actual lead time also mixes in the promised times (from 7 to 21 days), which are not a matter of regularity. Computed on the gap instead, regularity sends F down to 7th and lifts A to 2nd, whatever the weights; E stays last and G first. The multi-criteria score is therefore useful for **spotting extreme cases** (E last, G on top), not for deciding between neighboring suppliers: the same lesson as with the intervals.

> ⚠️ **Pitfall.** A single score gives an impression of precision that the data do not have. If you must publish a ranking, also publish its **sensitivity to the weights** and the intervals: the owner will choose the weights that match her priorities (punctuality, completeness, regularity), not the analyst.

> 📒 **Practice.** Workbook, chapter 11: application 11.6, exercises 11.9 and 11.10.

### 11.3.5 What an unreliable supplier costs: a replay

To link suppliers and stockouts, we reuse the replay of section 11.2.4, but with lead times drawn from **each supplier's purchase orders** (limited to orders with a promised lead time of 7, 10, or 14 days, like those in the stock file). We compare what would happen if restocking came **entirely** from E or entirely from a reliable supplier such as G, first with the current ordering rule, then with the formula's rule recomputed for each supplier.

```python
def supplier_lead_times(s):
    g = purch[(purch["supplier"] == s) & purch["promised_days"].isin([7, 10, 14])]
    return g["actual_days"].values

def reorder_points(lt):
    m, v = dstats["mean"], dstats["std"] ** 2
    sigma = np.sqrt(lt.mean() * v + m ** 2 * lt.std(ddof=1) ** 2)
    return np.ceil(m * lt.mean() + 1.645 * sigma).astype(int).to_dict()

res = {}
for s in ("Supplier E", "Supplier G"):
    lt = supplier_lead_times(s)
    res[s] = (lt.mean(), lt.std(ddof=1), O.replay(stk, rop_current.to_dict(), Q, lt, n_rep=10),
              O.replay(stk, reorder_points(lt), Q, lt, n_rep=10))
for s, (m, sd, a, b) in res.items():
    print(s, "| lead time: mean", round(m, 1), "std", round(sd, 1))
    print("   current rule:", round(a[0] * 100, 1), "% stockouts, cover", round(a[1], 1),
          "| adapted rule:", round(b[0] * 100, 1), "%, cover", round(b[1], 1))
```
<!--output-->
```text
Supplier E | lead time: mean 14.0 std 5.8
   current rule: 10.9 % stockouts, cover 14.9 | adapted rule: 1.7 %, cover 28.8
Supplier G | lead time: mean 11.2 std 4.0
   current rule: 7.2 % stockouts, cover 16.1 | adapted rule: 1.2 %, cover 26.4
```


With the current ordering rule, sourcing from G (mean lead time 11.2 days, standard deviation 4.0) would give 7.2% of days with a stockout, and sourcing from E (mean lead time 14.0 days, standard deviation 5.8) 10.9%. To keep a reasonable service with E, the **rule must be adapted**: average stock then rises to 28.8 days of demand (for 1.7% of stockouts), against 26.4 days with G (1.2% of stockouts). **The unreliable supplier costs 9% more stock for a service that is comparable, if slightly lower**: that is part of its true price, the part that does not appear on the invoice. And the replay counts only the lead times: it assumes that every order arrives complete, whereas E delivers on average only 85% of what was ordered.

### 11.3.6 Pitfalls when comparing suppliers

Four pitfalls lie in wait for the analyst.

**Small samples.** Eight suppliers with 170 to 205 orders each: enough to spot E, not to rank the other seven. As soon as you cross supplier with product, the cells fall to one or two orders and nothing is readable anymore.

**Mixing products and promised lead times.** A supplier who delivers products at 21 days will tend to have larger gaps in days than one who delivers at 7 days, without being less reliable. When promised lead times differ, compare the **relative gap** (gap divided by promised lead time) or stratify by promised lead time.

**Selection.** The owner may entrust her most difficult products to one particular supplier: their performance then also reflects how difficult the products are, not just how dependable the supplier is. Here the assignment is random in the data, which is almost never the case in reality.

**Time.** A supplier may have gotten worse (or better) during the period: an average over three years hides the trend. A monthly chart of the late rate is a cheap check.

### 11.3.7 What the built-in truth says

The data were built with known parameters: for supplier E, a 45% probability of an extra delay (3 to 14 days) and a fill rate drawn between 70% and 100% (mean 85%); for all the others, a 10% probability of the same extra delay and a fill rate between 96% and 100% (mean 98%). A small random noise is added to every lead time.

| Quantity | Built-in truth | Observed |
|------|------|----|
| E's fill rate | about 85% | 85.1% |
| Fill rate of the other suppliers | about 98% | from 97.9% to 98.1% |
| 3 days late or more: E | far more often than the others | 45.9% |
| 3 days late or more: others | about a tenth of orders, plus a few late because of the noise | from 10.5% to 15.4% |

The analysis recovers **the only supplier that is truly different** and does not separate the other seven, which matches the truth exactly: there is nothing to separate them.

> ✅ **Key takeaways.**
> - **Late** is defined with a tolerance set in advance; the **quantity** received is measured too.
> - A **scorecard** gives each supplier's measures **and their intervals**: it spots extreme cases, not gaps of a few points.
> - A **multi-criteria score** depends on its weights and on the measures chosen; publish its sensitivity.
> - The **true cost** of an unreliable supplier includes the extra stock it requires for the same service; a **replay** puts a figure on it.


## Chapter 11 summary

You can now:

- **break down** a delivery time into steps (preparation, transit), **describe** it by its median and percentiles, and **measure** the on-time delivery rate against the promise made to the customer;
- **compare** carriers with **confidence intervals**, **stratify** by month and by delivery mode to check that a gap does not come from elsewhere, and **put a figure** on the damage;
- **check** a stated return reason against the measured reality before attaching a cost to it;
- **compute** days of cover, turnover, and the stockout rate, **bracket** lost sales when they are not measured, and **set** a reorder point with its safety stock from demand and the reconstructed **lead time**;
- **replay** history with another ordering rule to put figures on the trade-off between service and stock, and **place** the economic order quantity with its limits;
- **evaluate** suppliers on time and quantity, with a scorecard that is honest about its uncertainty, a multi-criteria score whose fragility you know, and a replay that translates their reliability into stock.

The table below sums up what we **measured** on the shop's data.


| Question | Measurement |
|-----|---------|
| On-time deliveries (6-day promise) | 72.8%; **16.4%, 27.3%, and 51.9%** late for carriers A, B, and C |
| December effect | 56.7% late against 22.1% the rest of the year, for all carriers |
| Damaged parcels (A, B, C) | 0.9%, 1.4%, 4.2% |
| Do late deliveries cause more returns? | no detectable link: 18.0% of returns after a late delivery, 18.2% otherwise |
| Days with a stockout | 7.4% of product-days; margin lost between \$5,723 and \$17,333 |
| Reorder point | current: 13.3 units; recommended: 30.6 units |
| Replayed trade-off | stockouts from 7.0% to 1.3% for 61% more stock |
| Supplier E | 3 days late or more: 45.9%; fill rate: 85.1%; extra stock for a comparable service: 9% |

The thread running through the chapter fits in one sentence: **in operations, the customer's single complaint covers several causes that only a breakdown can separate, and every comparison deserves its interval**. Transit, December, and pickup points each play their part in late deliveries; the ordering rule, more than chance, explains the stockouts; and only one supplier in eight is truly at fault.

> 🧭 **In practice: reading an operations dashboard.**
> 1. Is it a **rate** (on time, complete, out of stock) with its base and its period?
> 2. Do the comparisons have **intervals**? Are the gaps larger than they are?
> 3. Did someone **stratify** (month, mode, product) before blaming anyone?
> 4. Are the **definitions** (late, stockout, complete) written down?
> 5. Does the figure in dollars come from a **measurement**, a **range**, or an **assumption**?

Chapter 12 leaves goods for **people**: headcount, pay, and departures, with a question that operations do not raise, that of what we are **allowed** to compute.

> 📒 **Practice.** Workbook, chapter 11: applications 11.1 to 11.6 (delivery times and service, carriers and December, returns and cost, stockouts and reorder point, replay and economic order quantity, suppliers) and exercises 11.1 to 11.10.
