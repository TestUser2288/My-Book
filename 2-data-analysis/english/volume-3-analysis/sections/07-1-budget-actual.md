## 7.1 Budget versus actual

### 7.1.1 One variance, three readings

The budget is a **hypothesis in figures** about the coming year; the actual is what happened. The **variance** is the difference between them, and we read it in three ways.

- **Absolute**: actual minus budget, in dollars. This is what weighs on the operating income.
- **Relative**: the variance divided by the budget, as a percentage. This is what lets us compare a big line with a small one.
- **Favorable or unfavorable**: the **direction** matters as much as the sign. Revenue above budget is favorable; **costs** above budget are unfavorable. A variance table mixes the two: each line must be labeled.

> ⚠️ **Pitfall.** Writing "+3.6%" without saying "of revenue" or "compared with the budget" says nothing: a variance has meaning only with its **basis of comparison** and its **measure**.

Here is the shop's overall variance, for revenue and for gross margin.

```python
tot = bud[["revenue_budget", "revenue_actual", "margin_budget", "margin_actual"]].sum()
variance = pd.DataFrame({"budget": [tot["revenue_budget"], tot["margin_budget"]],
                         "actual": [tot["revenue_actual"], tot["margin_actual"]]},
                         index=["revenue", "gross margin"])
variance["variance"] = variance["actual"] - variance["budget"]
variance["variance %"] = (variance["variance"] / variance["budget"] * 100).round(1)
print(variance.round({"budget": 0, "actual": 0, "variance": 0, "variance %": 1}).to_string())
```
<!--output-->
```text
                 budget     actual  variance  variance %
revenue       1278700.0  1324764.0   46064.0         3.6
gross margin   385955.0   419017.0   33062.0         8.6
```

**Reading the result.** Revenue is \$46,064 above budget (+3.6%) and margin \$33,062 above (+8.6%): relative to the budget, margin is ahead by **more** than revenue, which will need explaining (7.2 and 7.3).

### 7.1.2 The variance table: where are they?

An overall variance does not say **where** to look. We split it along the dimensions of the budget: here, category and channel. The cross table of relative revenue variances gives a first map.

```python
cells = bud.groupby(["category", "channel"])[["revenue_budget", "revenue_actual"]].sum()
rel = ((cells["revenue_actual"] / cells["revenue_budget"] - 1) * 100).unstack().round(1)
print(rel.to_string())
```
<!--output-->
```text
channel     Shop  Social  Website
category                         
Bath        -7.6    14.2     20.8
Cookware    -7.3     3.8     16.0
Décor      -10.3    -2.5      2.7
Garden      -3.8    12.4     21.3
Home        -5.0     5.3     12.7
Stationery  -6.1    -4.7     19.9
```

**Reading the result.** The Shop column is negative for every category (from −3.8% to −10.3%); the Website column is positive for every category (from +2.7% to +21.3%). Décor and Stationery are behind on two channels out of three (Shop and Social). The variances therefore follow the **channel** far more than the category.

We read the map in two passes: first by **row** (a category ahead everywhere?), then by **column** (a channel behind everywhere?). A map in which a channel's column has the same sign from top to bottom suggests a **channel** cause; a uniform row suggests a **product** cause. Here, the variances by channel are clearer than the variances by category:

```python
by_channel = bud.groupby("channel")[["revenue_budget", "revenue_actual", "margin_budget",
                                     "margin_actual"]].sum()
by_channel["revenue var."] = by_channel["revenue_actual"] - by_channel["revenue_budget"]
by_channel["revenue var. %"] = (by_channel["revenue var."] / by_channel["revenue_budget"] * 100).round(1)
by_channel["margin var. %"] = ((by_channel["margin_actual"] / by_channel["margin_budget"] - 1) * 100).round(1)
print(by_channel[["revenue var.", "revenue var. %", "margin var. %"]].round(1).to_string())
```
<!--output-->
```text
         revenue var.  revenue var. %  margin var. %
channel                                             
Shop         -38812.9            -6.5           -2.2
Social         7613.7             5.5           11.8
Website       77262.9            14.3           19.8
```

**Reading the result.** The Shop is at −\$38,813 (−6.5%) in revenue and −2.2% in margin; the Website at +\$77,263 (+14.3%) and +19.8%; Social at +\$7,614 (+5.5%) and +11.8%. The total variance of +\$46,064 is the sum of a **shortfall** of \$38.8 thousand and a **surplus** of \$84.9 thousand: exactly the pitfall of variances that offset each other (7.1.4).

### 7.1.3 Materiality: not every variance deserves an explanation

Across 216 budget lines (twelve months, six categories, three channels), there will always be large relative variances in both directions: the lines are **small** (a few thousand dollars) and chance jostles them. Explaining each one would be exhausting and misleading: you would be inventing a story for noise. So we set a **materiality threshold**: we explain only the variances that are both **large in relative terms** and **large in dollars**, at the **right level of detail**.

