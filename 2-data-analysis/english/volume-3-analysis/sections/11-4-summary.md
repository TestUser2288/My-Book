## Chapter 11 summary

You can now:

- **break down** a delivery time into steps (preparation, transit), **describe** it by its median and percentiles, and **measure** the on-time delivery rate against the promise made to the customer;
- **compare** carriers with **confidence intervals**, **stratify** by month and by delivery mode to check that a gap does not come from elsewhere, and **put a figure** on the damage;
- **check** a stated return reason against the measured reality before attaching a cost to it;
- **compute** days of cover, turnover, and the stockout rate, **bracket** lost sales when they are not measured, and **set** a reorder point with its safety stock from demand and the reconstructed **lead time**;
- **replay** history with another ordering rule to put figures on the trade-off between service and stock, and **place** the economic order quantity with its limits;
- **evaluate** suppliers on time and quantity, with a scorecard that is honest about its uncertainty, a multi-criteria score whose fragility you know, and a replay that translates their reliability into stock.

The table below sums up what we **measured** on the shop's data.

```python hide
NUM("b_tot_med", deliv["total"].median(), 0)
```
<!--output-->
```text
NUM b_tot_med 6
```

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
