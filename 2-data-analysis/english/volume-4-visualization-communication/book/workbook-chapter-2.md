# Chapter 2: Dashboards — exercises and applications

> 🧭 **This workbook chapter** goes with chapter 2 of the book. It contains **eight guided applications** (star schema, measures, a Tableau-style worksheet, a page with a date parameter, contrast, DAX equivalents, row-level security, choosing a tool) and **twelve exercises** of increasing difficulty (⭐ think, ⭐⭐ think then compute, ⭐⭐⭐ a more open study), all with **solutions** at the end of the chapter. The data are **simulated**. Power BI, Tableau, Looker, Metabase, Superset, and Qlik are **not run**: everything that is checked here is checked with pandas and SQL. The file is **self-contained**: a single cell reloads everything.

```python
import os, sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import tools_ch02 as O
d = O.load(os.environ["DATA"])
star = O.star_schema(d)
facts = star["fact_sales"]
sales = d["sales"]
v25 = sales[sales["year"] == 2025]
weekly = O.weekly_series(d)
print(len(facts), "fact rows |", len(weekly), "weeks |", f"2025 revenue: ${v25['amount'].sum():,.0f}")
```
<!--output-->
```text
83905 fact rows | 157 weeks | 2025 revenue: $1,324,764
```

## Applications

### Application 2.1 — The star schema and its check (section 2.1.2)

**Goal.** Check a star schema, see what happens when it breaks, and measure the effect of a key that is not unique.

**Step 1: the basic check.** The row counts, the uniqueness of the keys, and the orphan rows of each dimension.

```python
print(O.check_star(star).to_string(index=False))
```
<!--output-->
```text
   dimension  rows  unique_key  orphan_facts
    dim_date  1096        True             0
 dim_product   120        True             0
dim_customer  6000        True             0
 dim_channel     3        True             0
```

**Step 2: a dimension with missing rows.** We remove three products from the dimension (the top three by revenue in 2025: 86, 87, and 82) and look at what becomes of the check, then at what would be lost by a dashboard whose join **keeps only the matches**.

```python
dim_cut = star["dim_product"][~star["dim_product"]["product_id"].isin([86, 87, 82])]
star_2 = {**star, "dim_product": dim_cut}
print(O.check_star(star_2).query("dimension == 'dim_product'").to_string(index=False))
kept = facts.merge(dim_cut[["product_id"]], on="product_id", how="inner")
before, after = facts["amount"].sum(), kept["amount"].sum()
print(f"revenue before: ${before:,.0f} | after an inner join: ${after:,.0f}"
      f" | lost: ${before - after:,.0f}")
```
<!--output-->
```text
  dimension  rows  unique_key  orphan_facts
dim_product   117        True          3235
revenue before: $3,653,157 | after an inner join: $3,222,338 | lost: $430,819
```

**Step 3: the key that multiplies.** We link the facts to the dimension **by name** and check the total.

```python
dim_name = star["dim_product"][["product_id", "product_name"]]
by_name = (facts.merge(dim_name, on="product_id").drop(columns="product_id")
           .merge(dim_name.drop(columns="product_id"), on="product_name"))
print(len(facts), "->", len(by_name), "| revenue:",
      round(facts["amount"].sum()), "->", round(by_name["amount"].sum()))
print("names shared by more than one product:",
      int((dim_name.groupby("product_name").size() > 1).sum()),
      "out of", dim_name["product_name"].nunique())
```
<!--output-->
```text
83905 -> 167810 | revenue: 3653157 -> 7306315
names shared by more than one product: 60 out of 60
```

**Reading the result.** The three products removed leave **3,235 orphan rows**: an inner join would make them disappear, and the dashboard would lose **\$430,819** of revenue without any message. Conversely, joining by name **doubles** the total (\$3,653,157 becomes \$7,306,315) because each of the 60 names is shared by two products. Both mistakes have the same remedy: check the row counts and the uniqueness of the keys **before** you calculate.

**To conclude.** Write in two sentences what you would tell the owner if the total on the page did not match the total in the accounts: the first three questions to ask about the model.

### Application 2.2 — Measures, ratios, and totals (section 2.1.3)

**Goal.** Write a single "measure" function, apply it in several filter contexts, and check when a total is the sum of the rows.

**Step 1: one recipe, several contexts.** The function returns the revenue, the distinct orders, the average order value, and the margin rate **for the rows it is given**.

```python
def measures(t):
    rev, n = t["amount"].sum(), t["order_id"].nunique()
    return pd.Series({"revenue": rev, "orders": n, "order_value": rev / n,
                      "margin_rate": t["margin_before_tax"].sum() / (rev / 1.2)})
contexts = {"all": v25, "Website": v25[v25["channel"] == "Website"],
            "Garden": v25[v25["category"] == "Garden"],
            "Garden on the Website": v25[(v25["category"] == "Garden")
                                         & (v25["channel"] == "Website")]}
print(pd.DataFrame({k: measures(t) for k, t in contexts.items()}).T.round(4))
```
<!--output-->
```text
                          revenue   orders  order_value  margin_rate
all                    1324763.72  12946.0     102.3300       0.3796
Website                 617715.45   6078.0     101.6314       0.3788
Garden                  353954.64   4315.0      82.0289       0.3827
Garden on the Website   166201.16   1991.0      83.4762       0.3831
```

**Step 2: additive or not?** We compare the total with the **sum of the rows** of a pivot table, by channel and then by category.

