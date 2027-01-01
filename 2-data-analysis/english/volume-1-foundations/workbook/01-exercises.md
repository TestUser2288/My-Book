# Chapter 1: Statistics Essentials — exercises and applications

> 🧭 **This workbook chapter** goes with chapter 1 of the book. It contains **eight guided applications** (small studies that you redo on the shop's data) and **fourteen exercises** of increasing difficulty (⭐ calculation by hand, ⭐⭐ calculation and interpretation, ⭐⭐⭐ thinking about method), all with **solutions**. The applications are done at the computer, step by step; the exercises are done **on paper** first. Each exercise points to the section of the book that provides the tools.

A single cell loads the libraries and the data. All the applications rely on it: if you work in a notebook, run it once, before anything else.

```python
import sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np, pandas as pd
from scipy import stats
import tools_ch01 as T

d = T.load()                         # orders (with their value), lines, customers, returns, days
orders, lines, days, customers = d.orders, d.lines, d.days, d.customers
order_value = orders["order_value"]
print(len(orders), "orders;", len(lines), "lines;", len(days), "days;", len(customers), "customers")
```
<!--output-->
```text
36395 orders; 83905 lines; 1096 days; 6000 customers
```

```python hide
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
def NUM(key, value):
    print("NUM", key, value)
```

## Applications

### Application 1.1 — Summarizing order values (section 1.1)

**Goal.** Describe the shop's order values **by channel**, spot the unusual values, and redo by machine the book's hand calculation on nine orders.

**Step 1: a table of summaries.** For each channel, we compute the count, the mean, the median, and the standard deviation.

```python
r = orders.groupby("channel")["order_value"].agg(["count", "mean", "median", "std"]).round(2)
r["cv"] = (r["std"] / r["mean"]).round(2)
print(r)
```
<!--output-->
```text
         count    mean  median    std    cv
channel                                    
Shop     16975  100.90   79.80  80.87  0.80
Social    3957  100.52   79.70  81.48  0.81
Website  15463   99.77   79.76  80.39  0.81
```

**Step 2: the unusual values.** We apply Tukey's rule (1.5 interquartile ranges) to each channel, then look at the five largest orders.

```python
def upper_bound(x):
    q1, q3 = x.quantile([0.25, 0.75])
    return q3 + 1.5 * (q3 - q1)
upper = orders.groupby("channel")["order_value"].apply(upper_bound).round(1)
n_out = orders.assign(h=orders["channel"].map(upper)).query("order_value > h").groupby("channel").size()
print(pd.DataFrame({"upper bound": upper, "values beyond": n_out}))
nl = lines.groupby("order_id").size()
print(orders.nlargest(5, "order_value")[["order_id", "channel", "order_value"]].assign(lines=lambda t: t["order_id"].map(nl)).to_string(index=False))
```
<!--output-->
```text
         upper bound  values beyond
channel                            
Shop           276.9            635
Social         277.0            147
Website        270.7            610
 order_id channel  order_value  lines
    27558  Social       987.90      5
    24157    Shop       787.05      5
    33982    Shop       783.96      6
    30123  Social       772.53      6
    31685    Shop       752.96      6
```

**Step 3: concentration of revenue.** What share of revenue do the largest 10% of orders make up?

```python
ranked = order_value.sort_values(ascending=False).values
share = ranked[: int(0.1 * len(ranked))].sum() / ranked.sum()
print("share of the largest 10% of orders:", round(100 * share, 1), "%")
```
<!--output-->
```text
share of the largest 10% of orders: 27.9 %
```

**Step 4: the hand calculation, checked.** Take the nine orders of April 15, 2025 in the physical shop and find the book's results again (mean 102.78; median 66.75; standard deviation 85.83).

```python
x9 = orders[(orders["order_date"] == "2025-04-15") & (orders["channel"] == "Shop")]["order_value"].head(9).round(2)
print(sorted(x9), "| mean", round(x9.mean(), 2), "| median", x9.median(), "| standard deviation", round(x9.std(), 2))
```
<!--output-->
```text
[9.69, 22.56, 48.74, 50.27, 66.75, 128.25, 132.37, 207.56, 258.83] | mean 102.78 | median 66.75 | standard deviation 85.83
```

```python hide
NUM("cv_S", (orders[orders["channel"] == "Shop"]["order_value"].std() / orders[orders["channel"] == "Shop"]["order_value"].mean()))
NUM("n_out_tot", int(n_out.sum())); NUM("share10", share * 100)
NUM("min_lines", int(orders.nlargest(5, "order_value")["order_id"].map(nl).min()))
assert round(x9.mean(), 2) == 102.78 and x9.median() == 66.75 and round(x9.std(), 2) == 85.83
```
<!--output-->
```text
NUM cv_S 0.8015356927214824
NUM n_out_tot 1392
NUM share10 27.933476217591153
NUM min_lines 5
```

**Reading the result.** The three channels look very much alike (same mean, same median, same spread, a coefficient of variation close to 0.80): the channel does not set order values apart. In total, 1,392 orders exceed the Tukey bound of their channel; the five largest have at least 5 lines each, which suggests **legitimate** large orders rather than errors. The largest 10% of orders weigh 28% of revenue.

**Your turn.** Redo step 2 with the rule of 3 standard deviations around the mean instead of 1.5 IQR: how many orders are flagged, and why is the rule less suitable here? *Hint: the mean and the standard deviation are themselves pulled by the large orders; Tukey's rule relies on the quartiles, which are not.*

### Application 1.2 — Averages that mislead (section 1.1.4)

**Goal.** See that the average of averages differs from the overall average, and build a Simpson's paradox.

**Step 1: return rate, simple average or overall rate?** Compute the return rate by channel, then by category, and compare the simple average of the rates with the overall rate.

```python
res = {}
for key in ("channel", "category"):
    g = lines.groupby(key)["returned"].agg(["sum", "count"])
    g["rate_%"] = (100 * g["sum"] / g["count"]).round(2)
    res[key] = g["rate_%"].mean()
    print(g["rate_%"].to_dict(), "| simple average:", round(g["rate_%"].mean(), 2), "| overall:", round(100 * lines["returned"].mean(), 2))
```
<!--output-->
```text
{'Shop': 3.08, 'Social': 6.67, 'Website': 8.98} | simple average: 6.24 | overall: 5.96
{'Bath': 6.08, 'Cookware': 6.15, 'Décor': 6.04, 'Garden': 6.16, 'Home': 5.86, 'Stationery': 5.43} | simple average: 5.95 | overall: 5.96
```

**Step 2: average of the monthly average order values.** Take the average of the 36 monthly average order values, then compare it with the overall average order value.

```python
monthly = orders.groupby(["year", "month"])["order_value"].agg(["mean", "size"])
print("average of the monthly averages:", round(monthly["mean"].mean(), 2), "| weighted average:", round((monthly["mean"] * monthly["size"]).sum() / monthly["size"].sum(), 2), "| overall:", round(order_value.mean(), 2))
```
<!--output-->
```text
average of the monthly averages: 100.99 | weighted average: 100.38 | overall: 100.38
```

**Step 3: building a Simpson's paradox.** Rather than hunting for a reversal in the shop's file, we build one: two offers P and Q, two groups of customers, emails sent in different proportions.

```python
em = pd.DataFrame({"offer": ["P", "P", "Q", "Q"], "group": ["easy", "hard"] * 2, "sent": [300, 100, 100, 300], "purchases": [180, 20, 65, 75]})
em["rate"] = em["purchases"] / em["sent"]
print(em)
tot = em.groupby("offer")[["sent", "purchases"]].sum(); tot["rate"] = tot["purchases"] / tot["sent"]
print(tot)
```
<!--output-->
```text
  offer group  sent  purchases  rate
0     P  easy   300        180  0.60
1     P  hard   100         20  0.20
2     Q  easy   100         65  0.65
3     Q  hard   300         75  0.25
       sent  purchases  rate
offer                       
P       400        200  0.50
Q       400        140  0.35
```

```python hide
NUM("avg_channel", res["channel"]); NUM("avg_cat", res["category"]); NUM("avg_overall", 100 * lines["returned"].mean())
NUM("sim_P", tot.loc["P", "rate"] * 100); NUM("sim_Q", tot.loc["Q", "rate"] * 100)
```
<!--output-->
```text
NUM avg_channel 6.243333333333333
NUM avg_cat 5.953333333333333
NUM avg_overall 5.961504081997497
NUM sim_P 50.0
NUM sim_Q 35.0
```

**Reading the result.** For returns by category, the simple average (5.95%) and the overall rate (5.96%) are nearly equal because the categories have similar rates and fairly similar weights; by channel, they differ (6.24% against 5.96%), because the channels have very unequal weights and very different rates. The simple average of the monthly values is slightly off from the weighted average, which gives back exactly the overall average order value. Finally, offer Q converts better in **both** groups (65% against 60%, 25% against 20%) but worse **overall** (35% against 50%), because it was sent mostly to the hard group.

**Your turn.** Choose other counts so that a reversal appears with **three** groups. *Hint: a reversal requires that the split of the emails between groups differ strongly from one offer to the other, and that the groups have very different base rates.*

### Application 1.3 — Excel versus pandas (section 1.1.5)

**Goal.** Have the same summaries computed by an Excel workbook (recalculated by LibreOffice Calc) and by pandas, and understand the differences in convention.

**Step 1: writing a workbook with formulas.** We put the order values of 2025 in it, with one formula per statistic (the file always stores the English function names; an Excel set to another language displays them translated).

```python
import tempfile, os
X = T.X
v25 = orders[orders["year"] == 2025]["order_value"].round(2)
n = len(v25)
formulas = {"mean": f"=AVERAGE(A2:A{n+1})", "median": f"=MEDIAN(A2:A{n+1})", "Q1": f"=QUARTILE.INC(A2:A{n+1},1)",
            "Q3": f"=QUARTILE.INC(A2:A{n+1},3)", "std deviation": f"=STDEV.S(A2:A{n+1})", "skewness": f"=SKEW(A2:A{n+1})", "kurtosis": f"=KURT(A2:A{n+1})"}
folder = tempfile.mkdtemp(dir=os.environ.get("TMPDIR"))
rows_xl = [["order value", None, "statistic", "formula"]] + [[float(v)] for v in v25]
for i, (k, f) in enumerate(formulas.items()):
    rows_xl[i + 1] += [None, k, f]
path = X.workbook(os.path.join(folder, "orders2025.xlsx"), {"Sheet1": rows_xl})
```

**Step 2: recalculating and comparing.** LibreOffice opens the workbook, recalculates all the formulas, and we read the results.

```python
val = X.values(X.recalculate(path, folder))
excel = {k: val[i + 1][3] for i, k in enumerate(formulas)}
pandas_ = {"mean": v25.mean(), "median": v25.median(), "Q1": v25.quantile(.25), "Q3": v25.quantile(.75),
           "std deviation": v25.std(), "skewness": v25.skew(), "kurtosis": v25.kurt()}
cmp_ = pd.DataFrame({"Excel (LibreOffice)": excel, "pandas": pandas_})
cmp_["gap"] = (cmp_["Excel (LibreOffice)"] - cmp_["pandas"]).abs()
print(cmp_.round(4))
```
<!--output-->
```text
               Excel (LibreOffice)    pandas  gap
mean                      102.3300  102.3300  0.0
median                     81.6150   81.6150  0.0
Q1                         44.0900   44.0900  0.0
Q3                        137.7200  137.7200  0.0
std deviation              82.3264   82.3264  0.0
skewness                    1.9478    1.9478  0.0
kurtosis                    7.0136    7.0136  0.0
```

**Step 3: the conventions that differ.** `QUARTILE.EXC` and `STDEV.P` do not give the same values as `QUARTILE.INC` and `STDEV.S`. Let us see it on our nine orders.

```python
x9 = np.array([9.69, 207.56, 132.37, 258.83, 66.75, 22.56, 50.27, 48.74, 128.25])
f9 = [["=QUARTILE.INC(A1:A9,1)", "=QUARTILE.EXC(A1:A9,1)", "=STDEV.S(A1:A9)", "=STDEV.P(A1:A9)"]]
c9 = X.workbook(os.path.join(folder, "nine.xlsx"), {"F": [[float(v)] + (f9[0] if i == 0 else []) for i, v in enumerate(x9)]})
v9 = X.values(X.recalculate(c9, folder))[0][1:5]
print(dict(zip(["Q1 inclusive", "Q1 exclusive", "std dev. n-1", "std dev. n"], [round(float(v), 2) for v in v9])))
import shutil; shutil.rmtree(folder, ignore_errors=True)
```
<!--output-->
```text
{'Q1 inclusive': 48.74, 'Q1 exclusive': 35.65, 'std dev. n-1': 85.83, 'std dev. n': 80.92}
```

```python hide
NUM("max_gap_xl", cmp_["gap"].max())
NUM("q1_exc", v9[1]); NUM("q1_inc", v9[0]); NUM("sd_n", v9[3]); NUM("sd_n1", v9[2])
assert cmp_["gap"].max() < 1e-6 and abs(v9[0] - 48.74) < 1e-9
```
<!--output-->
```text
NUM max_gap_xl 2.8421709430404007e-13
NUM q1_exc 35.65
NUM q1_inc 48.74
NUM sd_n 80.9193830646005
NUM sd_n1 85.8279667416163
```

**Reading the result.** The two tools agree to better than $10^{-6}$ (largest gap 2.8e-13) for the seven statistics: the formulas of Excel and those of pandas are the **same**. The gaps come from the **conventions**: on nine values, the "exclusive" first quartile (35.65) differs from the "inclusive" one (48.74), and the standard deviation with $n$ (80.92) is smaller than the one with $n-1$ (85.83).

**Your turn.** Add a `TRIMMEAN` formula at 10% and compare it with `scipy.stats.trim_mean(v25, 0.05)`. *Hint: `TRIMMEAN(…, 0.1)` removes 10% **in total**, hence 5% on each side.*

### Application 1.4 — Which distribution for what? (section 1.2)

**Goal.** Confront three distributions with the data: binomial (returns), Poisson (orders per hour), log-normal (order values).

**Step 1: binomial, the returns of the `Shop` channel.** Out of 30 lines sold in the physical shop, how many returns? Compare the binomial distribution with 20,000 draws.

```python
from scipy.stats import binom
p_s = lines[lines["channel"] == "Shop"]["returned"].mean()
rng = np.random.default_rng(11)
shop = lines[lines["channel"] == "Shop"]["returned"].values
draws = np.array([rng.choice(shop, 30, replace=False).sum() for _ in range(20000)])
print("p:", round(p_s, 4), "| theoretical P(≥ 3):", round(binom.sf(2, 30, p_s), 4), "| observed:", round((draws >= 3).mean(), 4))
```
<!--output-->
```text
p: 0.0308 | theoretical P(≥ 3): 0.0638 | observed: 0.0633
```

**Step 2: Poisson, the orders of the `Shop` channel per hour.** We count the orders of the physical shop by hour of arrival, on the Saturdays of December 2025, and compare the variance with the mean.

```python
h = orders[(orders["channel"] == "Shop") & (orders["order_date"].dt.dayofweek == 5) & (orders["order_date"].dt.month == 12) & (orders["year"] == 2025)].copy()
h["hour"] = h["order_time"].str[:2].astype(int)
cnt = h.groupby(["order_date", "hour"]).size().unstack(fill_value=0).stack()   # one value per (Saturday, hour)
cnt = cnt[cnt.index.get_level_values(1).isin(range(11, 19))]                   # busy hours
print("mean:", round(cnt.mean(), 2), "| variance:", round(cnt.var(), 2), "| variance/mean:", round(cnt.var() / cnt.mean(), 2))
```
<!--output-->
```text
mean: 3.22 | variance: 2.95 | variance/mean: 0.92
```

**Step 3: log-normal, the order values.** We fit a log-normal distribution (mean and standard deviation of the logarithm) and compare the predicted and observed shares of orders above \$300.

```python
mu, sg = np.log(order_value).mean(), np.log(order_value).std()
predicted = 1 - stats.norm.cdf((np.log(300) - mu) / sg)
print("predicted share of orders > $300:", round(predicted * 100, 2), "% | observed:", round((order_value > 300).mean() * 100, 2), "%")
```
<!--output-->
```text
predicted share of orders > $300: 5.54 % | observed: 2.76 %
```

```python hide
NUM("bin_th", binom.sf(2, 30, p_s) * 100); NUM("bin_ob", (draws >= 3).mean() * 100)
NUM("poi_ratio", cnt.var() / cnt.mean()); NUM("poi_n", len(cnt))
NUM("ln_pred", predicted * 100); NUM("ln_obs", (order_value > 300).mean() * 100)
```
<!--output-->
```text
NUM bin_th 6.3811667759166895
NUM bin_ob 6.329999999999999
NUM poi_ratio 0.9166927654243658
NUM poi_n 32
NUM ln_pred 5.53763351648181
NUM ln_obs 2.7613683198241517
```

**Reading the result.** The binomial distribution predicts that 6.38% of batches of 30 lines have at least 3 returns; we observe 6.33%. For the hourly arrivals (32 Saturday-hour pairs), the variance/mean ratio is 0.92: close to 1, though on few data; the gap is of the order of the estimation error. Finally, the log-normal predicts 5.5% of orders above \$300 against 2.8% observed: it **overestimates by a factor of two** the share of large orders. Its upper tail is too thick, as the book's quantile-quantile plot showed (on the right, the points lie below the line).

**Your turn.** Redo step 2 on **all** the days of the year (not only the Saturdays of December): what happens to the variance/mean ratio, and why?

### Application 1.5 — Simulating sampling (section 1.3.2)

**Goal.** See the standard error, the central limit theorem, and the finite population correction at work.

**Step 1: the standard error by sample size.** For $n$ = 25, 100, 400, draw 1,000 samples of 2025 order values and compare the observed standard deviation of the means with $\sigma/\sqrt n$.

```python
pop = orders[orders["year"] == 2025]["order_value"].values
rng = np.random.default_rng(21)
rows_t = []
for n in (25, 100, 400):
    mm = [rng.choice(pop, n, replace=False).mean() for _ in range(1000)]
    rows_t.append((n, round(np.std(mm), 2), round(pop.std() / np.sqrt(n), 2)))
print(pd.DataFrame(rows_t, columns=["n", "observed standard error", "σ/√n"]))
```
<!--output-->
```text
     n  observed standard error   σ/√n
0   25                    16.39  16.46
1  100                     7.84   8.23
2  400                     4.11   4.12
```

**Step 2: the shape of the distribution of means.** Measure the skewness of the means of $n$ orders for $n$ = 2, 10, 50, 250.

```python
for n in (2, 10, 50, 250):
    mm = np.array([rng.choice(pop, n, replace=False).mean() for _ in range(2000)])
    print(n, "skewness of the means:", round(stats.skew(mm), 2))
```
<!--output-->
```text
2 skewness of the means: 1.38
10 skewness of the means: 0.65
50 skewness of the means: 0.36
250 skewness of the means: 0.12
```

**Step 3: finite population.** With $n$ = 5,000 out of a population of 12,946, compare the observed standard error with $\sigma/\sqrt n$ and with the corrected formula.

```python
N, n = len(pop), 5000
mm = [rng.choice(pop, n, replace=False).mean() for _ in range(500)]
print("observed:", round(np.std(mm), 2), "| σ/√n:", round(pop.std() / np.sqrt(n), 2), "| corrected:", round(pop.std() / np.sqrt(n) * np.sqrt((N - n) / (N - 1)), 2))
```
<!--output-->
```text
observed: 0.88 | σ/√n: 1.16 | corrected: 0.91
```

**Step 4: the mean versus the median.** What is the standard error of the median of a sample of 100 orders, compared with that of the mean?

```python
med = [np.median(rng.choice(pop, 100, replace=False)) for _ in range(1000)]
avg = [rng.choice(pop, 100, replace=False).mean() for _ in range(1000)]
print("standard error of the median:", round(np.std(med), 2), "| of the mean:", round(np.std(avg), 2))
```
<!--output-->
```text
standard error of the median: 8.1 | of the mean: 8.0
```

```python hide
NUM("n_pop", len(pop))
NUM("se_med", np.std(med)); NUM("se_avg", np.std(avg))
NUM("se_corr_obs", np.std(mm)); NUM("se_corr_f", pop.std() / np.sqrt(5000) * np.sqrt((N - 5000) / (N - 1))); NUM("se_corr_nc", pop.std() / np.sqrt(5000))
```
<!--output-->
```text
NUM n_pop 12946
NUM se_med 8.095820657790044
NUM se_avg 7.998472095439353
NUM se_corr_obs 0.8776121986126666
NUM se_corr_f 0.9121386073374633
NUM se_corr_nc 1.1642267807776656
```

**Reading the result.** The observed standard error stays close to $\sigma/\sqrt n$ for the three sizes (step 1). The skewness of the means fades as $n$ grows: the central limit theorem is at work (step 2). When the sample is a large fraction of the population, the observed error (0.88) is closer to the corrected formula (0.91) than to $\sigma/\sqrt n$ (1.16). Finally, the median is barely **less precise** than the mean on these data (8.10 against 8.00): robustness to extreme values costs very little here. (The two do not estimate the same center, though: \$81.6 for the median, \$102.3 for the mean.)

**Your turn.** Repeat step 1 with the population of **customers** (yearly spend per customer) instead of orders. *Hint: the distribution is even more skewed; you need more observations for the mean to be close to normal.*

### Application 1.6 — Confidence intervals and bias (sections 1.3.3 to 1.3.6)

**Goal.** Measure the actual coverage of confidence intervals, compare two intervals for a proportion, work out the size of a survey, then correct a selection bias.

**Step 1: coverage, $t$ versus 1.96, on 30 observations.** We build 2,000 intervals at 95% from samples of 30 orders, with Student's coefficient and then with 1.96.

```python
pop = orders[orders["year"] == 2025]["order_value"].values
mu = pop.mean()
rng = np.random.default_rng(31)
cov_t = cov_z = 0
for _ in range(2000):
    e = rng.choice(pop, 30, replace=False); m, se = e.mean(), e.std(ddof=1) / np.sqrt(30)
    cov_t += abs(m - mu) <= stats.t.ppf(0.975, 29) * se
    cov_z += abs(m - mu) <= 1.96 * se
print("coverage with t:", cov_t / 2000, "| with 1.96:", cov_z / 2000)
```
<!--output-->
```text
coverage with t: 0.925 | with 1.96: 0.915
```

**Step 2: Wald versus Wilson for a small rate.** The return rate of the `Shop` channel is about 3%. With samples of 50 lines, what is the coverage of the two intervals?

```python
shop = lines[lines["channel"] == "Shop"]["returned"].values
p_v = shop.mean(); cw = cwi = 0
for _ in range(2000):
    k = rng.choice(shop, 50, replace=False).sum()
    w, wi = T.proportion_ci(k, 50), T.proportion_ci(k, 50, method="wilson")
    cw += w[0] <= p_v <= w[1]; cwi += wi[0] <= p_v <= wi[1]
print("coverage of Wald:", cw / 2000, "| of Wilson:", cwi / 2000)
```
<!--output-->
```text
coverage of Wald: 0.785 | of Wilson: 0.931
```

**Step 3: sizing a survey.** How many website lines do we need to know the return rate to within ±1 percentage point? And ±0.5 point?

```python
p_w = lines[lines["channel"] == "Website"]["returned"].mean()
for e in (0.01, 0.005):
    print("margin ±", e * 100, "points:", int(np.ceil(1.96 ** 2 * p_w * (1 - p_w) / e ** 2)), "lines")
```
<!--output-->
```text
margin ± 1.0 points: 3141 lines
margin ± 0.5 points: 12563 lines
```

**Step 4: correcting a selection bias.** We draw 300 orders (the "met at the checkout" method) and count the orders of their customer; we then correct by weighting each observation by the **inverse** of the probability of having drawn it, which is proportional to the customer's number of orders.

```python
cnt = orders.groupby("customer_id").size()                  # orders per customer (customers who ordered)
smp = rng.choice(orders["customer_id"].values, 300)         # we come across orders
raw = cnt.loc[smp].mean()
corrected = len(smp) / (1 / cnt.loc[smp]).sum()             # average weighted by 1/n_i: harmonic mean
print("raw:", round(raw, 2), "| corrected:", round(corrected, 2), "| truth (customers who ordered):", round(cnt.mean(), 2))
```
<!--output-->
```text
raw: 16.33 | corrected: 7.61 | truth (customers who ordered): 7.57
```

```python hide
NUM("cov_t", cov_t / 2000 * 100); NUM("cov_z", cov_z / 2000 * 100)
NUM("cov_w", cw / 2000 * 100); NUM("cov_wi", cwi / 2000 * 100)
NUM("n_web1", np.ceil(1.96 ** 2 * p_w * (1 - p_w) / 0.01 ** 2)); NUM("n_web05", np.ceil(1.96 ** 2 * p_w * (1 - p_w) / 0.005 ** 2))
NUM("raw", raw); NUM("corrected", corrected); NUM("true_active", cnt.mean())
assert 0.20 < (1 - p_v) ** 50 < 0.22      # about one sample in five without any return
```
<!--output-->
```text
NUM cov_t 92.5
NUM cov_z 91.5
NUM cov_w 78.5
NUM cov_wi 93.10000000000001
NUM n_web1 3141.0
NUM n_web05 12563.0
NUM raw 16.33
NUM corrected 7.611277806743095
NUM true_active 7.5728256346233875
```

**Reading the result.** With 30 observations, the Student interval covers the truth 92.5% of the time, against 91.5% for 1.96: Student's coefficient corrects, a little, for the small sample (and the skewness of order values keeps it from reaching 95%). For a rate of 3% measured on 50 lines, the Wald interval covers the truth only 78.5% of the time, the Wilson interval 93.1%: Wilson is clearly better. (About one sample in five contains no return at all: Wald then gives the absurd interval [0%, 0%].) To know the website's return rate to within ±1 point, we need 3,141 lines, and 12,563 for ±0.5 point (four times as many). Finally, weighting by the inverse of the number of orders brings the estimate down to 7.6, right next to the truth for customers who ordered (7.6), whereas the raw estimate was 16.3; but it can do nothing for customers **who never ordered**: once excluded from the draw, they do not come back.

**Your turn.** Redo step 4 with 3,000 orders: does the raw bias change? *Hint: no, and that is the point of the example: a selection bias does not decrease with the size of the sample.*

### Application 1.7 — Correlation, confounding, and season (section 1.4)

**Goal.** Redo the investigation into advertising and sales: raw correlation, correlation within the same month, adjusted effect, comparison with the built-in truth.

**Step 1: the raw correlation.** Pearson and Spearman between the day's advertising spend and the day's revenue.

```python
j = days.copy()
print("Pearson:", round(j["ad_spend"].corr(j["revenue"]), 3), "| Spearman:", round(j["ad_spend"].corr(j["revenue"], method="spearman"), 3))
```
<!--output-->
```text
Pearson: 0.415 | Spearman: 0.286
```

**Step 2: within the same month.** We subtract each month's average, then correlate the deviations.

```python
for c in ("ad_spend", "revenue"):
    j[c + "_dev"] = j[c] - j.groupby("month")[c].transform("mean")
print("correlation within the same month:", round(j["ad_spend_dev"].corr(j["revenue_dev"]), 3))
```
<!--output-->
```text
correlation within the same month: 0.049
```

**Step 3: adjusted effect.** A regression of the logarithm of the number of orders on the weekly spend, with or without holding the calendar constant.

```python
import statsmodels.formula.api as smf
j["ads7k"] = j["ad_spend"].rolling(7, min_periods=1).sum() / 1000
j["rainy"] = (j["rain_mm"] > 1).astype(int); j["t"] = np.arange(len(j)) / 365.25; j["lc"] = np.log(j["order_count"])
m0 = smf.ols("lc ~ ads7k", data=j).fit()
m1 = smf.ols("lc ~ ads7k + C(month) + C(day_of_week) + promo_active + t + rainy", data=j).fit()
for name, m in (("naive", m0), ("adjusted", m1)):
    lo, hi = m.conf_int().loc["ads7k"]
    print(name, ": +", round((np.exp(m.params["ads7k"]) - 1) * 100, 1), "% (", round((np.exp(lo) - 1) * 100, 1), "to", round((np.exp(hi) - 1) * 100, 1), ")")
print("promotion: +", round((np.exp(m1.params["promo_active"]) - 1) * 100, 1), "% | yearly trend: +", round((np.exp(m1.params["t"]) - 1) * 100, 1), "%")
```
<!--output-->
```text
naive : + 31.9 % ( 28.2 to 35.7 )
adjusted : + 0.7 % ( -3.7 to 5.4 )
promotion: + 19.2 % | yearly trend: + 6.5 %
```

**Step 4: spurious correlations.** With 50 random variables of 30 observations, how many pairs exceed 0.36 in absolute value?

```python
rng = np.random.default_rng(5)
rr = np.corrcoef(rng.normal(size=(30, 50)).T)[np.triu_indices(50, 1)]
print("pairs:", len(rr), "| |r| > 0.36:", int((abs(rr) > 0.36).sum()), "| expected under independence: about", round(0.05 * len(rr)))
```
<!--output-->
```text
pairs: 1225 | |r| > 0.36: 55 | expected under independence: about 61
```

```python hide
NUM("a_pearson", j["ad_spend"].corr(j["revenue"])); NUM("a_within", j["ad_spend_dev"].corr(j["revenue_dev"]))
NUM("a_naive", (np.exp(m0.params["ads7k"]) - 1) * 100); NUM("a_adj", (np.exp(m1.params["ads7k"]) - 1) * 100)
NUM("a_promo", (np.exp(m1.params["promo_active"]) - 1) * 100); NUM("a_spurious", (abs(rr) > 0.36).sum()); NUM("a_pairs", len(rr))
```
<!--output-->
```text
NUM a_pearson 0.41517601017459865
NUM a_within 0.04898908594976713
NUM a_naive 31.908406760730635
NUM a_adj 0.7315144144337093
NUM a_promo 19.175378725848002
NUM a_spurious 55
NUM a_pairs 1225
```

**Reading the result.** The raw correlation (0.42) falls to 0.05 once we compare days of the **same month**. The "naive" effect of \$1,000 of weekly spend is +32% of orders, the adjusted effect +0.7% (built-in truth: +1.5%, but the interval is too wide to conclude). The effect of the promotion, on the other hand, is recovered: +19% (truth: +18%). Finally, out of 1,225 pairs of unrelated variables, 55 exceed 0.36.

**Your turn.** Estimate the effect of **rain** on the orders of the `Shop` channel alone (count the `Shop` orders per day). *Hint: the built-in truth is −8% for the `Shop` channel and +5% for the `Website`; on the total, the two effects partly cancel out.*

### Application 1.8 — Everyday math (section 1.5)

**Goal.** Compute growth rates, break down price and volume by category, measure margins, and put a number on the effect of a rounding rule.

**Step 1: growth by channel.** Yearly revenue of each channel, yearly rate, and CAGR 2023-2025.

```python
rev = lines.groupby(["channel", "year"])["amount"].sum().unstack()
tab = pd.DataFrame({"2024/2023 %": (rev[2024] / rev[2023] - 1) * 100, "2025/2024 %": (rev[2025] / rev[2024] - 1) * 100,
                    "CAGR %": ((rev[2025] / rev[2023]) ** 0.5 - 1) * 100}).round(2)
print(tab)
```
<!--output-->
```text
         2024/2023 %  2025/2024 %  CAGR %
channel                                  
Shop           -5.98         0.51   -2.79
Social          4.81        13.42    9.03
Website        18.96        22.92   20.92
```

**Step 2: price and volume by category (2025 against 2024).** For each category: growth in units, in average revenue per unit, and in revenue.

```python
g = lines[lines["year"].isin([2024, 2025])].groupby(["category", "year"]).agg(rev=("amount", "sum"), u=("quantity", "sum")).unstack()
dec = pd.DataFrame({"volume %": (g["u"][2025] / g["u"][2024] - 1) * 100,
                    "price-mix %": ((g["rev"][2025] / g["u"][2025]) / (g["rev"][2024] / g["u"][2024]) - 1) * 100,
                    "revenue %": (g["rev"][2025] / g["rev"][2024] - 1) * 100}).round(1)
print(dec)
```
<!--output-->
```text
            volume %  price-mix %  revenue %
category                                    
Bath             6.2          3.1        9.5
Cookware         4.2          3.1        7.4
Décor            7.3          2.5       10.1
Garden           9.7          4.2       14.3
Home            10.1          3.0       13.4
Stationery       6.6          3.0        9.8
```

**Step 3: margin rate by channel.** Margin rate for 2025 (revenue before tax = amount / 1.2) of each channel, computed from the totals.

```python
l25 = lines[lines["year"] == 2025].assign(revenue_bt=lambda t: t["amount"] / 1.2, cost=lambda t: t["quantity"] * t["purchase_cost"])
by = l25.groupby("channel")[["revenue_bt", "cost"]].sum()
print(((by["revenue_bt"] - by["cost"]) / by["revenue_bt"] * 100).round(2).to_dict())
```
<!--output-->
```text
{'Shop': 38.0, 'Social': 38.11, 'Website': 37.88}
```

**Step 4: the effect of a rounding rule.** The sales tax included in each line of 2025 is $\text{amount}-\text{amount}/1.2$. Compare the sum of the taxes **rounded line by line** with the tax computed on the total.

```python
l25["tax"] = l25["amount"] - l25["amount"] / 1.2
by_line = l25["tax"].round(2).sum()                     # rounded (to even) line by line
total = round(l25["tax"].sum(), 2)
print("tax rounded line by line:", round(by_line, 2), "| tax on the total:", total, "| gap:", round(by_line - total, 2), "$ over", len(l25), "lines")
```
<!--output-->
```text
tax rounded line by line: 220785.54 | tax on the total: 220793.95 | gap: -8.41 $ over 29827 lines
```

```python hide
NUM("cagr_web", tab.loc["Website", "CAGR %"]); NUM("cagr_shop", tab.loc["Shop", "CAGR %"])
NUM("vol_min", dec["volume %"].min()); NUM("vol_max", dec["volume %"].max()); NUM("pm_min", dec["price-mix %"].min()); NUM("pm_max", dec["price-mix %"].max())
NUM("margin_c_min", ((by["revenue_bt"] - by["cost"]) / by["revenue_bt"] * 100).min()); NUM("margin_c_max", ((by["revenue_bt"] - by["cost"]) / by["revenue_bt"] * 100).max())
NUM("gap_tax", by_line - total); NUM("nl25", len(l25))
```
<!--output-->
```text
NUM cagr_web 20.92
NUM cagr_shop -2.79
NUM vol_min 4.2
NUM vol_max 10.1
NUM pm_min 2.5
NUM pm_max 4.2
NUM margin_c_min 37.88208211402192
NUM margin_c_max 38.11122499526953
NUM gap_tax -8.410000000003492
NUM nl25 29827
```

**Reading the result.** The `Website` channel grows by 20.9% a year, the `Shop` channel by −2.8% (it shrinks): the shift toward the website can be read in the CAGRs. By category, volume growth goes from 4.2% to 10.1% and the price-mix effect from 2.5% to 4.2%: the 3% catalog increase is everywhere, but the mix and the discounts modulate it. The margin rates of the channels hardly differ (37.9 to 38.1%). Finally, rounding line by line produces a gap of −\$8.41 over 29,827 lines: small in relative terms, since most of the rounding gaps cancel out, but **to be documented**.

**Your turn.** Redo step 4 rounding **by order** (sum of the amounts of each order, then the rounded tax). *Hint: three rules, three totals; none is "wrong", but you have to choose one and write it down.*

## Exercises

### Exercise 1.1 ⭐ — Mean and median by hand (section 1.1.1)

Seven order values (in \$): 12, 45, 38, 60, 22, 51, 340. Compute the mean and the median. What do they become if you remove 340? Which summary would you report to describe a "typical" order?

### Exercise 1.2 ⭐ — Standard deviation of a small sample (section 1.1.2)

Five delivery times (days): 2, 3, 3, 4, 8. Compute the mean, the variance (with $n-1$), the standard deviation, and the coefficient of variation.

### Exercise 1.3 ⭐⭐ — The 1.5 interquartile range rule (section 1.1.3)

Eleven order values (in \$): 18, 22, 25, 27, 30, 31, 35, 38, 42, 47, 190. (a) Compute $Q_1$, $Q_3$, and the IQR (inclusive method). (b) Which values does Tukey's rule flag? (c) What would you do about this value before computing the mean?

### Exercise 1.4 ⭐ — Average of averages (section 1.1.4)

A satisfaction survey had three groups of respondents: 400 customers of the physical shop (85% satisfied), 100 social media customers (60%), 500 website customers (70%). Compute the overall satisfaction rate, then the simple average of the three rates. Explain the gap.

### Exercise 1.5 ⭐⭐ — A Simpson reversal (section 1.1.4)

Two offers are sent to two groups of customers. Offer P: 300 emails to the "easy" group (180 purchases) and 100 to the "hard" group (20 purchases). Offer Q: 100 emails to the easy group (65 purchases) and 300 to the hard group (75 purchases). Compute the rates by group, then overall. Which offer is better? What advice would you give?

### Exercise 1.6 ⭐ — $z$-score and normal curve (section 1.2.3)

The age of customers has a mean of 43.3 years and a standard deviation of 13.7 years. Compute the $z$-score of a 25-year-old customer and of a 65-year-old one, then the approximate share of customers between 30 and 56 years old if age were exactly normal.

### Exercise 1.7 ⭐⭐ — Binomial and Poisson by hand (section 1.2.2)

(a) In the physical shop, the return rate is 3%. Out of a batch of 30 lines, what is the probability that none is returned? That at least two are? (b) At peak times, the physical shop receives 4 orders per hour on average. What is the probability of receiving **none** during one such hour? Of receiving 8 or more?

### Exercise 1.8 ⭐ — Standard error (section 1.3.2)

The standard deviation of order values is \$80. What is the standard error of the mean for $n=64$? For $n=256$? What sample size gives a standard error of \$2.50?

### Exercise 1.9 ⭐⭐ — Confidence interval of a proportion (section 1.3.4)

Out of 400 reviews, 120 say they are "very satisfied". Give the observed rate and the 95% Wald confidence interval. Can you claim that the true rate exceeds 25%? What does the Wilson interval say?

### Exercise 1.10 ⭐⭐ — Sample size (section 1.3.5)

(a) How many orders do you need to estimate the average order value to within ±\$4, assuming a standard deviation of \$80? (b) How many respondents to estimate a proportion close to 30% to within ±3 percentage points? (c) If the population has only 2,000 customers, by how much does this number shrink (corrected formula $n'=n/(1+(n-1)/N)$)?

### Exercise 1.11 ⭐ — Correlation by hand (section 1.4.1)

Five days: advertising spend (in hundreds of dollars) $x=1, 2, 3, 4, 5$ and number of orders $y=2, 4, 5, 4, 5$. Compute $r$ by hand (table of deviations). What can you say about $r^2$?

### Exercise 1.12 ⭐⭐⭐ — Designing an experiment (section 1.4.6)

The owner notices that customers who **open** the shop's emails buy more than those who do not, and concludes: "the emails sell". (a) Give three explanations of this correlation in which the emails **do not cause** the purchases. (b) Describe a randomized experiment that would settle the matter. (c) The baseline purchase rate is 10% and you want to detect an increase of 2 percentage points. The approximate formula is $n=2\,(1.96+0.84)^2\,\bar p(1-\bar p)/\delta^2$, with $\bar p$ close to 0.11 and $\delta=0.02$ (1.96 for the 95% confidence level, 0.84 for an 80% chance of detecting the increase if it exists). How many customers does it give **per group**?

### Exercise 1.13 ⭐ — Cascading percentages (section 1.5.1)

(a) An \$80 price increases by 25%, then drops by 20%. What is the final price, and what is the total change? (b) A price with tax is \$96 with a sales tax of 20%: what is the price before tax? (c) The website's share goes from 35% to 45% of orders: express the change in percentage points and in percent.

### Exercise 1.14 ⭐⭐ — Margin, markup, sales tax (section 1.5.4)

A product is bought for \$18 before tax. (a) You want a **margin** rate of 35%: what price before tax, what price with tax (sales tax at 20%)? (b) What is the **markup** rate then? (c) If you had mistakenly applied 35% to the purchase cost, what margin rate would you have obtained?

## Solutions

### Solution 1.1

The total is 568, so the mean is $568/7\approx81.1$ dollars. Sorted: 12, 22, 38, 45, 51, 60, 340; the median is the fourth value: **\$45**. Without 340: mean $228/6=38$ dollars, median $(38+45)/2=41.5$ dollars. The mean falls from \$81.1 to \$38, the median from \$45 to \$41.5: the median is robust. For a "typical" order, report the **median** (\$45), stating that one unusual order of \$340 pulls the mean up.

```python
v = np.array([12, 45, 38, 60, 22, 51, 340]); w = np.delete(v, 6)
print(round(v.mean(), 1), np.median(v), round(w.mean(), 1), np.median(w))
```
<!--output-->
```text
81.1 45.0 38.0 41.5
```

### Solution 1.2

Mean: $20/5=4$ days. Deviations: −2, −1, −1, 0, 4; squares: 4, 1, 1, 0, 16, which add up to 22. Variance: $22/4=5.5$; standard deviation: $\sqrt{5.5}\approx2.35$ days; coefficient of variation: $2.35/4\approx0.59$. The value 8 alone contributes 16/22 of the sum: a single late delivery weighs heavily on the spread.

```python
v = np.array([2, 3, 3, 4, 8]); print(v.mean(), v.var(ddof=1), round(v.std(ddof=1), 3), round(v.std(ddof=1) / v.mean(), 2))
```
<!--output-->
```text
4.0 5.5 2.345 0.59
```

### Solution 1.3

(a) With $n=11$, $Q_1$ is at position $1+0.25\times10=3.5$: between 25 and 27, that is **26**; $Q_3$ is at position $8.5$: between 38 and 42, that is **40**. The IQR is 14. (b) Bounds: $26-21=5$ and $40+21=61$. The value **190** exceeds 61: it is flagged; the others are inside the interval. (c) First check whether it is an error (a misplaced decimal point: 19.0?), a business customer, or a legitimate large order; **do not delete it** without a reason: report the median along with the mean, or compute the mean with and without this value.

```python
v = np.array([18, 22, 25, 27, 30, 31, 35, 38, 42, 47, 190]); q1, q3 = np.quantile(v, [.25, .75]); print(q1, q3, q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1))
```
<!--output-->
```text
26.0 40.0 5.0 61.0
```

### Solution 1.4

Satisfied customers: $0.85\times400+0.60\times100+0.70\times500=340+60+350=750$ out of 1,000, that is **75%**. Simple average: $(85+60+70)/3\approx71.7\%$. The gap (3.3 percentage points) comes from the fact that the simple average gives the group of 100 customers (the lowest rate) the same weight as the others. The right average is the one **weighted by the group sizes**.

```python
print((0.85 * 400 + 0.6 * 100 + 0.7 * 500) / 1000, np.mean([0.85, 0.6, 0.7]))
```
<!--output-->
```text
0.75 0.7166666666666667
```

### Solution 1.5

Offer P: easy group $180/300=60\%$, hard group $20/100=20\%$, overall $200/400=50\%$. Offer Q: easy group $65/100=65\%$, hard group $75/300=25\%$, overall $140/400=35\%$. Q is better **in each group** (65 > 60 and 25 > 20) but P is better **overall** (50 > 35): this is Simpson's paradox, due to the different make-up of the mailings (P mostly targeted the easy group, Q mostly the hard group). Advice: compare the offers **within the same group**, where Q comes out ahead; and to confirm it, send the two offers at random to the same population.

```python
print(180 / 300, 20 / 100, 200 / 400, 65 / 100, 75 / 300, 140 / 400)
```
<!--output-->
```text
0.6 0.2 0.5 0.65 0.25 0.35
```

### Solution 1.6

$z_{25}=(25-43.3)/13.7\approx-1.34$ and $z_{65}=(65-43.3)/13.7\approx+1.58$. Between 30 and 56 years old, $z$ goes from $-0.97$ to $+0.93$; the share is $\Phi(0.93)-\Phi(-0.97)\approx0.824-0.166=0.658$, where $\Phi(z)$ is the probability of being below $z$ (Excel's `NORM.S.DIST`). That is about **66%**, close to the 68% of the ±1 standard deviation rule, since 30 and 56 are roughly ±1 standard deviation from the mean. (The code, which does not round the $z$-scores, gives 0.657.)

```python
print(round((25 - 43.3) / 13.7, 2), round((65 - 43.3) / 13.7, 2), round(stats.norm.cdf((56 - 43.3) / 13.7) - stats.norm.cdf((30 - 43.3) / 13.7), 3))
```
<!--output-->
```text
-1.34 1.58 0.657
```

### Solution 1.7

(a) $P(K=0)=0.97^{30}\approx0.401$. $P(K\ge2)=1-P(0)-P(1)$, with $P(1)=30\times0.03\times0.97^{29}\approx0.372$: hence $1-0.401-0.372\approx\mathbf{0.227}$. (b) $P(N=0)=e^{-4}\approx\mathbf{0.0183}$; $P(N\ge8)=1-P(N\le7)\approx\mathbf{0.051}$ (this requires adding up the first eight terms; see the code).

```python
from scipy.stats import binom, poisson
print(round(binom.pmf(0, 30, 0.03), 3), round(binom.sf(1, 30, 0.03), 3), round(poisson.pmf(0, 4), 4), round(poisson.sf(7, 4), 3))
```
<!--output-->
```text
0.401 0.227 0.0183 0.051
```

### Solution 1.8

The standard error is $\sigma/\sqrt n$: $80/8=10$ dollars for $n=64$, $80/16=5$ dollars for $n=256$ (quadrupling $n$ divides it by 2). For \$2.50: $\sqrt n=80/2.5=32$, hence $n=1{,}024$.

```python
print(80 / np.sqrt(64), 80 / np.sqrt(256), (80 / 2.5) ** 2)
```
<!--output-->
```text
10.0 5.0 1024.0
```

### Solution 1.9

$\hat p=120/400=30\%$. Standard error: $\sqrt{0.3\times0.7/400}\approx0.0229$; margin: $1.96\times0.0229\approx0.045$; Wald interval: **[25.5%, 34.5%]**. It excludes 25%, though only just: we can say, at the 95% confidence level, that the rate exceeds 25%, but by a narrow margin. The Wilson interval, [25.7%, 34.7%], is shifted slightly toward 50% and leads to the same conclusion.

```python
print(np.round(T.proportion_ci(120, 400), 4), np.round(T.proportion_ci(120, 400, method="wilson"), 4))
```
<!--output-->
```text
[0.2551 0.3449] [0.2572 0.3466]
```

### Solution 1.10

(a) $n=(1.96\times80/4)^2=39.2^2\approx1{,}536.6$, that is **1,537** orders (we round up to the next whole number). (b) $n=1.96^2\times0.3\times0.7/0.03^2\approx896.4$, that is **897** respondents. (c) $n'=897/(1+896/2000)=897/1.448\approx619.5$, that is **620** respondents: the finite population reduces the required number by about 30%.

```python
print(int(np.ceil((1.96 * 80 / 4) ** 2)), int(np.ceil(1.96 ** 2 * 0.21 / 0.03 ** 2)), int(np.ceil(897 / (1 + 896 / 2000))))
```
<!--output-->
```text
1537 897 620
```

### Solution 1.11

$\bar x=3$, $\bar y=4$. Deviations of $x$: −2, −1, 0, 1, 2; deviations of $y$: −2, 0, 1, 0, 1. Products: 4, 0, 0, 0, 2, which add up to 6. $\sum(x-\bar x)^2=10$, $\sum(y-\bar y)^2=6$. So $r=6/\sqrt{10\times6}=6/7.746\approx\mathbf{0.775}$ and $r^2\approx0.6$: about 60% of the variation in orders is "shared" with that of the spend along a straight line. With **five** points, this number is very unstable.

```python
x = np.array([1, 2, 3, 4, 5]); y = np.array([2, 4, 5, 4, 5]); print(round(np.corrcoef(x, y)[0, 1], 3), round(np.corrcoef(x, y)[0, 1] ** 2, 2))
```
<!--output-->
```text
0.775 0.6
```

### Solution 1.12

(a) Three explanations: (1) customers who open the emails are already **more engaged** (they like the shop, they were already buying a lot): confounding; (2) a customer who has just bought something is more likely to **open** the follow-up emails (reverse causation); (3) opening is more frequent among customers with a loyalty card and a valid address, who buy more (confounding by profile). (b) Draw **at random** half of the customers (among those who gave their consent) to receive the email, while the other half does not, and compare the purchase rate over a period fixed in advance. Compare **all** the customers of each group, whether or not they opened the email: keeping only the openers would bring the confounding back. (c) $n=2\times2.8^2\times0.11\times0.89/0.02^2\approx\mathbf{3{,}838}$ customers per group.

```python
print(round(2 * (1.96 + 0.84) ** 2 * 0.11 * 0.89 / 0.02 ** 2))
```
<!--output-->
```text
3838
```

### Solution 1.13

(a) $80\times1.25=100$, then $100\times0.80=80$: the final price is **\$80**, and the total change is **0%** (+25% then −20% cancel out exactly: $1.25\times0.8=1$). (b) Price before tax: $96/1.2=80$ dollars. (c) In **percentage points**: +10 points. In **percent**: $(45-35)/35\approx+28.6\%$.

```python
print(80 * 1.25 * 0.8, 96 / 1.2, 45 - 35, round((45 / 35 - 1) * 100, 1))
```
<!--output-->
```text
80.0 80.0 10 28.6
```

### Solution 1.14

(a) Price before tax: $18/(1-0.35)\approx27.69$ dollars; price with tax: $27.69\times1.2\approx33.23$ dollars. (b) Gross margin: $27.69-18=9.69$ dollars; markup rate: $9.69/18\approx53.8\%$ (we find $0.35/0.65=0.538$ again). (c) With +35% on the cost, the price before tax is $18\times1.35=24.30$ dollars, the gross margin \$6.30, and the margin rate $6.30/24.30\approx25.9\%$, well below the 35% you wanted.

```python
bt = 18 / (1 - 0.35); print(round(bt, 2), round(bt * 1.2, 2), round((bt - 18) / 18 * 100, 1), round((18 * 1.35 - 18) / (18 * 1.35) * 100, 1))
```
<!--output-->
```text
27.69 33.23 53.8 25.9
```
