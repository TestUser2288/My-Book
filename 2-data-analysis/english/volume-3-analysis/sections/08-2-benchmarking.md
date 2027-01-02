## 8.2 Internal and external benchmarking

### 8.2.1 Compare yourself, with whom?

An isolated number says almost nothing: is a return rate of 6.3% good? You only know **by comparing it**. *Benchmarking* means seeing where you stand relative to reference points. There are three kinds.

- **Internal**: compare parts of the company with one another (channels, categories, periods). The definitions are the same and the data are close at hand: it is the most **reliable** comparison.
- **External, by industry**: compare with industry statistics (median, quartiles). It places the company in its market, but the definitions and the scopes are rarely identical.
- **Competitive or functional**: compare with a specific competitor, or with the best practice for a function (logistics, for example), even outside the industry. It is richer and harder: the data are missing.

### 8.2.2 Internal benchmarking

Comparing the **channels** with one another reveals differences in behavior without any assumption about the outside world.

```python
a = l25.copy()
orders25 = orders[orders["year"] == 2025]
internal = a.groupby("channel").agg(revenue=("amount", "sum"), margin=("margin", "sum"),
                                    lines=("line_id", "size"), returns=("returned", "sum"))
internal["orders"] = orders25.groupby("channel").size()
internal["average order value"] = (internal["revenue"] / internal["orders"]).round(1)
internal["margin rate %"] = (internal["margin"] / (internal["revenue"] / 1.2) * 100).round(1)
internal["return rate %"] = (internal["returns"] / internal["lines"] * 100).round(1)
print(internal[["average order value", "margin rate %", "return rate %"]].to_string())
```
<!--output-->
```text
         average order value  margin rate %  return rate %
channel                                                   
Shop                   103.1           38.0            3.3
Social                 102.4           38.1            6.9
Website                101.6           37.9            8.8
```

**Reading the result.** The three channels have almost the same average order value (from \$101.6 to \$103.1) and the same margin rate (from 37.9% to 38.1%), but **very different return rates**: 3.3% in the Shop, 6.9% on Social, 8.8% on the Website. The internal comparison points straight to the place to look.

In the same way, you can compare **categories** (margin rate, return rate) or **months** (a seasonal index). The rule is to compare what is **comparable**: the average order value of one channel with another, yes; December's revenue with February's, not without correcting for seasonality (chapter 5).

```python
cat = a.groupby("category").agg(revenue=("amount", "sum"), margin=("margin", "sum"),
                                lines=("line_id", "size"), returns=("returned", "sum"))
cat["margin rate %"] = (cat["margin"] / (cat["revenue"] / 1.2) * 100).round(1)
cat["return rate %"] = (cat["returns"] / cat["lines"] * 100).round(1)
print(cat[["margin rate %", "return rate %"]].sort_values("return rate %").to_string())
```
<!--output-->
```text
            margin rate %  return rate %
category                                
Stationery           36.9            6.0
Cookware             37.3            6.2
Décor                39.7            6.3
Bath                 35.1            6.3
Home                 37.9            6.3
Garden               38.3            6.6
```

**Reading the result.** The margin rate varies from 35.1% (Bath) to 39.7% (Décor), whereas the return rates of the categories are almost identical (from 6.0% to 6.6%): the difference in returns comes from the **channel**, not from the category.

### 8.2.3 External benchmarking: the industry's numbers

The file `industry_benchmark.csv` gives, for twelve indicators, the industry **median** and its two **quartiles**: a quarter of the companies are below the first quartile, a quarter above the third, half in between. **These numbers are fictitious.** We calculate the shop's indicators for 2025 with the same definition as the file (the chapter's `shop_indicators` function), then we **position** them.

```python
ind = O.shop_indicators(D, 2025)
pos = O.position(ind, industry)
view = pos[["indicator", "value", "industry_median", "quartile_1", "quartile_3", "std_gap",
            "verdict"]].copy()
view[["value", "std_gap"]] = view[["value", "std_gap"]].round(2)
print(view.to_string(index=False))
```
<!--output-->
```text
                        indicator  value  industry_median  quartile_1  quartile_3  std_gap             verdict
   Gross margin rate (before tax)  37.96             38.0        33.0        42.0    -0.01 close to the median
              Return rate (lines)   6.29              5.5         3.5         8.5     0.21 close to the median
              Average order value 102.33             92.0        70.0       118.0     0.29           favorable
          Website conversion rate   4.78              2.6         1.8         3.8     1.47           favorable
         Website share of revenue  46.63             35.0        20.0        50.0     0.52             neutral
    Inventory turnover (per year)   4.23              4.2         3.0         5.8     0.01 close to the median
                    Stockout rate   7.36              4.0         2.0         7.0     0.91         unfavorable
               On-time deliveries  73.47             92.0        86.0        96.0    -2.50         unfavorable
        Customer acquisition cost 115.37             18.0        11.0        27.0     8.21         unfavorable
    Customers active at 12 months  64.58             42.0        30.0        55.0     1.22           favorable
Staff costs as a share of revenue  12.78             24.0        19.0        29.0    -1.51           favorable
```