```python
total = measures(v25)
for dim in ["channel", "category"]:
    tab = v25.groupby(dim).apply(measures)
    print(dim, "| orders: total", int(total["orders"]), "vs sum of the rows", int(tab["orders"].sum()),
          "| revenue: total", round(total["revenue"]), "vs sum", round(tab["revenue"].sum()))
```
<!--output-->
```text
channel | orders: total 12946 vs sum of the rows 12946 | revenue: total 1324764 vs sum 1324764
category | orders: total 12946 vs sum of the rows 25163 | revenue: total 1324764 vs sum 1324764
```

**Step 3: averaging a ratio.** We compare the **overall** margin rate with the **mean** of the category rates, then with the mean **weighted** by revenue.

```python
tab = v25.groupby("category").apply(measures)
print("overall:", round(measures(v25)["margin_rate"], 4),
      "| simple mean:", round(tab["margin_rate"].mean(), 4),
      "| mean weighted by revenue:",
      round(np.average(tab["margin_rate"], weights=tab["revenue"]), 4))
```
<!--output-->
```text
overall: 0.3796 | simple mean: 0.3753 | mean weighted by revenue: 0.3796
```

**Reading the result.** The order value for Garden (\$82.03) is lower than the shop's (\$102.33) because the measure divides the revenue **of Garden** by the orders that **contain** Garden products: a filter context changes the scope of the count, not only the sum. The number of orders is **additive over channels** (each order has a single channel: 12,946 on both sides) but **not over categories** (25,163 against 12,946). Finally, the mean of the margin rates weighted by revenue gives back exactly the overall rate (37.96%), while the simple mean strays from it (37.53%): "sum over sum" **is** a weighted mean.

**To conclude.** One of the two dimensions (channel or category) makes the count of orders additive, the other does not: which one, and why? What does that change for the total of a pivot table?

### Application 2.3 — A Tableau-style worksheet (section 2.2)

**Goal.** Reproduce table calculations and a level of detail expression in pandas.

**Step 1: shares of the row and of the total.** Revenue by category and by channel, then two "percents of total": within the category (each row sums to 100%) and within the whole.

```python
f = v25.pivot_table(index="category", columns="channel", values="amount", aggfunc="sum")
share_category = f.div(f.sum(axis=1), axis=0) * 100
share_whole = f / f.to_numpy().sum() * 100
print("share of each channel within the category (%)\n", share_category.round(1))
print("share of the whole (%), sum =", round(share_whole.to_numpy().sum(), 1),
      "\n", share_whole.round(1))
```
<!--output-->
```text
share of each channel within the category (%)
 channel     Shop  Social  Website
category                         
Bath        41.4    11.6     46.9
Cookware    42.2    10.8     47.0
Décor       43.2    10.8     45.9
Garden      42.1    10.9     47.0
Home        42.4    11.4     46.2
Stationery  41.8    10.3     47.9
share of the whole (%), sum = 100.0 
 channel     Shop  Social  Website
category                         
Bath         3.7     1.0      4.2
Cookware     7.4     1.9      8.3
Décor        8.4     2.1      9.0
Garden      11.3     2.9     12.5
Home         9.7     2.6     10.6
Stationery   1.8     0.4      2.0
```

**Step 2: rank and moving average.** The rank of the categories **within each channel**, then, for the Website channel, the four-week moving average.

```python
print(f.rank(ascending=False).astype(int))
web = sales[sales["channel"] == "Website"]
web = web.assign(wk=web["order_date"].dt.to_period("W-SUN").dt.start_time)
web_weekly = web.groupby("wk")["amount"].sum()
print(pd.DataFrame({"week": web_weekly.tail(4),
                    "moving average 4": web_weekly.rolling(4).mean().tail(4)}).round(0))
```
<!--output-->
```text
channel     Shop  Social  Website
category                         
Bath           5       5        5
Cookware       4       4        4
Décor          3       3        3
Garden         1       1        1
Home           2       2        2
Stationery     6       6        6
               week  moving average 4
wk                                   
2025-12-08  20293.0           18881.0
2025-12-15  20888.0           20545.0
2025-12-22  21582.0           21367.0
2025-12-29   4581.0           16836.0
```

**Step 3: a FIXED level of detail.** The total of each customer, then the number of customers who spend more than \$1,000, by the channel where they spent the most.

```python
cust_channel = v25.groupby(["customer_id", "channel"])["amount"].sum().reset_index()
cust_total = cust_channel.groupby("customer_id")["amount"].transform("sum")
main = (cust_channel.loc[cust_channel.groupby("customer_id")["amount"].idxmax()]
        .assign(total=lambda t: cust_total.loc[t.index]))
big = main[main["total"] > 1000]
print(len(big), "customers above $1,000 out of", len(main))
print(big["channel"].value_counts().to_string())
```
<!--output-->
```text
204 customers above $1,000 out of 3875
channel
Website    113
Shop        82
Social       9
```

**Reading the result.** The split between channels is almost the same in every category (the website accounts for 45.9% to 47.9% of each) and the **rank** of the categories is identical in the three channels: the channel does not explain the differences between categories. An absence of difference is a result: a chart broken down by channel would bring the owner nothing. Note also the last row of step 2: the week of December 29 is **incomplete** (three days), its moving average collapses, and an automatic page must **exclude** incomplete weeks. Finally, 204 customers out of 3,875 spent more than \$1,000 in 2025, mostly through the website (113) and the shop (82).

**To conclude.** For each calculation in steps 1 to 3, say whether it is a **table calculation** (depends on the displayed structure) or a **level of detail** expression (independent of it).

