## 1.1 Descriptive statistics: center, spread, shape

Describing a dataset means answering three questions: **around which value** do the observations lie (the center), **how far** are they from one another (the spread), and **what does** their distribution **look like** (the shape: symmetric or stretched, with or without extreme values). These three families of numbers are the **descriptive statistics**. They prove nothing: they **summarize**. But a good summary prevents half of all analysis mistakes, and a bad one (an average on its own, for example) creates plenty of them.

### 1.1.1 Summarizing order values: the center

To keep the calculations readable, let us start with **just nine orders**: the first nine recorded in the physical shop on April 15, 2025. Their values, in dollars, in the order in which they came in:

$$9.69,\;\; 207.56,\;\; 132.37,\;\; 258.83,\;\; 66.75,\;\; 22.56,\;\; 50.27,\;\; 48.74,\;\; 128.25.$$

**The mean** (or average) is the total divided by the number of observations:

$$\bar x=\frac{1}{n}\sum_{i=1}^{n}x_i=\frac{925.02}{9}=102.78\text{ dollars}.$$

It is the amount each order would have if we **shared the total out equally**. It is also the balance point: if we placed the nine amounts along a ruler, the ruler would balance at \$102.78.

**The median** is the middle value once the observations are sorted in increasing order: half of the orders are below it, half above. Let us sort them:

$$9.69,\;\; 22.56,\;\; 48.74,\;\; 50.27,\;\; \mathbf{66.75},\;\; 128.25,\;\; 132.37,\;\; 207.56,\;\; 258.83.$$

With nine values, it is the fifth one: **\$66.75**. (With an even number of values, we average the two middle ones.)

The two summaries differ by **\$36**, and this gap is a piece of information: a few large orders (\$207.56 and \$258.83) **pull the mean up** without touching the median. If we removed the \$258.83 order, the mean would drop to \$83.3 and the median to \$58.5; if we replaced it with \$2,588.30 (a misplaced decimal point), the mean would shoot up to \$361.6, while the median would not move. The median is **robust** to extreme values; the mean is not.

> 💡 **Mean and median in one picture.** The mean is the **center of gravity** of the distribution: it takes into account how far away each value is. The median is the **center of position**: it only looks at the order of the values. When the distribution is stretched to one side, the mean lets itself be dragged to that side; the median stays in the middle of the observations.

Two other summaries of the center are often useful. **The mode** is the most frequent value: it makes sense for a variable that takes few values (the number of lines per order), not for a dollar amount where almost every value is different (we then use the **modal class** of a histogram instead). **The trimmed mean** removes a percentage of the values at each end before averaging: it is a compromise between the mean (sensitive to extremes) and the median (which ignores them all).

Let us look at these four summaries over the shop's 36,395 orders.

```python
from scipy.stats import trim_mean
print(order_value.agg(["mean", "median"]).round(2).to_dict())
print("trimmed mean (5% removed at each end):", round(trim_mean(order_value, 0.05), 2))
print("mode of the number of lines per order:", lines.groupby("order_id").size().mode()[0])
```
<!--output-->
```text
{'mean': 100.38, 'median': 79.8}
trimmed mean (5% removed at each end): 92.44
mode of the number of lines per order: 2
```