**Reading the result.** Four indicators are favorable (average order value, website conversion, active customers, staff costs), three are close to the median (margin, returns, turnover), one is neutral (Website share), and three are unfavorable: the stockout rate, on-time deliveries, and the acquisition cost. The largest gaps are those of the **acquisition cost** (+8.2 standard deviations) and **on-time deliveries** (−2.5), then, tied, the **staff costs** (−1.5) and **conversion** (+1.5): values this extreme are suspicious before they are spectacular (8.2.5).

For each indicator, we read three things: **where** the shop stands (below the first quartile, within the range, above the third), **by how much** (the **standardized gap**: the gap to the median divided by a robust standard deviation, estimated by the interquartile range divided by 1.349; a gap of 1 means "one standard deviation above the median"), and **in which direction** it is good or bad. The direction is essential: a return rate **lower** than the median is favorable, a **lower** conversion is unfavorable, and the Website's share of revenue is a matter of **strategy**, neither good nor bad.

The missing indicator is the **email unsubscribe rate**: we have no data on unsubscribes, and this is a good example of a comparison that is **impossible** for want of a measurement. We do not make it up.

### 8.2.4 Reading a positioning

A table of a dozen rows is hard to read; a figure helps. The "radar" chart (spider web) is popular but misleading: the order of the axes changes the shape, and the areas have no meaning. We prefer an **interquartile band** per indicator, with the shop's value as a dot.

```python hide
O.positioning_figure("ch08-positioning.png", pos)
```
<!--output-->
```text
figure: ch08-positioning.png
```

![Positioning of the shop relative to the industry: for each indicator, the blue band is the industry's interquartile range (from the first to the third quartile), the gray line is the median, and the dot is the shop's value, green if favorable, red if unfavorable, orange if neutral, blue if close to the median. The acquisition cost, far too large for the scale, is brought back to the edge of the figure: its real gap is given in the table.](figures/ch08-positioning.png)

### 8.2.5 Comparability: three "gaps" that are gaps in definition

Before concluding that the shop is "very good" or "very bad" on an indicator, you must check that you are **comparing the same thing**. Three indicators in the table above are suspicious.

- The **customer acquisition cost**: the shop calculated it by dividing the **whole** marketing budget (including loyalty actions and emails to existing customers) by the number of **new** customers who signed up during the year. The industry may calculate it by paid channel, or on the customers **actually acquired** through advertising. The numerator and the denominator are not the same. (Exercise 8.8 in the workbook shows that a narrower definition does not, for all that, bring the number closer to the median: a gap can be **both** partly artificial and partly real.)
- **On-time deliveries**: the proportion depends on the **promised time**. The shop promises six days; a competitor that promises ten days will be "on time" more often, without delivering any faster.
- **Staff costs as a share of revenue**: the shop's income statement contains only its own salaries, whereas an industry number generally includes all of a company's staff costs, warehouse and head office included.

```python
view2 = pos.set_index("indicator")[["value", "industry_median"]].round(1)
view2["ratio to the median"] = (view2["value"] / view2["industry_median"]).round(2)
print(view2.loc[["Customer acquisition cost", "On-time deliveries",
                 "Staff costs as a share of revenue"]].to_string())
```
<!--output-->
```text
                                   value  industry_median  ratio to the median
indicator                                                                     
Customer acquisition cost          115.4             18.0                 6.41
On-time deliveries                  73.5             92.0                 0.80
Staff costs as a share of revenue   12.8             24.0                 0.53
```

**Reading the result.** The acquisition cost is **6.4 times** the industry median, on-time deliveries 80% of the median, staff costs 53%. These are the three indicators furthest from it, and they are also three indicators whose **definition** differs: before concluding that there is a problem (or a feat), the definition has to be aligned.