### Application 2.4 — The owner's page for any week (section 2.3.3)

**Goal.** Give the page a **parameter**: a function that returns the numbers of a given week and its alerts.

**Step 1: the function.** For each week: the revenue, its change on last year, and, for the two alert metrics, the value, the usual level, and the status.

```python
def cards(week):
    t = pd.Timestamp(week)
    k, _ = O.week_kpis(d, t)
    tw, ly = k["this_week"], k["last_year"]
    out = {"revenue ($ thousand)": tw["revenue"] / 1000,
           "revenue change": tw["revenue"] / ly["revenue"] - 1}
    for name, side in [("on_time", "low"), ("stockout", "high")]:
        m, low, high = O.limits(weekly[name], t)
        out[name] = tw[name]; out[name + " usual"] = m
        out[name + " alert"] = int(tw[name] < low if side == "low" else tw[name] > high)
    return pd.Series(out)
weeks = ["2025-06-23", "2025-09-01", "2025-11-24", "2025-12-01",
         "2025-12-08", "2025-12-15", "2025-12-22"]
print(pd.DataFrame({s: cards(s) for s in weeks}).round(3).to_string())
```
<!--output-->
```text
                      2025-06-23  2025-09-01  2025-11-24  2025-12-01  2025-12-08  2025-12-15  2025-12-22
revenue ($ thousand)      23.958      27.166      39.551      46.088      39.088      42.729      44.168
revenue change            -0.115       0.151       0.170       0.293       0.037       0.129       0.349
on_time                    0.738       0.804       0.784       0.749       0.490       0.462       0.445
on_time usual              0.748       0.782       0.783       0.783       0.786       0.775       0.763
on_time alert              0.000       0.000       0.000       0.000       1.000       1.000       1.000
stockout                   0.036       0.107       0.157       0.293       0.207       0.121       0.350
stockout usual             0.049       0.046       0.061       0.064       0.073       0.079       0.084
stockout alert             0.000       0.000       0.000       1.000       0.000       0.000       1.000
```

**Step 2: the sentences.** An alert is useful only if it is read: we turn it into a sentence.

```python
def sentence(s):
    c = cards(s)
    msgs = []
    if c["on_time alert"]:
        msgs.append(f"on-time deliveries: {c['on_time']:.0%} (usual {c['on_time usual']:.0%})")
    if c["stockout alert"]:
        msgs.append(f"stockouts: {c['stockout']:.0%} (usual {c['stockout usual']:.0%})")
    return f"week of {s}: " + ("; ".join(msgs) if msgs else "nothing to report")
for s in weeks:
    print(sentence(s))
```
<!--output-->
```text
week of 2025-06-23: nothing to report
week of 2025-09-01: nothing to report
week of 2025-11-24: nothing to report
week of 2025-12-01: stockouts: 29% (usual 6%)
week of 2025-12-08: on-time deliveries: 49% (usual 79%)
week of 2025-12-15: on-time deliveries: 46% (usual 77%)
week of 2025-12-22: on-time deliveries: 45% (usual 76%); stockouts: 35% (usual 8%)
```

