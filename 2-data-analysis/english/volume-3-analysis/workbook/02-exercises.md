# Chapter 2: Hypothesis Tests, A/B Tests, and Correlation — exercises and applications

> 🧭 **This workbook chapter** goes with chapter 2 of the book. It contains **eight guided applications** (small studies that you redo on the shop's data) and **fourteen exercises** of increasing difficulty (⭐ calculation by hand, ⭐⭐ calculation and interpretation, ⭐⭐⭐ complete study), all with solutions at the end. Each exercise points to the section of the book that it extends.

A single cell loads the libraries and the data. All the applications rely on it: if you work in a notebook, run it once.

```python
import sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np, pandas as pd
from scipy import stats
import tools_ch02 as O

d = O.load()
email, site, days, orders, lines, returns, products = (
    d.email, d.site, d.days, d.orders, d.lines, d.returns, d.products)
print(len(email), "contacts;", len(site), "sessions;", len(days), "days;", len(orders), "orders")
```
<!--output-->
```text
12000 contacts; 38622 sessions; 1096 days; 36395 orders
```

```python hide
import matplotlib
matplotlib.use("Agg")
```

## Applications

### Application 2.1 — Building a p-value by shuffling (section 2.1)

**Goal.** Recover the p-value of a test **without a formula**, by shuffling the labels, on the **click** of the email (and not on the purchase).

**Step 1: the observed gap.**

```python
click = email["clicked"].values
is_b = (email["group"] == "B").values
gap = click[is_b].mean() - click[~is_b].mean()
print("click rate A:", round(click[~is_b].mean(), 4), "| B:", round(click[is_b].mean(), 4), "| gap:", round(gap, 4))
```
<!--output-->
```text
click rate A: 0.0388 | B: 0.0488 | gap: 0.01
```

**Step 2: the shuffling.** We shuffle the 12,000 results and recompute the gap, 5,000 times.

```python
rng = np.random.default_rng(11)
gaps = np.empty(5000)
for k in range(5000):
    m = rng.permutation(click)
    gaps[k] = m[:6000].mean() - m[6000:].mean()
print("share of shuffles whose absolute gap reaches the observed gap:", np.mean(np.abs(gaps) >= abs(gap)))
```
<!--output-->
```text
share of shuffles whose absolute gap reaches the observed gap: 0.0094
```

**Step 3: compare with the formula.**

```python
x = email.groupby("group")["clicked"].sum()
res = O.two_proportions(x["A"], 6000, x["B"], 6000)
print({k: round(float(v), 4) for k, v in res.items() if k in ("gap", "z", "p")})
```
<!--output-->
```text
{'gap': 0.01, 'z': 2.6754, 'p': 0.0075}
```

**Your turn.** Are the two p-values close? Why is the p-value of the click much smaller than that of the purchase (0.143)? *(Hint below: look at the gap in number of clicks, and at the counts.)*

> 💡 **Hint.** There are 60 more clicks in B; the relative gap is large (+26%), whereas for the purchase, 28 more buyers represent +16%: for the same sample size, a larger relative gap, on a more frequent event, is harder to put down to chance.

### Application 2.2 — Reading an email test from start to finish (section 2.2)

**Goal.** Write a small function that produces the result line of a test (rates, gap, interval, p-value, minimum detectable effect), and apply it to three populations.

```python
from scipy.optimize import brentq

def reading(df, col):
    t = df.groupby("group")[col].agg(["sum", "size"])
    r = O.two_proportions(t.loc["A", "sum"], t.loc["A", "size"], t.loc["B", "sum"], t.loc["B", "size"])
    n = t["size"].mean()
    mde = brentq(lambda p2: O.size_two_proportions(r["pa"], p2) - n, r["pa"] + 1e-6, 0.9) - r["pa"]
    return [f"{r['pa']:.2%}", f"{r['pb']:.2%}", f"{r['gap']*100:+.2f}",
            f"[{r['ci_low']*100:+.2f}, {r['ci_high']*100:+.2f}]", round(r["p"], 3), f"{mde*100:.2f}"]

populations = [("all contacts", email), ("customers only", email[email["is_customer"] == 1]),
               ("other contacts", email[email["is_customer"] == 0])]
rows = [[name] + reading(subset, "purchase_7d") for name, subset in populations]
columns = ["population", "A", "B", "gap (pts)", "95% CI", "p", "MDE (pts)"]
print(pd.DataFrame(rows, columns=columns).to_string(index=False))
```
<!--output-->
```text
    population     A     B gap (pts)         95% CI     p MDE (pts)
  all contacts 2.92% 3.38%     +0.47 [-0.16, +1.09] 0.143      0.92
customers only 3.00% 3.63%     +0.63 [-0.27, +1.54] 0.172      1.36
other contacts 2.83% 3.13%     +0.30 [-0.56, +1.16] 0.492      1.33
```

**Your turn.** In which population is the gap largest? Is it any more **demonstrated** there? Compare the MDE (the minimum detectable effect at 80% power) with the observed gap, and say why this table does not allow you to conclude that there is a difference **between** the populations.

### Application 2.3 — Sample ratio mismatch, devices, and subgroups (section 2.2)

**Goal.** Apply the reading sequence of an A/B test to the checkout page.

```python
n = site["group"].value_counts().sort_index()
print("split:", n.to_dict(), "| chi-square 50/50, p =", f"{stats.chisquare(n.values).pvalue:.1e}")
rows, pv = [], []
for dev in ["mobile", "desktop", "tablet"]:
    t = site[site["device"] == dev].groupby("group")["ordered"].agg(["sum", "size"])
    r = O.two_proportions(t.loc["A", "sum"], t.loc["A", "size"], t.loc["B", "sum"], t.loc["B", "size"])
    rows.append([dev, round(r["gap"] * 100, 2), round(r["p"], 3)]); pv.append(r["p"])
res = pd.DataFrame(rows, columns=["device", "gap (pts)", "raw p"]).assign(holm=np.round(O.holm(pv), 3))
print(res.to_string(index=False))
```
<!--output-->
```text
split: {'A': 20048, 'B': 18574} | chi-square 50/50, p = 6.4e-14
 device  gap (pts)  raw p  holm
 mobile       0.57  0.025 0.075
desktop      -0.51  0.090 0.179
 tablet      -0.91  0.267 0.267
```

**Your turn.** Redo the split **by visitor** (`new_visitor`: 0 or 1): which gaps, which p-values, and which correction do you apply? Conclude in one sentence for the owner.

### Application 2.4 — Peeking, on your own (section 2.2)

**Goal.** Measure the risk of a false positive according to the number of looks, and test two remedies.

```python
rng = np.random.default_rng(5)
P = np.array([O.p_aa(rng, n_days=21, per_day=900) for _ in range(3000)])
weekly = [6, 13, 20]
print("false positives, a single look (day 21):", round((P[:, -1] < 0.05).mean(), 3))
print("three looks (days 7, 14, 21):", round((P[:, weekly] < 0.05).any(axis=1).mean(), 3))
print("every day:", round((P < 0.05).any(axis=1).mean(), 3))
print("three looks, Bonferroni level (0.05 / 3):", round((P[:, weekly] < 0.05 / 3).any(axis=1).mean(), 3))
```
<!--output-->
```text
false positives, a single look (day 21): 0.047
three looks (days 7, 14, 21): 0.099
every day: 0.252
three looks, Bonferroni level (0.05 / 3): 0.036
```

**Your turn.** What significance level would the **daily** check (21 looks) need to keep an overall risk of 5% at most with the Bonferroni correction? What is the price in power? *(Compute the level, then the sample size required at that level with `O.size_two_proportions`, which accepts the argument `alpha`.)*

### Application 2.5 — Correlation within the same season (section 2.3)

**Goal.** Compare the raw correlation with the correlation "within the same month", and measure their uncertainty.

```python
def within_month(v):
    return v - v.groupby(days["month"]).transform("mean")

x, y = days["rain_mm"], days["order_count"]
for name, (u, w) in {"raw": (x, y), "within the same month": (within_month(x), within_month(y))}.items():
    r, p = stats.pearsonr(u, w)
    z, se = np.arctanh(r), 1 / np.sqrt(len(u) - 3)
    print(f"rain × orders, {name}: r = {r:.3f} (CI {np.tanh(z - 1.96 * se):.3f} to {np.tanh(z + 1.96 * se):.3f}), "
          f"Spearman = {stats.spearmanr(u, w)[0]:.3f}")
```
<!--output-->
```text
rain × orders, raw: r = -0.034 (CI -0.093 to 0.025), Spearman = -0.046
rain × orders, within the same month: r = -0.015 (CI -0.074 to 0.045), Spearman = -0.029
```

**Your turn.** Does rain reduce orders? The built-in truth says: −8% for the Shop channel, +5% for the Website channel. What becomes of the overall effect when the two channels offset each other? Redo the calculation **by channel** (number of orders of the shop, then of the website, per day) from `orders`.

### Application 2.6 — Series with a trend: spurious correlation (section 2.3)

**Goal.** Measure how often false correlations appear on independent series of different lengths.

```python
def correlated_share(length, trials=2000):
    walks = [np.random.default_rng(g).normal(size=(2, length)).cumsum(axis=1) for g in range(trials)]
    r = np.array([np.corrcoef(w)[0, 1] for w in walks])
    v = np.array([np.corrcoef(np.diff(w))[0, 1] for w in walks])
    return (np.abs(r) > 0.5).mean(), (np.abs(v) > 0.5).mean()

for length in (12, 36, 120):
    a, b = correlated_share(length)
    print(f"{length:4d} points: |r| > 0.5 on the levels {a:.2f} | on the changes {b:.3f}")
```
<!--output-->
```text
  12 points: |r| > 0.5 on the levels 0.40 | on the changes 0.106
  36 points: |r| > 0.5 on the levels 0.41 | on the changes 0.001
 120 points: |r| > 0.5 on the levels 0.38 | on the changes 0.000
```

**Your turn.** How does the frequency of false correlations change as the series gets longer? Why does a longer series **not help** for levels (whereas it does help for independent observations)?

### Application 2.7 — Choosing the test for five questions (section 2.4)

**Goal.** Answer five questions from the owner with the right test, justifying each choice.

```python
o25 = orders[orders["order_date"] >= "2025-01-01"]
l25 = lines.merge(orders[["order_id", "channel", "order_date"]], on="order_id")
l25 = (l25[l25["order_date"] >= "2025-01-01"]
       .assign(returned=lambda t: t["line_id"].isin(returns["line_id"]).astype(int)))
value = {c: g["order_value"] for c, g in o25.groupby("channel")}
per_day = o25.groupby(["order_date", "channel"]).size().unstack(fill_value=0)
promo = days["promo_active"] == 1
# returns by channel: chi-square
q1 = stats.chi2_contingency(pd.crosstab(l25["channel"], l25["returned"]))[1]
# order value, website against shop: Welch
q2 = stats.ttest_ind(value["Website"], value["Shop"], equal_var=False).pvalue
# promotion: Mann-Whitney
q3 = stats.mannwhitneyu(days.loc[promo, "order_count"], days.loc[~promo, "order_count"]).pvalue
# website against shop, per day: paired
q4 = stats.ttest_rel(per_day["Website"], per_day["Shop"]).pvalue
# order value across the three channels: ANOVA
q5 = stats.f_oneway(*value.values()).pvalue
names = ["returns × channel", "order value Website vs Shop", "orders promo",
         "Website vs Shop per day", "order value × 3 channels"]
print({k: float(f"{p:.3g}") for k, p in zip(names, [q1, q2, q3, q4, q5])})
```
<!--output-->
```text
{'returns × channel': 4.31e-75, 'order value Website vs Shop': 0.345, 'orders promo': 0.029, 'Website vs Shop per day': 3.79e-09, 'order value × 3 channels': 0.639}
```

**Your turn.** For each question, say what additional information (size of the effect, interval) you would give the owner besides the p-value.

### Application 2.8 — Size and duration of a test (section 2.5)

**Goal.** Plan a test of the checkout page: sample size, duration, minimum effect.

```python
sessions_per_day = len(site) / site["date"].nunique()
base = site.loc[site["group"] == "A", "ordered"].mean()
rows = []
for rel in (0.10, 0.15, 0.25):
    n = O.size_two_proportions(base, base * (1 + rel))
    rows.append([f"+{rel:.0%}", round(n), round(2 * n / sessions_per_day, 1)])
print("baseline conversion:", round(base * 100, 2), "% | sessions per day during the test:", round(sessions_per_day))
print(pd.DataFrame(rows, columns=["relative improvement", "sessions per group", "days needed"]).to_string(index=False))
```
<!--output-->
```text
baseline conversion: 3.53 % | sessions per day during the test: 1839
relative improvement  sessions per group  days needed
                +10%               44938         48.9
                +15%               20427         22.2
                +25%                7679          8.4
```

**Your turn.** The actual test lasted 21 days. What relative improvement could it have detected with 80% power? And if we consider only the **mobile** sessions (60% of the traffic)?

## Exercises

### Exercise 2.1 ⭐ — Reading a p-value (section 2.1)
A test gives $p=0.03$ for the gap in conversion rates between two pages. For each sentence, say whether it is correct: (a) "there is a 3% chance that the pages are equivalent"; (b) "if the pages were equivalent, a gap at least this large would be observed in 3% of draws"; (c) "the effect is large"; (d) "the result proves that the new page is better"; (e) "with $p=0.08$ we would have concluded that there is no effect".

### Exercise 2.2 ⭐ — The $z$-test by hand (section 2.1)
Group A: 180 buyers out of 6,000; group B: 204 out of 6,000. Compute the two rates, the overall proportion, the standard error under $H_0$, the $z$ statistic, and the approximate p-value (read from the normal distribution: $P(|Z|>1.25)\approx0.21$).

### Exercise 2.3 ⭐ — Confidence interval of the gap (section 2.1)
For the data of exercise 2.2, compute the 95% confidence interval of the gap $p_B-p_A$ (with the standard error **without** the null hypothesis). Does it contain zero? What do you recommend?

### Exercise 2.4 ⭐ — Two errors (section 2.1)
Classify: (a) you roll out a new page that brings nothing; (b) you drop a new page that would have brought +0.5 points; (c) you announce a "significant" effect found by testing 20 subgroups. For each case: type I or type II error? What makes this error more frequent (the significance level, the sample size, the number of tests)?

### Exercise 2.5 ⭐⭐ — Sample ratio mismatch by hand (section 2.2)
A test planned at 50/50 gives 10,300 sessions in A and 9,700 in B. Compute the chi-square of the split (expected value: 10,000 each), then the p-value ($P(\chi^2_1>18)\approx2\times10^{-5}$). What do you do before reading the conversions?

### Exercise 2.6 ⭐⭐ — Holm's correction by hand (section 2.2)
Four subgroups give the p-values 0.010, 0.020, 0.030, and 0.200. Apply the **Bonferroni** correction (multiply by 4), then **Holm's** (multiply the smallest by 4, the next by 3, and so on, keeping the adjusted p-values nondecreasing). Which subgroups remain significant at 5% in each case?

### Exercise 2.7 ⭐⭐ — Comparing two means (section 2.1)
Average order value of group A: \$100 (standard deviation 80, 400 orders); group B: \$108 (standard deviation 85, 400 orders). Compute the standard error of the difference, Welch's $t$ statistic, and the approximate p-value ($P(|T|>1.37)\approx0.17$). What can you say about the \$8 gap?

### Exercise 2.8 ⭐⭐ — Sample size with the formula (section 2.5)
The current conversion rate is 4.0%. How many sessions per group does it take to detect an improvement to 4.6% (+15% in relative terms) with 80% power and a significance level of 5%? At 20,000 sessions per day in total, how many days?

### Exercise 2.9 ⭐⭐ — Pearson by hand (section 2.3)
Six days: spend (\$100, 150, 200, 250, 300, 350) and orders (22, 30, 29, 41, 38, 52). Compute Pearson's correlation coefficient from the deviations from the mean.

### Exercise 2.10 ⭐⭐ — Spearman and an outlier (section 2.3)
With the data of exercise 2.9, compute Spearman's coefficient from the ranks. Then replace 52 with 150: what happens to Pearson and Spearman?

### Exercise 2.11 ⭐⭐⭐ — The promotion test and the season (section 2.3)
Compute the correlation between `promo_active` and `order_count` (raw, then within the same month), then the estimated effect of the promotion by a regression of `log(order_count)` on the promotion, the month, and the day of the week. Compare with the built-in effect of +18%. What do you conclude about reading a raw correlation?

### Exercise 2.12 ⭐⭐ — Choosing and running a test (section 2.4)
Is the return rate different between the website and social media in 2025? State the variable, the groups, and the test; run it; report the gap, its interval, and the p-value; compute Cramér's V or the effect size.

### Exercise 2.13 ⭐⭐⭐ — Simulating a power curve (section 2.5)
For a baseline rate of 3.0% and an improvement of 0.4 points, estimate by simulation the power for 5,000, 10,000, 20,000, and 40,000 contacts per group; compare with the formula. From what size does it exceed 80%?

### Exercise 2.14 ⭐⭐⭐ — Writing the report of a test (section 2.2)
Go back to the checkout page on **mobile only**: split, conversion of A and B, gap, interval, p-value, minimum detectable effect. Write the report in six lines (goal, design, checks, results, interpretation, decision), and say what would have to be done to conclude.

## Hints for the "Your turn" questions

- **2.1.** The two p-values are close (0.0094 by shuffling, 0.0075 with the formula): the click is "significant" whereas the purchase is not, because the relative gap is larger (+26%) on a more frequent event (233 and 293 clicks, against 175 and 203 purchases).
- **2.2.** The gap is largest among customers (+0.63 points, against +0.47 for everyone and +0.30 for the other contacts), but none of them is demonstrated (p = 0.17 and 0.49 for the two subgroups), and the intervals **overlap widely**: we cannot conclude that there is a difference **between** populations. The direct calculation confirms it: the difference between the two gaps is 0.33 points, with an interval of about −0.9 to +1.6 points. In each subgroup, the minimum detectable effect (1.36 and 1.33 points) is larger than the observed gap: the half-samples are too small.
- **2.3.** Two subgroups, hence two tests: we apply Holm (or Bonferroni) to these two p-values; the gap is +0.21 points for returning visitors (p = 0.48) and +0.13 points for new ones (p = 0.59), and both adjusted p-values are 0.95: nothing is demonstrated. The sentence for the owner: "the test has a sample ratio mismatch; nothing is demonstrated overall; the possible effect on mobile needs to be confirmed by a new test."
- **2.4.** With 21 looks, the Bonferroni level is 0.05/21 ≈ 0.0024; the price in power is measured in sample size: for the same power, we need about 1.9 times as many sessions (the factor $(z_{0.0012}+z_\beta)^2/(z_{0.025}+z_\beta)^2\approx15.0/7.85$).
- **2.5.** The correlation between rain and total orders is almost zero (−0.034 raw, −0.015 within the same month): the opposite effects by channel (−8% Shop, +5% Website) partly offset each other in the total. If we separate the channels, within the same month, the expected signs appear (−0.06 for the shop, +0.03 for the website), but neither is significant (p = 0.06 and 0.31): effects this small are hard to see in the daily noise.
- **2.6.** The share of pairs of independent series with $|r|>0.5$ stays close to 40% **whatever the length** (0.40, 0.41, and 0.38): a longer series does not make the random walks look any more independent; on the changes, the share falls to almost nothing from 36 points on.
- **2.7.** Returns × channel: a very clear gap (p of the order of $10^{-75}$): give the rates by channel (3.3%, 6.9%, 8.8%); order value, website against shop: a gap of −\$1.45 and its interval (−\$4.5 to +\$1.6); promotion: the gap between means (+2.6 orders per day) and its limit (season); website against shop, per day: an average gap of 1.74 orders per day (interval from 1.2 to 2.3); order value across the three channels: pairwise gaps (Tukey).
- **2.8.** The test lasted 21 days at 1,839 sessions per day (38,622 sessions, 19,300 per group): it could detect about +0.55 points (+16% in relative terms); on mobile alone (11,700 per group), the minimum detectable effect rises to +0.72 points.

## Solutions

### Solution 2.1
(a) **False**: the p-value assumes equivalence, it does not give its probability. (b) **Correct**: this is the definition. (c) **False**: the p-value measures surprise, not size. (d) **False**: a well-designed experiment allows us to talk about a cause, but "proves" is too strong; the gap remains subject to uncertainty. (e) **False**: $p>0.05$ means "we cannot settle the question", not "no effect".

### Solution 2.2
Rates: $p_A=180/6{,}000=0.030$, $p_B=204/6{,}000=0.034$; gap $=0.004$. Overall proportion: $\hat p=384/12{,}000=0.032$. Standard error under $H_0$: $\sqrt{0.032\times0.968\times(1/6000+1/6000)}=\sqrt{1.0325\times10^{-5}}\approx0.00321$. So $z=0.004/0.00321\approx1.25$ and $p\approx0.21$. Check:

```python
r = O.two_proportions(180, 6000, 204, 6000)
print("z =", round(r["z"], 3), "| p =", round(r["p"], 3))
```
<!--output-->
```text
z = 1.245 | p = 0.213
```

### Solution 2.3
Standard error without $H_0$: $\sqrt{0.03\times0.97/6000+0.034\times0.966/6000}=\sqrt{4.85\times10^{-6}+5.47\times10^{-6}}\approx0.00321$. Interval: $0.004\pm1.96\times0.00321=0.004\pm0.0063$, that is, from **−0.23 to +1.03 points**. It contains zero: the gap is not demonstrated. But the interval also contains values that would matter (+1 point): the test does not say "no effect", it says "uncertain"; a larger sample is needed.

```python
print(round(r["ci_low"] * 100, 2), "to", round(r["ci_high"] * 100, 2), "points")
```
<!--output-->
```text
-0.23 to 1.03 points
```

### Solution 2.4
(a) False positive: **type I**; it becomes more frequent with a lax significance level or many tests. (b) False negative: **type II**; it becomes more frequent when the sample is small (low power). (c) Probable false positive: **type I**, inflated by **multiple comparisons** (out of 20 tests with no effect, we expect one at 5%). Remedy: correct (Holm, Bonferroni) or announce the subgroups in advance.

### Solution 2.5
$\chi^2=(10{,}300-10{,}000)^2/10{,}000+(9{,}700-10{,}000)^2/10{,}000=9+9=18$; $p\approx2\times10^{-5}$: chance does not explain such a gap, the mismatch is almost certain. Before reading the conversions: **look for the cause** (by device, by day, by source), and conclude only once the split has been explained or corrected.

```python
print(stats.chisquare([10300, 9700]))
```
<!--output-->
```text
Power_divergenceResult(statistic=np.float64(18.0), pvalue=np.float64(2.2090496998585475e-05))
```

### Solution 2.6
Bonferroni: 0.040, 0.080, 0.120, 0.800. Holm: $0.010\times4=0.040$; $0.020\times3=0.060$; $0.030\times2=0.060$ (we keep the maximum of what comes before); $0.200\times1=0.200$. At 5%, **only one** subgroup remains significant in both cases (the first). Holm is less conservative than Bonferroni: its adjusted p-values are smaller or equal (0.06 against 0.08 and 0.12).

```python
print(O.holm([0.010, 0.020, 0.030, 0.200]).round(3), (np.array([0.010, 0.020, 0.030, 0.200]) * 4).clip(max=1))
```
<!--output-->
```text
[0.04 0.06 0.06 0.2 ] [0.04 0.08 0.12 0.8 ]
```

### Solution 2.7
Standard error: $\sqrt{80^2/400+85^2/400}=\sqrt{16+18.06}\approx5.84$; $t=8/5.84\approx1.37$; $p\approx0.17$. The \$8 gap is not demonstrated: the 95% interval runs from about −\$3.4 to +\$19.4. It contains zero as well as large gaps: more data would be needed.

```python
t = stats.ttest_ind_from_stats(108, 85, 400, 100, 80, 400, equal_var=False)
print(t, "| CI:", round(8 - 1.96 * 5.836, 1), "to", round(8 + 1.96 * 5.836, 1))
```
<!--output-->
```text
Ttest_indResult(statistic=np.float64(1.370729398009982), pvalue=np.float64(0.17084614867447198)) | CI: -3.4 to 19.4
```

### Solution 2.8
$(1.96+0.84)^2\approx7.85$; $p_1(1-p_1)+p_2(1-p_2)=0.04\times0.96+0.046\times0.954=0.0384+0.0439=0.0823$; $(p_2-p_1)^2=0.006^2=3.6\times10^{-5}$; so $n\approx7.85\times0.0823/3.6\times10^{-5}\approx17{,}900$ per group, or **35,900 sessions** in total, hence **about 1.8 days** of traffic at 20,000 sessions per day (round up to **one whole week** to cover the cycle).

```python
n = O.size_two_proportions(0.04, 0.046)
print(round(n), "per group |", round(2 * n / 20000, 2), "days")
```
<!--output-->
```text
17940 per group | 1.79 days
```

### Solution 2.9
Means: $\bar x=225$, $\bar y=35.33$. Deviations of $x$: −125, −75, −25, 25, 75, 125; deviations of $y$: −13.33, −5.33, −6.33, 5.67, 2.67, 16.67. Sum of the products $=1{,}666.7+400+158.3+141.7+200+2{,}083.3=4{,}650$; $\sum(x-\bar x)^2=43{,}750$; $\sum(y-\bar y)^2=563.3$; $r=4{,}650/\sqrt{43{,}750\times563.3}\approx0.937$.

```python
x = np.array([100, 150, 200, 250, 300, 350]); y = np.array([22, 30, 29, 41, 38, 52])
print(round(np.corrcoef(x, y)[0, 1], 3))
```
<!--output-->
```text
0.937
```

### Solution 2.10
Ranks of $x$: 1, 2, 3, 4, 5, 6; ranks of $y$: 1, 3, 2, 5, 4, 6; squared differences: 0, 1, 1, 1, 1, 0, which makes 4; $\rho=1-6\times4/(6\times35)=0.886$. When we replace 52 with 150, the **rank** of the last point does not change (it is still the largest): Spearman stays at **0.886**, whereas Pearson falls to **0.743** (the extreme point pulls the line). That is the point of Spearman: **robustness**.

```python
y2 = y.copy(); y2[-1] = 150
print(round(stats.spearmanr(x, y)[0], 3), round(np.corrcoef(x, y2)[0, 1], 3), round(stats.spearmanr(x, y2)[0], 3))
```
<!--output-->
```text
0.886 0.743 0.886
```

### Solution 2.11
The raw correlation between promotion and orders is weak; within the same month it rises, because promotions fall mostly in slack periods; the regression that controls for the month and the day of the week recovers an effect close to +18%.

```python
import statsmodels.formula.api as smf
dm = days["promo_active"] - days.groupby("month")["promo_active"].transform("mean")
dy = days["order_count"] - days.groupby("month")["order_count"].transform("mean")
m = smf.ols("np.log(order_count) ~ promo_active + C(month) + C(weekday)", data=days).fit()
print("raw:", round(days[["promo_active", "order_count"]].corr().iloc[0, 1], 3),
      "| within the same month:", round(np.corrcoef(dm, dy)[0, 1], 3),
      "| estimated effect:", f"{np.exp(m.params['promo_active']) - 1:+.1%}")
```
<!--output-->
```text
raw: 0.068 | within the same month: 0.185 | estimated effect: +19.4%
```

The lesson: a raw correlation close to zero is not evidence of no effect when a confounder (the season) acts in the opposite direction.

### Solution 2.12
Binary variable (return of the line), two independent groups: **$z$-test of two proportions** (or chi-square). We report the gap, the interval, and the p-value; the effect size is given by the gap itself (in points) or by Cramér's V.

```python
t = l25[l25["channel"].isin(["Website", "Social"])].groupby("channel")["returned"].agg(["sum", "size"])
r = O.two_proportions(t.loc["Social", "sum"], t.loc["Social", "size"], t.loc["Website", "sum"], t.loc["Website", "size"])
print(t.assign(rate=(t["sum"] / t["size"]).round(4)).to_string())
print("Website − Social:", round(r["gap"] * 100, 2), "points, CI [", round(r["ci_low"] * 100, 2), ",",
      round(r["ci_high"] * 100, 2), "], p =", round(r["p"], 4))
```
<!--output-->
```text
          sum   size    rate
channel                     
Social    228   3288  0.0693
Website  1229  13928  0.0882
Website − Social: 1.89 points, CI [ 0.9 , 2.88 ], p = 0.0005
```

The website has a higher return rate than social media; the gap is significant, and of a size that matters (almost 2 points on 7%).

### Solution 2.13
See the table below: power grows with the sample size; it exceeds 80% at around 30,000 contacts per group (the formula gives 30,400).

```python
rng = np.random.default_rng(3)
from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import proportion_effectsize
rows = []
for n in (5000, 10000, 20000, 40000):
    sim = O.simulated_power(rng, 0.030, 0.034, n)
    theo = NormalIndPower().power(proportion_effectsize(0.034, 0.030), nobs1=n, alpha=0.05)
    rows.append([n, round(sim, 3), round(theo, 3)])
print(pd.DataFrame(rows, columns=["per group", "simulated", "formula"]).to_string(index=False))
print("sample size for 80%:", round(O.size_two_proportions(0.030, 0.034)))
```
<!--output-->
```text
 per group  simulated  formula
      5000      0.205    0.206
     10000      0.359    0.363
     20000      0.620    0.623
     40000      0.895    0.895
sample size for 80%: 30387
```

### Solution 2.14
The calculation:

```python
m = site[site["device"] == "mobile"]
n = m["group"].value_counts().sort_index()
t = m.groupby("group")["ordered"].agg(["sum", "size"])
r = O.two_proportions(t.loc["A", "sum"], t.loc["A", "size"], t.loc["B", "sum"], t.loc["B", "size"])
n_mean = t["size"].mean()
mde = brentq(lambda p2: O.size_two_proportions(r["pa"], p2) - n_mean, r["pa"] + 1e-6, 0.9) - r["pa"]
print("split:", n.to_dict(), "| p (50/50) =", round(stats.chisquare(n.values).pvalue, 3))
print(f"A {r['pa']:.2%} | B {r['pb']:.2%} | gap {r['gap']*100:+.2f} pts, "
      f"CI [{r['ci_low']*100:+.2f}, {r['ci_high']*100:+.2f}], p = {r['p']:.3f} | MDE {mde*100:.2f} pts")
print("sample size per group to detect +0.6 points:", round(O.size_two_proportions(r["pa"], r["pa"] + 0.006)))
```
<!--output-->
```text
split: {'A': 11688, 'B': 11625} | p (50/50) = 0.68
A 3.64% | B 4.21% | gap +0.57 pts, CI [+0.07, +1.07], p = 0.025 | MDE 0.72 pts
sample size per group to detect +0.6 points: 16484
```

Report: (1) **Goal**: does the new page increase conversion on mobile? (2) **Design**: random draw by session, metric = order, three weeks; this subgroup was chosen **after** seeing the data (a weak point). (3) **Checks**: on mobile, the split is balanced (11,688 against 11,625); the sample ratio mismatch of the overall test comes from desktop. (4) **Results**: +0.57 points (CI +0.07 to +1.07), p = 0.025. (5) **Interpretation**: significant at 5%, but the subgroup was chosen after the fact (Holm's adjustment gives 0.075); the minimum detectable effect is larger than the observed gap. (6) **Decision**: do not roll out on the strength of this test alone; **run a new test on mobile only**, with the subgroup announced in advance and the sample size computed for +0.6 points (about 16,500 mobile sessions per group, according to the calculation above).