Other checks are systematic: the **period** (twelve rolling months or a calendar year?), the **size** (a shop with a few hundred thousand dollars of revenue compares poorly with a chain), the **scope** (all channels or only the web?), and the **source** (who produced the industry's numbers, on which sample?).

### 8.2.6 What should you do about a gap with the industry?

A gap with the industry is a **question**, not a verdict. Three filters, in order.

1. **Is it comparable?** If the definition differs, correct the definition before worrying.
2. **Does it matter, and in which direction?** An unfavorable gap of a fraction of a standard deviation on a secondary indicator does not deserve an action. An unfavorable gap of more than one standard deviation on a central indicator does.
3. **Can you act on it?** Then move on to the tools of chapter 7: break down, form hypotheses, test.

```python
priority = pos[pos["verdict"] == "unfavorable"].assign(size=lambda d: d["std_gap"].abs())
priority = priority.sort_values("size", ascending=False)
print(priority[["indicator", "std_gap", "position"]].round(2).to_string(index=False))
```
<!--output-->
```text
                indicator  std_gap               position
Customer acquisition cost     8.21 above the 3rd quartile
       On-time deliveries    -2.50 below the 1st quartile
            Stockout rate     0.91 above the 3rd quartile
```

**Reading the result.** The three unfavorable gaps are the acquisition cost (8.21 standard deviations), on-time deliveries (−2.50), and the stockout rate (0.91). The first two are the ones whose definition is suspicious (8.2.5); the third, **7.4%** of product-days out of stock against a median of 4.0% and a third quartile of 7.0%, is the least suspicious (even though it is measured only on the twenty products whose stock is tracked), and it agrees with the finding of chapter 7 (stockouts concentrated in November and December). It is the natural candidate for a deeper analysis.

This list ranks the **unfavorable** gaps, but it does not take comparability into account: it is up to you to set aside those that come from a different definition (8.2.5) before turning them into an action plan.

> ⚠️ **Pitfall.** "Being at the median" is not a goal. A shop may have good strategic reasons to be **above** the industry on one indicator (faster delivery that costs more) and **below** it on another. Benchmarking **informs** choices, it does not **replace** them.

### 8.2.7 Comparing yourself with yourself over time

The most honest reference is still **yourself last year**: same definition, same scope. We compare the 2025 indicators with those of 2024 (when the data exist for both years).

```python
i24, i25 = O.shop_indicators(D, 2024), O.shop_indicators(D, 2025)
evo = i24.merge(i25, on=["indicator", "direction"], suffixes=(" 2024", " 2025")).dropna()
evo["change %"] = (evo["value 2025"] / evo["value 2024"] - 1).mul(100).round(1)
evo["reading"] = np.where(evo["direction"] == 0, "neutral",
                          np.where(np.sign(evo["change %"]) * evo["direction"] > 0, "favorable",
                                   "unfavorable"))
print(evo[["indicator", "value 2024", "value 2025", "change %",
           "reading"]].round(1).to_string(index=False))
```
<!--output-->
```text
                        indicator  value 2024  value 2025  change %     reading
   Gross margin rate (before tax)        36.2        38.0       4.9   favorable
              Return rate (lines)         5.8         6.3       7.8 unfavorable
              Average order value        98.9       102.3       3.5   favorable
         Website share of revenue        42.2        46.6      10.4     neutral
    Inventory turnover (per year)         4.3         4.2      -1.9 unfavorable
               On-time deliveries        73.6        73.5      -0.1 unfavorable
        Customer acquisition cost        90.1       115.4      28.1 unfavorable
    Customers active at 12 months        64.8        64.6      -0.4 unfavorable
Staff costs as a share of revenue        13.1        12.8      -2.4   favorable
```

**Reading the result.** The margin rate improves from 36.2% to 38.0% (+1.8 points, that is, +4.9% in relative terms) and the average order value from \$98.9 to \$102.3 (+3.5%); the Website's share gains more than four points. But the return rate **gets worse** (from 5.8% to 6.3%, and more than half of this rise comes from the growing weight of the Website, where returns are more frequent), the **acquisition cost** rises by 28% (from \$90 to \$115), and on-time deliveries **stagnate** (73.6%, then 73.5%). The table labels the slightest decline "unfavorable": changes of −0.1% or −0.4% are only noise. Unlike the gap with the industry, this rise in the acquisition cost is a comparison with **the same definition**: it is a signal to take seriously, far more than the difference in level with an industry median.

```python hide
rt = lg.groupby(["year", "channel"])["returned"].agg(["mean", "size"]).unstack()
weights = rt["size"].div(rt["size"].sum(axis=1), axis=0)
year_rate = (weights * rt["mean"]).sum(axis=1)
mix_effect = (weights.loc[2025] * rt["mean"].loc[2024]).sum() - year_rate[2024]
assert 0.5 < mix_effect / (year_rate[2025] - year_rate[2024]) < 0.7
```

An indicator that **gets worse** while it is "good" relative to the industry calls for vigilance; an indicator that is "bad" but **improving** calls for monitoring rather than an emergency plan. Position (the industry) and trajectory (yourself) are read **together**.

### 8.2.8 A benchmark dashboard

A comparison that is never repeated is useless. Turn it into a simple **dashboard**, updated every quarter, with **five columns**: the indicator (and its written definition), the shop's value, the reference (industry, previous year), the verdict (favorable, unfavorable, close, neutral), and the **owner** of the indicator, the person who answers for it. Two rules keep it useful: **few** indicators (eight to twelve, as here) so that people really read them, and a periodic **review** of the definitions, because an indicator whose definition drifts silently makes every comparison wrong.

### 8.2.9 Best practices and limits

- **Write down the definitions** of each indicator (numerator, denominator, period, scope) before comparing.
- **Compare distributions**, not just averages: the median and the quartiles tell you where you stand among the others.
- **Keep the internal comparison** as the main reference: it is the most reliable and the most actionable.
- **Date** the external numbers and cite their source; when in doubt, ask for the definition.
- **Limits**: industry statistics lump together very different companies; a comparison at one point in time says nothing about the **trajectory**; and a "better" indicator is not always a **cause** of better results.

> ✅ **Key takeaways.** Compare **internally** first, then with the **industry** and its quartiles. Read the position, the **standardized gap**, and the **direction**. Before concluding, check that you are comparing the **same definition**, the same period, and the same scope: several "gaps" come from the definition, not from performance.

> 📒 **Practice.** Workbook, chapter 8: application 8.5 and exercises 8.7 to 8.9.