**Reading the result.** The delivery alert goes off from the week of December 8 (49% against a usual 79%) and lasts at least three weeks. The stockout alert goes off earlier, in the week of December 1 (29% against 6%), goes quiet, then comes back in the week of December 22 (35% against 8%). In between, the 20.7% of the week of December 8 is no longer enough: the peak of December 1 has entered the 26 reference weeks and **widened the limits** (20.7% would have crossed the previous week's limit, 19.7%). A crisis that lasts ends up passing for the usual state of affairs. Conversely, the week of June 23 is **down** 11.5% on last year without any alert being raised: the page does not confuse a change in sales with something that is not working.

**To conclude.** Over these seven weeks, on what date does each alert go off? Which one could have warned the owner first, and how many weeks before the other?

### Application 2.5 — Contrast and readability (section 2.3.4)

**Goal.** Measure the contrast of a page's colors and correct those that fall short.

**Step 1: the measurement.** The contrast ratio between two colors; we apply it to the colors of the book's palette, on the white background of the cards and on the pink background of the alert area.

```python
def contrast(a, b="#ffffff"):
    def lum(h):
        c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
        return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    hi, lo = sorted([lum(a), lum(b)], reverse=True)
    return (hi + 0.05) / (lo + 0.05)
colors = {"blue": "#2a78d6", "orange": "#eb6834", "green": "#1baf7a", "red": "#e34948",
          "mid gray": "#898781", "text gray": "#52514e"}
tab = pd.DataFrame({"on white": {k: contrast(c) for k, c in colors.items()},
                    "on pink": {k: contrast(c, "#fdecec") for k, c in colors.items()}})
print(tab.round(2))
```
<!--output-->
```text
           on white  on pink
blue           4.42     3.87
orange         3.20     2.80
green          2.82     2.46
red            3.95     3.46
mid gray       3.59     3.14
text gray      7.94     6.95
```

**Step 2: the correction.** For the text colors below 4.5:1, we **darken** the color step by step until it reaches the threshold on the pink background.

```python
def darken(c, background, threshold=4.5):
    r, g, b = (int(c[i:i + 2], 16) for i in (1, 3, 5))
    while contrast(f"#{r:02x}{g:02x}{b:02x}", background) < threshold:
        r, g, b = int(r * 0.97), int(g * 0.97), int(b * 0.97)
    return f"#{r:02x}{g:02x}{b:02x}"
for name in ["green", "red", "mid gray"]:
    new = darken(colors[name], "#fdecec")
    print(name, colors[name], "->", new, round(contrast(new, "#fdecec"), 2))
```
<!--output-->
```text
green #1baf7a -> #107953 4.74
red #e34948 -> #c13c3c 4.62
mid gray #898781 -> #6c6a65 4.73
```

**Reading the result.** On a white background, only the text gray (7.94:1) reaches 4.5:1; the blue comes very close (4.42) and is suitable for lines. On the pink background of the alert area, **all** the bright colors are below 4.5:1. The green (2.82) and the orange (3.20) are **unusable for text**: keep them for fills accompanied by a label. The corrected colors are #107953 for the green (4.74), #c13c3c for the red (4.62), and #6c6a65 for the gray (4.73); this dark green and this dark red are those of the texts on the owner's page.

**To conclude.** Write the color rule that you would give to a team: for which elements (text, line, fill) is the threshold 4.5:1, and for which is it 3:1?

### Application 2.6 — From DAX to pandas (section 2.4.1)

**Goal.** Check in pandas what time comparison measures should display.

**Step 1: "year to date" and "same period last year".** A function that computes the total from January 1 up to a given day, applied to the ends of the quarters.

```python
def year_to_date(year, month_day):
    end = pd.Timestamp(f"{year}-{month_day}")
    t = facts[(facts["date"] >= f"{year}-01-01") & (facts["date"] <= end)]
    return t["amount"].sum()
ends = ["03-31", "06-30", "09-30", "12-31"]
tab = pd.DataFrame({"2024": [year_to_date(2024, m) for m in ends],
                    "2025": [year_to_date(2025, m) for m in ends]}, index=ends)
tab["growth"] = tab["2025"] / tab["2024"] - 1
print(tab.round(3).to_string())
```
<!--output-->
```text
             2024        2025  growth
03-31   225969.34   251608.69   0.113
06-30   522363.05   562391.37   0.077
09-30   798738.15   876963.34   0.098
12-31  1189461.17  1324763.72   0.114
```

**Step 2: the period mistake.** We compare the total to the end of September 2025 with the **annual** total of 2024, then with its total over the **same period**.

```python
c25 = year_to_date(2025, "09-30")
print("against the whole of 2024:", round(c25 / year_to_date(2024, "12-31") - 1, 3))
print("against the end of September 2024:", round(c25 / year_to_date(2024, "09-30") - 1, 3))
```
<!--output-->
```text
against the whole of 2024: -0.263
against the end of September 2024: 0.098
```

**Step 3: the equivalent of DIVIDE.** We compute the monthly growth of each product in 2025; when the previous month is zero, the division gives infinity, which we replace with a missing value.

```python
m = v25.pivot_table(index="product_id", columns="month", values="amount", aggfunc="sum", fill_value=0)
growth = (m / m.shift(1, axis=1) - 1).iloc[:, 1:]
print("divisions by zero:", int(np.isinf(growth.to_numpy()).sum()), "out of", growth.size, "cells")
growth = growth.replace([np.inf, -np.inf], np.nan)
print("defined growth rates:", int(growth.notna().to_numpy().sum()),
      "| median:", round(float(np.nanmedian(growth.to_numpy())), 3))
```
<!--output-->
```text
divisions by zero: 2 out of 1320 cells
defined growth rates: 1318 | median: 0.057
```

**Reading the result.** Over like periods, the growth of the year to date stays between +7.7% and +11.4% depending on the cutoff date; compared with the whole of 2024, it becomes −26.3%, an absurdity caused by the period. In the product × month grid, 2 divisions out of 1,320 cells hit a zero denominator: without replacement, these infinities would distort a mean or a chart. The median of the defined monthly growth rates is +5.7%.

**To conclude.** Write down what your page will display when the growth rate is not defined, and why this choice is a decision about a definition.

### Application 2.7 — Row-level security (section 2.4.3)

**Goal.** Build views by role, write the check that proves they are complete, and watch it detect a badly classified piece of data.

**Step 1: the permissions table and the view.** A dynamic role: the table says who sees which region.

```python
permissions = pd.DataFrame({
    "user": ["management"] * 4 + ["mgr_1", "mgr_3", "mgr_12", "mgr_12"],
    "region": ["Region 1", "Region 2", "Region 3", "Region 4",
               "Region 1", "Region 3", "Region 1", "Region 2"]})
def rows_with_region(dim_customer):
    return (facts[facts["date"] >= "2025-01-01"]
            .merge(dim_customer[["customer_id", "region"]], on="customer_id", how="left"))
f25 = rows_with_region(star["dim_customer"])
view = lambda u, t=f25: t[t["region"].isin(permissions.loc[permissions["user"] == u, "region"])]
print({u: round(view(u)["amount"].sum())
       for u in ["management", "mgr_1", "mgr_3", "mgr_12", "unknown"]})
```
<!--output-->
```text
{'management': 1324764, 'mgr_1': 511532, 'mgr_3': 537175, 'mgr_12': 641872, 'unknown': 0}
```

**Step 2: the check.** Two tests: management's view equals the total, and no row is "invisible" (no row without a region).

```python
def check(t, permissions):
    allowed = permissions.loc[permissions["user"] == "management", "region"]
    full_view = t[t["region"].isin(allowed)]
    return {"management view = total": bool(np.isclose(full_view["amount"].sum(), t["amount"].sum())),
            "rows without a region": int(t["region"].isna().sum())}
print(check(f25, permissions))
```
<!--output-->
```text
{'management view = total': True, 'rows without a region': 0}
```

**Step 3: badly classified data.** We erase the region of 60 customers (an unknown city), run the check again, then correct with an "Unclassified" region **that only management sees**.

```python
damaged = star["dim_customer"].copy()
damaged.loc[damaged.sample(60, random_state=3).index, "region"] = np.nan
f_damaged = rows_with_region(damaged)
hidden = f_damaged.loc[f_damaged["region"].isna(), "amount"].sum()
print("damaged:", check(f_damaged, permissions), f"| invisible revenue: ${hidden:,.0f}")
f_fixed = f_damaged.assign(region=f_damaged["region"].fillna("Unclassified"))
extra = pd.DataFrame({"user": ["management"], "region": ["Unclassified"]})
permissions_c = pd.concat([permissions, extra], ignore_index=True)
unclassified = f_fixed.loc[f_fixed["region"] == "Unclassified", "amount"].sum()
print("fixed:", check(f_fixed, permissions_c) | {"Unclassified revenue": round(unclassified)})
```
<!--output-->
```text
damaged: {'management view = total': False, 'rows without a region': 282} | invisible revenue: $12,368
fixed: {'management view = total': True, 'rows without a region': 0, 'Unclassified revenue': 12368}
```

**Reading the result.** With 60 badly classified customers, 282 fact rows (\$12,368) disappear from the views of **all** the managers, without any message: only the "rows without a region" check reveals it. The "Unclassified" region restores completeness, but it must be visible only to management (otherwise a manager would see customers who are not theirs), and it creates a **task**: classify these customers.

**To conclude.** Why must the "Unclassified" region be visible only to management? What would happen without the "rows without a region" test?

### Application 2.8 — Choosing a tool (section 2.5)

**Goal.** Weight criteria, then test the **robustness** of the ranking when the weights change.

**Step 1: the score.** Three fictional options scored from 1 to 5 on four criteria.

```python
scores = pd.DataFrame({"cost": [5, 2, 4], "ease": [4, 3, 2], "governance": [2, 5, 3],
                       "flexibility": [2, 4, 5]}, index=["A", "B", "C"])
weights = pd.Series({"cost": 3, "ease": 3, "governance": 2, "flexibility": 2})
print((scores @ weights).sort_values(ascending=False))
```
<!--output-->
```text
A    35
C    34
B    33
dtype: int64
```

**Step 2: random weights.** We draw 2,000 sets of weights at random (summing to 1) and count how often each option wins.

```python
rng = np.random.default_rng(7)
draws = rng.dirichlet(np.ones(4), 2000)
results = draws @ scores.to_numpy().T
winners = (pd.Series(np.array(scores.index)[results.argmax(axis=1)])
           .value_counts(normalize=True).sort_index())
print((winners * 100).round(1).to_string())
```
<!--output-->
```text
A    32.6
B    40.2
C    27.2
```

**Step 3: the weight that tips the balance.** We vary the weight of governance from 0 to 6, keeping the others, and note the first weight at which B becomes better than A.

```python
for g in range(0, 7):
    s = scores @ weights.mask(weights.index == "governance", g)
    print(g, s.idxmax(), s.round(0).to_dict())
```
<!--output-->
```text
0 A {'A': 31, 'B': 23, 'C': 28}
1 A {'A': 33, 'B': 28, 'C': 31}
2 A {'A': 35, 'B': 33, 'C': 34}
3 B {'A': 37, 'B': 38, 'C': 37}
4 B {'A': 39, 'B': 43, 'C': 40}
5 B {'A': 41, 'B': 48, 'C': 43}
6 B {'A': 43, 'B': 53, 'C': 46}
```

**Reading the result.** With the starting weights, A wins by a single point (35 against 34 and 33). Over 2,000 random sets of weights, **B wins 40.2%** of the time, A 32.6%, and C 27.2%: no option dominates, and B overtakes A as soon as governance weighs 3. The honest recommendation is therefore "the choice depends on how much governance matters", rather than "A is the best".

**To conclude.** Write a recommendation in three sentences that **quotes** the robustness of the ranking and not only the ranking.

## Exercises

### Exercise 2.1 ⭐ — Fact or dimension? (section 2.1.2)

For each of the following columns, say whether it belongs to the **fact table** or to a **dimension** (and which one): `quantity`, `category`, `amount`, `region`, `month`, `type` (physical or online), `purchase_cost`, `discount_pct`. A column may be ambiguous: justify in one sentence.

### Exercise 2.2 ⭐⭐ — A dimension that contains duplicates (section 2.1.2)

Ten duplicate rows are added to the customer dimension (the first ten customers, copied). **Before computing**, predict the number of fact rows and the gap in revenue after joining the facts to this dimension. Then check with pandas, and write the (one-line) check that would have flagged the problem.

### Exercise 2.3 ⭐ — Measure or calculated column? (section 2.1.3)

Classify each need, with a justification, as a **calculated column** or a **measure**: (a) the margin of an order line; (b) the margin rate of a category; (c) the number of distinct customers in a month; (d) the year of a date; (e) the average order value of the selected channel; (f) a customer's age band.

### Exercise 2.4 ⭐⭐ — Shares and ranks by channel (section 2.2.2)

For each channel, compute the **share of each category** in the channel's revenue (a single statement with `transform`), then the **rank** of each category within the channel. Does a category change rank, or share, from one channel to another? What do you conclude for a dashboard: is the channel a good way to break down the numbers?

### Exercise 2.5 ⭐⭐ — A level of detail: customers by frequency (section 2.2.2)

For 2025, compute the **number of orders per customer** (the "customer" level), then the **average revenue per customer** by this frequency (1 order, 2, 3 or more). Would the mean of the lines have answered the same question?

### Exercise 2.6 ⭐ — The logistics manager's decision (section 2.3.1)

A (fictional) logistics manager wants a dashboard. Write, as in the table of 2.3.1, **four rows**: decision, question, metric (with a one-sentence definition), and action threshold. Say what you will **not put** on the page, and why.

### Exercise 2.7 ⭐⭐ — Which reference for which metric? (section 2.3.3)

For the week of December 22, 2025, compute for **website conversion**, **stockouts**, and **on-time deliveries**: the value, the usual level (the previous 26 weeks), the limits at three standard deviations, and the status (outside the limits or not). Which reference (the usual level or last year) do you choose for each, and why?

### Exercise 2.8 ⭐⭐ — A dictionary that tests itself (section 2.3.5)

Write the KPI dictionary of the owner's page as a `DataFrame` (name, definition, source, owner), then an **automatic test** that checks that each column of `weekly` used on the page has an entry, and that no entry is empty.

### Exercise 2.9 ⭐⭐⭐ — An acceptance test that finds the error (section 2.3.5)

You are given a "dashboard" whose numbers come from a table in which 200 fact rows were **duplicated by mistake**. Write an acceptance test that compares, for the week of December 22, 2025, the revenue, the orders, and the average order value computed by **two routes** (pandas, and SQL on a table deduplicated by `line_id`), then find the duplicated rows.

### Exercise 2.10 ⭐⭐ — Like periods (section 2.4.1)

A colleague claims that "revenue for 2025 to the end of June is down 53% on 2024". Find how they computed it, explain the mistake, and give the right number. Do the same for a quarter (the third) taken on its own.

### Exercise 2.11 ⭐⭐⭐ — Permissions: the case that slips through (section 2.4.3)

The permissions table contains a typo: "Region3" (without the space) instead of "Region 3" for `mgr_3`. Show what `mgr_3` sees, write a check that **detects** the regions of the permissions table that are absent from the model, and propose two protections (one in the data, one in the process).

### Exercise 2.12 ⭐⭐ — Weight your own criteria (section 2.5.2)

Choose **five criteria** and **three options** from your own context (real or imaginary), score the options from 1 to 5, compute the weighted score, then test the robustness of the ranking with 1,000 random sets of weights. Write a five-line recommendation.

## Solutions

### Solution 2.1

Here is where each column belongs.

| Column | Where | Why |
|-----------------|---------------------|------------------------------------|
| `quantity` | facts | a number measured for each event |
| `amount` | facts | same reason |
| `discount_pct` | facts | describes **this** line, not the product |
| `purchase_cost` | **product dimension** | a value of the product, which would be repeated on every line if it were in the facts |
| `category` | product dimension | attribute of the product |
| `region` | customer dimension | attribute of the customer (through their city) |
| `month` | date dimension | derived from the date, can be recomputed |
| `type` | channel dimension | attribute of the channel |

One ambiguous case: `purchase_cost` could appear in the facts (by keeping the cost there **at the time** of the sale); this is a sound choice if the purchase cost changes over time and you want to preserve the history. Here it is constant for each product: we keep it in the dimension, and the margin is computed with `RELATED` (2.4.1).

### Solution 2.2

```python
dim_cust = star["dim_customer"]
dup = pd.concat([dim_cust, dim_cust.head(10)], ignore_index=True)
j = facts.merge(dup, on="customer_id", how="left")
n_ten = int(facts["customer_id"].isin(dim_cust.head(10)["customer_id"]).sum())
print("fact rows of the ten customers:", n_ten, "| after the join:", len(j),
      f"({len(j) - len(facts)} more)")
print("revenue:", round(facts["amount"].sum()), "->", round(j["amount"].sum()),
      "| gap:", round(j["amount"].sum() - facts["amount"].sum(), 2))
print("check: unique key?", dup["customer_id"].is_unique)
```
<!--output-->
```text
fact rows of the ten customers: 280 | after the join: 84185 (280 more)
revenue: 3653157 -> 3664792 | gap: 11634.53
check: unique key? False
```

Prediction: each fact row of one of the ten customers is counted **twice**, so the gap in rows equals the number of rows of these ten customers, and the gap in revenue equals their revenue. The ten customers have 280 fact rows: the join gives 84,185 of them (+280) and a revenue of \$3,664,792 (+\$11,634.53). The one-line check is the test that the **key is unique**: `dup["customer_id"].is_unique`.

### Solution 2.3

(a) **Calculated column**: computed row by row, independent of the filter. (b) **Measure**: a ratio of sums, which depends on the context. (c) **Measure**: a count of distinct values, nonadditive. (d) **Calculated column** (or a column of the date dimension): derived from a single row. (e) **Measure**: depends on the selected channel. (f) **Calculated column**: an attribute of a customer, stable; it belongs in the dimension.

### Solution 2.4

```python
c = v25.groupby(["channel", "category"], as_index=False)["amount"].sum()
c["channel_share"] = c["amount"] / c.groupby("channel")["amount"].transform("sum") * 100
c["rank"] = c.groupby("channel")["amount"].rank(ascending=False).astype(int)
print(c.pivot(index="category", columns="channel", values="rank").to_string())
print(c.pivot(index="category", columns="channel", values="channel_share").round(1).to_string())
```
<!--output-->
```text
channel     Shop  Social  Website
category                         
Bath           5       5        5
Cookware       4       4        4
Décor          3       3        3
Garden         1       1        1
Home           2       2        2
Stationery     6       6        6
channel     Shop  Social  Website
category                         
Bath         8.7     9.4      8.9
Cookware    17.6    17.2     17.7
Décor       19.9    19.2     19.2
Garden      26.6    26.5     26.9
Home        23.0    23.8     22.8
Stationery   4.2     4.0      4.4
```

The first table gives the rank of each category within each channel; compare the columns to spot the categories that change places. `transform("sum")` is the equivalent of a "percent of column" table calculation: it keeps all the rows. Result: **no** category changes rank from one channel to another, and the shares are almost identical (Home: 23.0% in the shop, 23.8% on social media, 22.8% on the website). The channel is therefore not a good way to break down the categories: keep it as a **filter**, not as the dimension of one more chart.

### Solution 2.5

```python
cust = v25.groupby("customer_id").agg(n=("order_id", "nunique"), revenue=("amount", "sum"))
cust["class"] = pd.cut(cust["n"], [0, 1, 2, np.inf], labels=["1", "2", "3 or more"])
print(cust.groupby("class", observed=True)
      .agg(customers=("revenue", "size"), avg_revenue=("revenue", "mean")).round(1))
print(f"mean of the lines: ${v25['amount'].mean():.2f}")
```
<!--output-->
```text
           customers  avg_revenue
class                            
1               1221         99.0
2                806        201.8
3 or more       1848        563.4
mean of the lines: $44.41
```

The calculation has **two steps**: the "customer" level (number of orders, total), then the mean **by frequency class**. The mean of the lines (\$44.41) answers another question (the amount of an order line): it says nothing about a customer. The 1,848 customers who placed three or more orders spend \$563.40 on average, against \$99.00 for the 1,221 customers with a single order: **frequency** shapes a customer's value.

### Solution 2.6

Here is an example of an answer.

| Decision | Question | Metric (definition) | Action threshold |
|---|---|---|---|
| Change carrier for a route | What share of the parcels arrives late? | Late rate (parcels delivered late in the week ÷ parcels delivered) | above the upper limit of the usual range |
| Plan staff for shipping | How many parcels leave this week? | Parcels shipped per day (count) | above capacity |
| Chase a supplier | Do replenishments arrive on time? | Average replenishment lead time (days, from purchase order to receipt) | above the usual level + 3 standard deviations |
| Reopen a local warehouse | Are delivery times too long in one region? | Median delivery time by region | median above the target |

**What is left out**: the stock of each product (120 rows: that is an operational list, not a steering metric), the detail of each parcel (level 3), and revenue (no decision for this person). Each metric keeps its owner's **role** and its **written definition**.

### Solution 2.7

```python
t0 = pd.Timestamp("2025-12-22")
rows = {}
for name in ["conversion", "stockout", "on_time"]:
    m, low, high = O.limits(weekly[name], t0)
    v = weekly.loc[t0, name]
    rows[name] = {"value": v, "usual": m, "lower limit": low, "upper limit": high,
                  "outside limits": bool(v < low or v > high)}
print(pd.DataFrame(rows).T.round(3).to_string())
```
<!--output-->
```text
               value     usual lower limit upper limit outside limits
conversion  0.065031  0.049115    0.022735    0.075495          False
stockout        0.35  0.083516   -0.116381    0.283414           True
on_time     0.445255  0.763073    0.485427    1.040719           True
```

For **conversion**, the value is within the limits: no alert, and no comparison with last year is possible (the sessions exist only for 2025). For **stockouts** and **on-time deliveries**, the week is outside the limits. The reference is the **usual level** (the previous 26 weeks) for all three: these are operating metrics, for which you expect the same level all year round, and a comparison with last year can mislead (last December, deliveries were already in trouble). Note that the upper limit for deliveries exceeds 100% and the lower limit for stockouts is negative: **only the relevant limit counts** for each metric (a one-sided alert).

### Solution 2.8

```python
dictionary = pd.DataFrame([
    ("revenue", "sum of the week's amounts, tax included", "fact_sales", "the owner"),
    ("orders", "distinct orders in the week", "fact_sales", "the owner"),
    ("order_value", "revenue ÷ orders", "fact_sales", "the owner"),
    ("margin_rate", "margin before tax ÷ revenue before tax (20% sales tax)",
     "fact_sales, dim_product", "the finance manager"),
    ("on_time", "parcels delivered on time in the week ÷ parcels delivered",
     "deliveries", "the logistics manager"),
    ("conversion", "sessions with an order ÷ sessions", "web_sessions", "the website manager"),
    ("stockout", "product-days out of stock ÷ product-days (20 products)",
     "daily_stock", "the logistics manager")],
    columns=["name", "definition", "source", "owner"]).set_index("name")
page = ["revenue", "orders", "order_value", "margin_rate", "on_time", "conversion", "stockout"]
missing = [c for c in page if c not in dictionary.index or c not in weekly.columns]
empty = dictionary.index[(dictionary == "").any(axis=1)].tolist()
assert not missing and not empty, (missing, empty)
print("dictionary complete:", len(dictionary), "entries, none missing or empty")
```
<!--output-->
```text
dictionary complete: 7 entries, none missing or empty
```

The test fails **loudly** (through `assert`) if you add a column to the page without documenting it, or if an entry is left empty: run it at every change.

### Solution 2.9

```python
import sqlite3
damaged = pd.concat([facts, facts.sample(200, random_state=5)], ignore_index=True)
con = sqlite3.connect(":memory:")
damaged.to_sql("t", con, index=False)
q = """SELECT SUM(amount), COUNT(DISTINCT order_id)
       FROM (SELECT DISTINCT line_id, order_id, amount, date FROM t)
       WHERE date >= '2025-12-22' AND date < '2025-12-29'"""
rev_sql, n_sql = con.execute(q).fetchone()
s = damaged[(damaged["date"] >= "2025-12-22") & (damaged["date"] < "2025-12-29")]
n_pd = s["order_id"].nunique()
print("pandas on the damaged table:", round(s["amount"].sum(), 2), n_pd,
      round(s["amount"].sum() / n_pd, 2))
print("deduplicated SQL:", round(rev_sql, 2), n_sql, round(rev_sql / n_sql, 2))
print("duplicated rows:", int(damaged.duplicated("line_id").sum()), "| line keys concerned:",
      damaged.loc[damaged.duplicated("line_id", keep=False), "line_id"].nunique())
```
<!--output-->
```text
pandas on the damaged table: 44229.59 441 100.29
deduplicated SQL: 44167.99 441 100.15
duplicated rows: 200 | line keys concerned: 200
```

The revenue and the average order value differ between the two routes, **but the number of orders does not change** (a count of distinct values ignores duplicates): that is a clue. The signature of a duplicate is a **line key that is not unique**: `duplicated("line_id")`. The uniqueness test on the model's key would have been enough to stop the release.

### Solution 2.10

```python
a = year_to_date(2025, "06-30"); b = year_to_date(2024, "12-31"); b2 = year_to_date(2024, "06-30")
print("against the whole of 2024:", round(a / b - 1, 3), "| over like periods:", round(a / b2 - 1, 3))
q3 = lambda y: facts[(facts["date"] >= f"{y}-07-01") & (facts["date"] <= f"{y}-09-30")][
    "amount"].sum()
print("third quarter:", round(q3(2025)), "against", round(q3(2024)), "->", round(q3(2025) / q3(2024) - 1, 3))
```
<!--output-->
```text
against the whole of 2024: -0.527 | over like periods: 0.077
third quarter: 314572 against 276375 -> 0.138
```

The colleague compared six months of 2025 with the **twelve** months of 2024: the −53% gap comes from the **denominator**, not from sales. Over like periods (end of June against end of June), growth is **+7.7%**: the colleague found −52.7% by dividing by the total of 2024. The same principle applies to a quarter on its own: compare the quarter with the **same quarter** last year. The third quarter brings in \$314,572 against \$276,375 (+13.8%).

### Solution 2.11

```python
typo = permissions["region"].where(permissions["user"] != "mgr_3", "Region3")
permissions_t = permissions.assign(region=typo)
view_t = lambda u: f25[f25["region"].isin(permissions_t.loc[permissions_t["user"] == u, "region"])]
print(f"mgr_3 sees: {len(view_t('mgr_3'))} rows, ${view_t('mgr_3')['amount'].sum():,.0f}")
unknown = sorted(set(permissions_t["region"]) - set(star["dim_customer"]["region"].dropna()))
print("regions of the permissions table absent from the model:", unknown)
```
<!--output-->
```text
mgr_3 sees: 0 rows, $0
regions of the permissions table absent from the model: ['Region3']
```

`mgr_3` sees **nothing**, without any error message: denying by default is safe but **silent**. The check compares the set of regions in the permissions table with that of the model. **Two protections**: in the **data**, a **list of allowed values** for `region` in the permissions table (a foreign key or a drop-down list) rather than free typing; in the **process**, test each role ("view as") before release, and run this check **automatically** at every refresh.

### Solution 2.12

Here is an example for the choice of a dashboard tool in a small team, with five criteria (cost, ease, governance, integration with the existing database, available training) and three fictional options.

```python
scores = pd.DataFrame({"cost": [5, 2, 4], "ease": [4, 3, 2], "governance": [2, 5, 3],
                       "integration": [3, 4, 5], "training": [4, 3, 2]}, index=["X", "Y", "Z"])
weights = pd.Series({"cost": 3, "ease": 3, "governance": 2, "integration": 3, "training": 1})
base = (scores @ weights).sort_values(ascending=False)
dr = np.random.default_rng(11).dirichlet(np.ones(5), 1000)
wins = (pd.Series(np.array(scores.index)[(dr @ scores.to_numpy().T).argmax(axis=1)])
        .value_counts(normalize=True).sort_index())
print(base.to_dict()); print((wins * 100).round(1).to_dict())
```
<!--output-->
```text
{'X': 44, 'Z': 41, 'Y': 40}
{'X': 58.6, 'Y': 29.6, 'Z': 11.8}
```

The recommendation must quote **both** the ranking with your weights and the **percentage of weight sets** in which the option comes first: "X comes first with our priorities, and stays first in a majority of the 1,000 random weightings; it is therefore not a fragile choice. A two-day trial on the same page, measured by the acceptance test and the five-second test, will confirm or overturn this ranking before any commitment."

With the weights given, X comes first (44 points, against 41 and 40); over 1,000 random sets of weights, X wins 58.6% of the time, Y 29.6%, and Z 11.8%: the choice is **fairly solid, not certain**.