```python
bud["rev_var"] = bud["revenue_actual"] - bud["revenue_budget"]
bud["rev_var_pct"] = bud["rev_var"] / bud["revenue_budget"] * 100
fine = bud[(bud["rev_var_pct"].abs() > 10) & (bud["rev_var"].abs() > 800)]
print("monthly grain:", len(bud), "lines;", len(fine), "exceed 10% and $800")
cel = bud.groupby(["category", "channel"])[["revenue_budget", "revenue_actual"]].sum()
cel["variance"] = cel["revenue_actual"] - cel["revenue_budget"]
cel["variance %"] = (cel["variance"] / cel["revenue_budget"] * 100).round(1)
mat = cel[(cel["variance %"].abs() > 5) & (cel["variance"].abs() > 3000)].sort_values("variance")
print("annual grain:", len(cel), "lines;", len(mat), "exceed 5% and $3,000:")
print(mat[["variance", "variance %"]].round(1).to_string())
```
<!--output-->
```text
monthly grain: 216 lines; 79 exceed 10% and $800
annual grain: 18 lines; 9 exceed 5% and $3,000:
                    variance  variance %
category   channel                      
Décor      Shop     -12833.4       -10.3
Cookware   Shop      -7730.7        -7.3
Bath       Shop      -4019.1        -7.6
Garden     Social     4280.3        12.4
Stationery Website    4501.3        19.9
Bath       Website    9479.2        20.8
Cookware   Website   15079.7        16.0
Home       Website   15912.4        12.7
Garden     Website   29138.6        21.3
```

The threshold is a **choice**, to be written down and justified. Too low, it drowns the analyst; too high, it lets a growing problem through. And the **grain** matters: at the monthly level, more than a third of the lines exceed 10% and \$800, and most of them have no story of their own to tell, whereas at the annual level nine lines out of eighteen remain, with a sign that is **consistent by channel** (every Shop line retained is behind, every Website line ahead).

### 7.1.4 Three pitfalls when reading variances

**Variances that offset each other.** A total variance close to zero can hide large variances of opposite signs. Here, the revenue variances of the Shop and of the Website go in opposite directions; the total (+3.6%) is the sum of a shortfall and a surplus. Looking only at the total, you would see nothing.

**An unrealistic budget.** An unfavorable variance can come from a **badly built** budget, not from poor performance. This budget was made by raising each line of 2024 by a growth coefficient that depends on the category but **not on the channel**. What were the channels doing before 2025? If the Website is rising and the Shop is already falling, the same coefficient for both is a **fragile** assumption.

```python
orders_year = orders.groupby(["year", "channel"]).size().unstack()
change = (orders_year.pct_change() * 100).round(1).loc[[2024, 2025]]
print("yearly change in the number of orders (%):")
print(change.to_string())
```
<!--output-->
```text
yearly change in the number of orders (%):
channel  Shop  Social  Website
year                          
2024     -5.1     5.8     19.7
2025     -3.1     9.6     18.9
```

**Reading the result.** The Shop's orders have been **falling** for two years (−5.1% in 2024, −3.1% in 2025), while the Website's are growing by almost 20% a year. A budget that applies the same growth to every channel is betting against this trend: we will check it in 7.3.

**Periods that do not match.** Comparing a budgeted month with an actual month assumes that both cover the same thing: the same number of days, of Saturdays, the same holidays. **Monthly** variances are far more volatile than the **cumulative** variance since January: a variance of +11% in July is not a signal, it is one month.

```python
monthly = bud.groupby("month")[["revenue_budget", "revenue_actual"]].sum()
monthly["variance %"] = ((monthly["revenue_actual"] / monthly["revenue_budget"] - 1) * 100).round(1)
running = monthly[["revenue_budget", "revenue_actual"]].cumsum()
monthly["cumulative %"] = ((running["revenue_actual"] / running["revenue_budget"] - 1) * 100).round(1)
print(monthly[["variance %", "cumulative %"]].T.to_string())
```
<!--output-->
```text
month          1    2    3    4    5    6     7    8    9    10   11   12
variance %    9.6  5.5 -3.5  6.0 -7.9 -3.3  11.0  3.7  4.6  9.9  1.4  7.5
cumulative %  9.6  7.7  3.4  4.1  1.1  0.2   1.9  2.1  2.4  3.2  3.0  3.6
```

**Reading the result.** The monthly variance ranges from −7.9% (May) to +11.0% (July), while the **cumulative** variance settles down: it goes from +9.6% in January to +0.2% in June, then climbs back toward +3.6% in December. A single month means almost nothing; the trajectory is what informs you.

> ✅ **Key takeaways.** A variance is read with its **measure**, its **basis**, and its **direction**; we split it by dimension to know where to look; we **set a threshold** so as not to explain noise; and we watch out for three things: offsetting variances, a fragile budget, and periods that cannot be compared.

> 📒 **Practice.** Workbook, chapter 7: application 7.1 and exercises 7.1 to 7.3.