```python hide
x9 = np.array([9.69, 207.56, 132.37, 258.83, 66.75, 22.56, 50.27, 48.74, 128.25])
ref9 = od[(od["order_date"] == "2025-04-15") & (od["channel"] == "Shop")]["order_value"].head(9).round(2).values
assert np.allclose(x9, ref9), (x9, ref9)
assert round(x9.sum(), 2) == 925.02 and round(x9.mean(), 2) == 102.78 and np.median(x9) == 66.75
x_without = np.delete(x9, 3)
assert round(x_without.mean(), 1) == 83.3 and round(np.median(x_without), 1) == 58.5
x_typo = x9.copy(); x_typo[3] = 2588.30
assert round(x_typo.mean(), 1) == 361.6 and np.median(x_typo) == 66.75
x = od["order_value"]
NUM("order_median", x.median())
NUM("order_trimmed", stats.trim_mean(x, 0.05))
NUM("gap_mean_median", x.mean() - x.median())
NUM("mode_lines", li.groupby("order_id").size().mode()[0])
nl = li.groupby("order_id").size()
NUM("share_mode_lines", (nl == nl.mode()[0]).mean() * 100)
p95 = x.quantile(0.95)
NUM("p95", p95)
ranked = np.sort(x.values)[::-1]
NUM("share_top10", ranked[: int(0.1 * len(ranked))].sum() / ranked.sum() * 100)
NUM("share_below_mean", (x < x.mean()).mean() * 100)
```
<!--output-->
```text
NUM order_median 79.8
NUM order_trimmed 92.43703941142351
NUM gap_mean_median 20.575251545541974
NUM mode_lines 2
NUM share_mode_lines 35.348262123918126
NUM p95 254.4509999999997
NUM share_top10 27.933476217591153
NUM share_below_mean 60.84352246187663
```

The gap between mean and median shows up again at full scale: **\$100.38** against **\$79.80**, that is, a \$21 difference. The trimmed mean (\$92.44) falls between the two. And the most telling fact is that **61% of orders are below the mean**: most of the orders the owner sees go by are smaller than the shop's "average order". As for the number of lines per order, it is most often **2** (this is the mode, reached by 35% of orders).

#### Which summary should you report?

No summary is good in itself: a summary is suited to the **question asked**.

| Question | Suitable summary | Why |
|---------------------------|----------------|---------------------------|
| How much does an order bring in **on average**, to forecast a month's revenue? | the **mean** | total = mean × number of orders; the mean preserves the total |
| What does a **typical** customer spend per order? | the **median** | it is not pulled up by the large orders |
| Above what amount is an order "large"? | a **percentile** (for example the 95th: \$254) | we want a threshold, not a center |
| What is the most common number of lines per order? | the **mode** | a variable with few values |

For the owner, the honest answer is therefore: "the average order value is \$100; **but** one order in two is below \$80, and the largest 10% of orders make up **28%** of revenue all by themselves". The mean is for forecasting, the median for describing. The two together say something that neither says alone.

> 📒 **Practice.** Workbook, chapter 1: application 1.1, exercise 1.1.

### 1.1.2 Measuring spread

Two shops can have the same average order value of \$100: one with orders all between \$90 and \$110, the other with orders from \$5 to \$900. The center does not tell them apart. **Spread** measures how far the observations are from one another.

**The range** is the difference between the largest and the smallest value: $258.83-9.69=249.14$ dollars for our nine orders. Simple, but fragile: it depends on only two observations.

**The quartiles** cut the sorted observations into four equal parts. The first quartile $Q_1$ leaves 25% of the values below it, the third quartile $Q_3$ leaves 75%. With $n$ sorted values, the most common method (the one used by Excel's `QUARTILE.INC`, and by R and pandas by default) looks for the value at position $1+p\,(n-1)$, interpolating between two neighboring observations when the position is not a whole number. For $n=9$: $Q_1$ is at position $1+0.25\times8=3$, which gives **\$48.74**, and $Q_3$ at position $1+0.75\times8=7$, which gives **\$132.37**. **The interquartile range** (IQR) is $Q_3-Q_1=83.63$ dollars: it is the range of the middle 50% of values, unaffected by extremes.

**The variance and the standard deviation** measure the **typical** distance from the observations to the mean. We start from the deviations $x_i-\bar x$, square them (so that positive and negative deviations do not cancel out), add them up, and divide by $n-1$:

$$s^2=\frac{1}{n-1}\sum_{i=1}^{n}(x_i-\bar x)^2,\qquad s=\sqrt{s^2}.$$

The calculation on our nine orders, with a mean of \$102.78:

| Order $x_i$ | Deviation $x_i-\bar x$ | Squared deviation |
|---:|---:|---:|
| 9.69 | −93.09 | 8,665.7 |
| 22.56 | −80.22 | 6,435.2 |
| 48.74 | −54.04 | 2,920.3 |
| 50.27 | −52.51 | 2,757.3 |
| 66.75 | −36.03 | 1,298.2 |
| 128.25 | 25.47 | 648.7 |
| 132.37 | 29.59 | 875.6 |
| 207.56 | 104.78 | 10,978.8 |
| 258.83 | 156.05 | 24,351.6 |
| **Sum** | 0 | **58,931.5** |

The deviations add up to 0 by construction (this is what defines the mean). The variance is $58{,}931.5/8\approx7{,}366.4$ (in squared dollars) and the standard deviation is $s=\sqrt{7{,}366.4}\approx\mathbf{85.83}$ dollars. The standard deviation is expressed in **the same unit** as the data, which makes it easy to interpret: an order is typically \$86 away from the mean.

> 💡 **Why divide by $n-1$ and not by $n$?** The deviations are measured from the mean **of the sample**, which is precisely the value that makes the sum of squared deviations as small as possible: they are automatically a little smaller than the deviations from the true (unknown) mean. Dividing by $n-1$ corrects this bias in the variance. We also say that, once the mean is known, **only $n-1$ deviations are free**: the last one follows from the others, since they add up to zero. With thousands of observations, the difference between $n$ and $n-1$ vanishes; with nine observations, it matters.

Finally, **the coefficient of variation** $\text{CV}=s/\bar x$ expresses the spread **relative** to the center. It lets you compare quantities with different units (order values in dollars and delivery times in days), provided they are positive and measured from a true zero: here, $85.83/102.78\approx0.84$.

Over all the orders:

```python
q1, q3 = order_value.quantile([0.25, 0.75])
print("quartiles:", round(q1, 2), round(q3, 2), "| interquartile range:", round(q3 - q1, 2))
print("standard deviation:", round(order_value.std(), 2), "| coefficient of variation:", round(order_value.std() / order_value.mean(), 2))
print("min and max:", order_value.min(), order_value.max())
```
<!--output-->
```text
quartiles: 42.9 135.4 | interquartile range: 92.5
standard deviation: 80.73 | coefficient of variation: 0.8
min and max: 2.32 987.9
```

```python hide
dev = x9 - x9.mean()
assert round((dev ** 2).sum(), 1) == 58931.5
assert round(np.quantile(x9, 0.25), 2) == 48.74 and round(np.quantile(x9, 0.75), 2) == 132.37
assert round(x9.std(ddof=1), 2) == 85.83 and round(x9.std(ddof=1) / x9.mean(), 2) == 0.84
q1, q3 = x.quantile([0.25, 0.75])
NUM("q1", q1); NUM("q3", q3); NUM("iqr", q3 - q1)
NUM("order_sd", x.std()); NUM("cv", x.std() / x.mean())
NUM("order_min", x.min()); NUM("order_max", x.max())
```
<!--output-->
```text
NUM q1 42.9
NUM q3 135.4
NUM iqr 92.5
NUM order_sd 80.73150469249322
NUM cv 0.804296910338142
NUM order_min 2.32
NUM order_max 987.9
```

The shop's order values have a standard deviation of **\$81** for a mean of \$100: a coefficient of variation of **0.80**, which is very high. The middle 50% of orders go from \$43 to \$135 (an IQR of \$92.50), while the smallest is worth \$2.32 and the largest \$988. There is a bit of everything, and that is why **the mean alone is a poor portrait** of the orders.

> 📒 **Practice.** Workbook, chapter 1: application 1.1, exercise 1.2.

### 1.1.3 Shape: skewness, tails, and outliers

The third aspect of a distribution is its **shape**. Let us draw the order values.

```python hide
fig, axs = plt.subplots(1, 2, figsize=(9.6, 3.6), gridspec_kw={"width_ratios": [2.3, 1]})
ax = axs[0]
ax.hist(x, bins=np.arange(0, 1001, 20), color=BLUE, alpha=0.75, edgecolor="white", linewidth=0.4)
ax.axvline(x.mean(), color=ORANGE, lw=2); ax.axvline(x.median(), color=VIOLET, lw=2, ls="--")
ax.set_ylim(0, 6700)
ax.text(x.mean() + 8, 6500, f"mean ${x.mean():.0f}", color=ORANGE, fontsize=9, va="top")
ax.text(x.mean() + 8, 6050, f"median ${x.median():.0f}", color=VIOLET, fontsize=9, va="top")
ax.set_xlim(0, 700); ax.set_xlabel("order value ($)"); ax.set_ylabel("number of orders"); ax.set_title("Histogram of order values")
ax = axs[1]
ax.boxplot(x, vert=True, widths=0.5, patch_artist=True, showfliers=True, flierprops=dict(marker="o", markersize=2, markerfacecolor=MUTED, markeredgecolor="none", alpha=0.5),
           boxprops=dict(facecolor="#cde2fb", edgecolor=BLUE), medianprops=dict(color=VIOLET, lw=2), whiskerprops=dict(color=BLUE), capprops=dict(color=BLUE))
ax.set_xticks([]); ax.set_ylabel("order value ($)"); ax.set_title("Box plot")
style.save(fig, "ch01-order-values.png")
```
<!--output-->
```text
figure: ch01-order-values.png
```

![The values of the shop's orders. Left, the histogram (classes of \$20): the distribution is stretched to the right, and the mean (orange) is larger than the median (violet). Right, the box plot: the box goes from the first to the third quartile, the line inside it is the median, and the points above the whisker are the values that the 1.5 interquartile range rule calls "outliers".](figures/ch01-order-values.png)

The histogram has the typical look of amounts: a **peak on the left** (many small orders) and a **long tail on the right** (a few very large orders). We say that the distribution is **right-skewed**. The **box plot** sums up the same information: the box contains the middle half of the orders ($Q_1$ to $Q_3$), the thick line is the median, the whiskers extend to the farthest values that are not considered extreme, and the isolated points are the extremes.

We measure asymmetry with the **coefficient of skewness**, the average of the standardized deviations raised to the third power:

$$g_1=\frac{1}{n}\sum_{i=1}^{n}\left(\frac{x_i-\bar x}{s}\right)^3.$$

(In this basic version, $s$ is computed by dividing by $n$.) It is 0 for a symmetric distribution, positive when the tail is on the right, and negative when it is on the left. The **kurtosis** (here the "excess" kurtosis: 0 for a normal curve) measures the weight of the **tails**: it is large when there are more extreme values than a normal curve would predict. Excel (`SKEW`, `KURT`) and pandas use the same version, corrected for small samples.

```python
print("skewness:", round(order_value.skew(), 2), "| kurtosis (excess):", round(order_value.kurt(), 2))
```
<!--output-->
```text
skewness: 1.85 | kurtosis (excess): 5.8
```

#### Outliers: a rule, not a verdict

When is a value an "outlier"? **Tukey's** rule (the one that draws the whiskers) calls extreme any value lying more than **1.5 interquartile ranges** beyond the quartiles:

$$x<Q_1-1.5\times\text{IQR}\qquad\text{or}\qquad x>Q_3+1.5\times\text{IQR}.$$

For our nine orders, the upper bound is $132.37+1.5\times83.63\approx257.8$ dollars: the \$258.83 order exceeds it **by one dollar**. For all the orders together, the lower bound is negative (no order can be "too small") and the upper bound is:

```python hide
NUM("upper_bound", q3 + 1.5 * (q3 - q1))
NUM("lower_bound", q1 - 1.5 * (q3 - q1))
NUM("n_outliers", (x > q3 + 1.5 * (q3 - q1)).sum())
NUM("share_outliers", (x > q3 + 1.5 * (q3 - q1)).mean() * 100)
NUM("skew", x.skew()); NUM("kurt", x.kurt())
assert abs(132.37 + 1.5 * 83.63 - 257.815) < 1e-9 and 258.83 > 257.815
```
<!--output-->
```text
NUM upper_bound 274.15
NUM lower_bound -95.85
NUM n_outliers 1400
NUM share_outliers 3.846682236570958
NUM skew 1.8499143085919443
NUM kurt 5.797077772387226
```

135.40 + 1.5 × 92.50 = **\$274.15**. Beyond it, the rule flags **1,400 orders**, or 3.8% of the total; the skewness is **1.85** and the kurtosis **5.8**, which confirms a heavy right tail.

> ⚠️ **"Outlier" does not mean "wrong".** Tukey's rule flags **unusual** values, not errors. A \$700 order from a customer who is furnishing a living room is perfectly valid; a \$2,588.30 order because the decimal point slipped is a typing error. Faced with an extreme value, ask yourself **three questions, in this order**: is it an *error* (to be corrected or removed)? Is it a *legitimate but rare* case (to be kept, knowingly)? Or is it a case of **another kind** (a business order, a reseller) that deserves a separate analysis? We **never delete** a value just because it is large, and we always say what we did.

The **five-number summary** (minimum, $Q_1$, median, $Q_3$, maximum) is the most economical portrait of a distribution: 2.32, 42.90, 79.80, 135.40, 987.90. It shows the skewness at a glance: the median is closer to $Q_1$ than to $Q_3$, and the maximum is very far from $Q_3$.

> 📒 **Practice.** Workbook, chapter 1: application 1.1, exercise 1.3.

### 1.1.4 When averages lie

An average is a simple calculation, which is what makes it dangerous: we compute it without thinking about **what it is averaging**. Two pitfalls come back again and again.

#### The average of averages

The owner asks: "What is the shop's return rate?" You have the rate of each of the three channels, computed on the lines sold in 2023-2025:

| Channel | Lines sold | Lines returned | Return rate |
|---|---:|---:|---:|
| Shop | 39,362 | 1,211 | 3.08% |
| Social | 9,071 | 605 | 6.67% |
| Website | 35,472 | 3,186 | 8.98% |

Averaging the three rates gives 6.24%. But the rate of **the whole business** is the total number of returns divided by the total number of lines: 5,002 / 83,905 = **5.96%**. The gap (0.28 percentage points) comes from the fact that the simple average treats the three channels **as equals**, although they do not carry the same weight: the `Shop` channel sells nearly half of the lines, and its rate is the lowest. **An average of percentages must be weighted** by the size of each group (this is the weighted average, detailed in section 1.5.3). The practical rule: **always go back to the totals** (returns and lines), never to the ratios.

```python hide
ls = li.groupby("channel").agg(n=("line_id", "size"), r=("returned", "sum"))
for k, row in ls.iterrows():
    NUM(f"n_{k}", row.n); NUM(f"r_{k}", row.r); NUM(f"t_{k}", row.r / row.n * 100)
NUM("simple_rate", (ls.r / ls.n).mean() * 100)
NUM("n_total", ls.n.sum()); NUM("r_total", ls.r.sum()); NUM("overall_rate", ls.r.sum() / ls.n.sum() * 100)
NUM("rate_gap", ((ls.r / ls.n).mean() - ls.r.sum() / ls.n.sum()) * 100)
assert ls.n.sum() == len(li)
```
<!--output-->
```text
NUM n_Shop 39362
NUM r_Shop 1211
NUM t_Shop 3.076571312433311
NUM n_Social 9071
NUM r_Social 605
NUM t_Social 6.6696064380994375
NUM n_Website 35472
NUM r_Website 3186
NUM t_Website 8.981732070365359
NUM simple_rate 6.242636606966037
NUM n_total 83905
NUM r_total 5002
NUM overall_rate 5.961504081997497
NUM rate_gap 0.28113252496853935
```

#### Simpson's paradox

The second pitfall is more unsettling: **a pattern seen in the whole can be reversed in every subgroup**. Here is an example that is deliberately made up (the numbers do not come from the shop's data). The shop tested two email campaigns, A and B, on 1,500 customers each. We count the customers who bought something within the week, separating loyal customers (who hold a loyalty card) from new ones:

| | Campaign A | | Campaign B | |
|---|---:|---:|---:|---:|
| | sent | purchases | sent | purchases |
| Loyal customers | 1,200 | 240 (20%) | 300 | 66 (22%) |
| New customers | 300 | 15 (5%) | 1,200 | 78 (6.5%) |
| **Overall** | 1,500 | 255 (**17.0%**) | 1,500 | 144 (**9.6%**) |

In **each** group, campaign B converts better (22% against 20% for loyal customers, 6.5% against 5% for new ones). And yet, **overall**, A wins by a wide margin (17.0% against 9.6%). There is no calculation error: campaign B was sent mostly to new customers, who by nature buy much less. The **type of customer** is a **confounder**: it is linked both to the campaign received and to the result. To compare the campaigns fairly, let us give both the same mix, half loyal and half new: A would reach $(20+5)/2=12.5\%$ and B $(22+6.5)/2=14.25\%$. B is ahead, as in each group. (Whether such small gaps could be due to chance is another question, for section 1.3.)

```python hide
a_l, a_n, b_l, b_n = (1200, 240), (300, 15), (300, 66), (1200, 78)
assert a_l[1] / a_l[0] == 0.20 and a_n[1] / a_n[0] == 0.05 and b_l[1] / b_l[0] == 0.22 and b_n[1] / b_n[0] == 0.065
assert round((a_l[1] + a_n[1]) / 1500, 3) == 0.17 and round((b_l[1] + b_n[1]) / 1500, 3) == 0.096
```

The lesson is not "you should always split the data" (you can split forever and find anything you like), but: **before comparing groups, ask yourself whether they are comparable**. Sections 1.3 and 1.4 will come back to this question, which is at the heart of data analysis.

> ✅ **Key takeaways.** (1) The mean and the median answer different questions: the mean preserves the total, the median describes the typical case. (2) A center without a spread is not a summary. (3) An extreme value is a question, not an error. (4) An average of ratios is computed from the totals; a comparison of groups requires comparable groups.

> 📒 **Practice.** Workbook, chapter 1: application 1.2, exercises 1.4 and 1.5.

### 1.1.5 The same numbers in Excel and in R

A number that comes out of a single tool is a number that still needs checking. Let us see how to get the same summaries in **Excel** and in **R**, and why they agree.

In Excel, we type the nine order values in a column, and each summary is then a formula. Here is the sheet with its formulas; they were **checked by having LibreOffice Calc compute them**, and the drawing is a mock-up (it is not a screenshot of Excel).

```python hide
import tempfile, os, shutil
tmp = tempfile.mkdtemp(prefix="ch01_", dir=os.environ.get("TMPDIR"))
formulas = ["=AVERAGE(A2:A10)", "=MEDIAN(A2:A10)", "=QUARTILE.INC(A2:A10,1)", "=QUARTILE.INC(A2:A10,3)", "=STDEV.S(A2:A10)", "=SKEW(A2:A10)", "=TRIMMEAN(A2:A10,0.25)"]
rows_xl = [["Order", None, "Statistic", "Formula"]]
labels = ["Mean", "Median", "First quartile", "Third quartile", "Standard deviation", "Skewness", "Trimmed mean (7 values)"]
for i in range(9):
    row = [float(x9[i]), None, labels[i] if i < 7 else None, None]
    rows_xl.append(row)
for i, f in enumerate(formulas):
    rows_xl[i + 1].append(f)
path = X.workbook(os.path.join(tmp, "nine.xlsx"), {"Sheet1": rows_xl}, widths=[10, 3, 24, 8, 14])
val = X.values(X.recalculate(path, tmp))
res_xl = [val[i + 1][4] for i in range(7)]
ref = [x9.mean(), np.median(x9), np.quantile(x9, 0.25), np.quantile(x9, 0.75), x9.std(ddof=1), stats.skew(x9, bias=False), np.mean(np.sort(x9)[1:-1])]
assert all(abs(a - b) < 1e-6 for a, b in zip(res_xl, ref)), (res_xl, ref)
NUM("tm_excel", res_xl[6])
shown = [["Order", None, "Statistic", "Result", "Formula"]]
for i in range(7):
    line = [float(x9[i]) if i < 9 else None, None, labels[i], float(res_xl[i]), X.show(formulas[i])]
    shown.append(line)
for i in range(7, 9):
    shown.append([float(x9[i]), None, None, None, None])
X.mockup(os.path.join("figures", "ch01-excel-summary.png"), shown, widths=[9, 2, 24, 10, 34], active="D2", formula=X.show(formulas[0]), highlight=["A2:A10"])
shutil.rmtree(tmp, ignore_errors=True)
```
<!--output-->
```text
NUM tm_excel 93.7857142857143
```

![Mock-up of an Excel sheet: the nine order values in column A, and the summaries computed by formulas (columns C to E). The mock-up is drawn from the values computed by LibreOffice Calc: it is not a screenshot of Excel.](figures/ch01-excel-summary.png)

The results agree with the calculation by hand: \$102.78, \$66.75, \$48.74, \$132.37, \$85.83. Three remarks on reading them:

- `QUARTILE.INC` uses the "inclusive" interpolation seen above (position $1+p(n-1)$); there is also `QUARTILE.EXC` (position $p(n+1)$), which gives **other quartiles** on small datasets. Always state which version you are using.
- `STDEV.S` divides by $n-1$ (standard deviation of a sample); `STDEV.P` divides by $n$. On a sample, the first one is the one you need.
- `TRIMMEAN(range, proportion)` removes the stated proportion **in total** (half on each side) and rounds the number of removed values down to an even number: with 9 values and 0.25, we remove 2.25 → 2 values (the smallest and the largest); the trimmed mean in the sheet is therefore computed on 7 values.

In R, the same summaries take a few lines. Let us compute them on the orders of **the year 2025** (the same file, another tool):

```r
orders <- read.csv("data/orders.csv"); lines <- read.csv("data/order_lines.csv")
order_value <- tapply(lines$amount, lines$order_id, sum)
v25 <- order_value[as.character(orders$order_id[substr(orders$order_date, 1, 4) == "2025"])]
c(mean = mean(v25), median = median(v25), std_dev = sd(v25))
quantile(v25, c(0.25, 0.75))      # type 7: same method as pandas and QUARTILE.INC
```
<!--output-->
```text
     mean    median   std_dev 
102.32996  81.61500  82.32644 
   25%    75% 
 44.09 137.72 
```

```python hide
v25 = od[od["year"] == 2025]["order_value"]
NUM("mean25", v25.mean()); NUM("med25", v25.median()); NUM("sd25", v25.std())
NUM("q1_25", v25.quantile(0.25)); NUM("q3_25", v25.quantile(0.75)); NUM("n25", len(v25))
```
<!--output-->
```text
NUM mean25 102.3299644677893
NUM med25 81.61500000000001
NUM sd25 82.32644482342288
NUM q1_25 44.09
NUM q3_25 137.72
NUM n25 12946
```

In pandas, on the same 12,946 orders of 2025: mean **102.33**, median **81.62**, standard deviation **82.33**, quartiles 44.09 and 137.72. These are the numbers R has just printed (up to rounding in the display). That the three tools agree is not a formality: it is the first **cross-check**, which this book practices as often as it can. When two tools give two results, the difference is almost always a **convention** (inclusive or exclusive quartiles, $n$ or $n-1$) or **different data** (filtered rows, empty values), and you have to find it before you publish.

> 🧭 **In practice.** Excel to explore and share, SQL to query large volumes, Python or R to automate and reproduce: chapter 2 covers Excel, chapter 3 SQL, and chapter 4 Python and R. This volume teaches you to **move from one to another** while finding the same numbers.

> 📒 **Practice.** Workbook, chapter 1: application 1.3.
