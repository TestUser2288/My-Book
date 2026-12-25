## 3.1 Descriptive statistics

> 💡 **Intuition.** Before modeling, testing or predicting anything, you **look** at the data. Descriptive statistics is the art of summing up a table of several hundred rows in a few numbers and a few *faithful* charts. It is also the best way to spot data entry errors, outliers and surprises **before** they distort an analysis.

### 3.1.1 Population, sample, variables

Two words we will use all the time:

- The **population** is the complete set we are interested in (*all* the shop's orders, past and future).
- The **sample** is the part we have actually observed (our 400 orders).

We compute **statistics** on the sample to learn about the **parameters** of the population, which remain unknown. (We will write $\bar x$ for the sample mean and $\mu$ for the population mean.)

Each column of a table is a **variable**. Its type decides which calculations and which charts make sense:

| Type | Example | Suitable summaries |
|---|---|---|
| **Continuous quantitative** | amount (\$) | mean, median, standard deviation, histogram |
| **Discrete quantitative** | number of items, delivery time in days | same, or the frequency of each value |
| **Nominal categorical** | channel (Social / Website / Shop) | counts, proportions, bar chart |
| **Ordinal categorical** | satisfaction (1 to 5) | counts, median, quantiles (the mean is debatable) |

> ⚠️ **The mean of an ordinal variable** (satisfaction from 1 to 5) is very common but has no strict meaning: is the gap between 1 and 2 the same as between 4 and 5? We compute it anyway, by convention, but with this in mind.

### 3.1.2 The chapter's dataset

The whole chapter rests on **a single table of 400 orders**. It is **simulated** with a fixed seed (so every number in the chapter can be reproduced) and it is supplied in the file `data/orders.csv`. Each row is an order:

| Variable | Type | Content |
|---|---|---|
| `channel` | nominal categorical | sales channel: `Shop`, `Website` or `Social` (social media), drawn with probabilities 25%, 35%, 40% |
| `amount` | continuous quantitative | order amount in \$ (log-normal distribution, higher in the shop) |
| `delivery_days` | discrete quantitative | delivery time in days (0 for pickup in the shop) |
| `satisfaction` | ordinal categorical | rating from 1 to 5, which drops by about 0.18 points per day of delivery time |

```python hide
import numpy as np
import pandas as pd
from scipy import stats

rng = np.random.default_rng(100)
n = 400
channel = rng.choice(["Social", "Website", "Shop"], size=n, p=[0.4, 0.35, 0.25])
base = {"Social": 3.7, "Website": 3.9, "Shop": 4.1}
amount = np.round(np.exp(rng.normal([base[c] for c in channel], 0.55)), 1)
delivery = np.where(channel == "Shop", 0, np.round(rng.gamma(4, 0.9, size=n)) + 1).astype(int)
satisfaction = np.clip(np.round(4.6 - 0.18 * delivery + rng.normal(0, 0.7, size=n)), 1, 5).astype(int)

df = pd.DataFrame({"channel": channel, "amount": amount,
                   "delivery_days": delivery, "satisfaction": satisfaction})
print("dimensions:", df.shape)
print("missing values:", int(df.isna().sum().sum()))
assert df.equals(pd.read_csv("data/orders.csv"))     # the supplied file is exactly this simulated dataset
```
<!--output-->
```text
dimensions: (400, 4)
missing values: 0
```

The first three things to do with any table: look at its dimensions (400 rows, 4 columns), check the types and the missing values (there are none), then ask for a numerical summary.

```python
import pandas as pd

df = pd.read_csv("data/orders.csv")
print(df.describe().round(2))
```
<!--output-->
```text
       amount  delivery_days  satisfaction
count  400.00         400.00        400.00
mean    60.25           3.29          3.96
std     38.02           2.56          0.80
min      8.60           0.00          1.00
25%     34.18           0.00          3.00
50%     51.00           3.00          4.00
75%     75.82           5.00          5.00
max    255.70          13.00          5.00
```

The `describe()` method gives you everything at once: the number of values (`count`), mean (`mean`), standard deviation (`std`), minimum, quartiles (25%, 50%, 75%) and maximum. There are no missing values. The average amount is about \$60, but the **maximum is over \$250** while the **median** (50%) is about \$51: the distribution is probably **skewed**. Let us look more closely.

### 3.1.3 Measures of location: where is the center?

**The mean** $\bar x=\frac1n\sum x_i$ is the center of gravity. **The median** is the value that splits the sample into two equal halves: 50% of the orders are below it. **The mode** is the most frequent value.

Here is a small example by hand to feel the difference. Five orders: $20,\ 25,\ 30,\ 35,\ 400$ dollars (the last one is a large business purchase). The mean is $(20+25+30+35+400)/5=102$ dollars: no order is anywhere near that figure! The median (the middle value after sorting) is \$30, far more representative of a "typical" order.

> 💡 **Rule of thumb.** The mean is sensitive to extreme values; the median is **robust**. When the distribution is skewed, the mean is pulled toward the long tail: **mean > median** for right skew (the case of amounts, incomes, durations).

```python hide
m = df["amount"]
print("mean  :", round(m.mean(), 2))
print("median:", round(m.median(), 2))
print("trimmed mean (10% on each side):", round(stats.trim_mean(m, 0.10), 2))
print("approximate mode ($10 bins): $" + str(int(m.round(-1).mode()[0])))
```
<!--output-->
```text
mean  : 60.25
median: 51.0
trimmed mean (10% on each side): 54.9
approximate mode ($10 bins): $40
```

The mean (\$60) is clearly above the median (\$51): a few large orders pull the mean upward. The **trimmed mean**, which sets aside the most extreme 10% of values on each side, falls between the two.

**Quantiles** generalize the median: the $q$% quantile is the value below which $q$% of the observations lie. The **quartiles** (25%, 50%, 75%) cut the sample into four equal parts.

```python hide
print(m.quantile([0.05, 0.25, 0.50, 0.75, 0.95]).round(1))
```
<!--output-->
```text
0.05     19.0
0.25     34.2
0.50     51.0
0.75     75.8
0.95    128.6
Name: amount, dtype: float64
```

The 5, 25, 50, 75 and 95% quantiles are 19.0, 34.2, 51.0, 75.8 and 128.6 dollars respectively. You can read, for example: "95% of orders are below ~\$130", which is very useful information for setting a free-delivery threshold.

### 3.1.4 Measures of spread: how much does it vary?

Two shops with an average order value of \$60 can be very different, if one has orders all between 55 and 65 and the other between 5 and 300.

- **The range**: max − min. Simple, but dictated entirely by two extreme values.
- **The variance** $s^2=\dfrac1{n-1}\sum(x_i-\bar x)^2$ and the **standard deviation** $s=\sqrt{s^2}$.
- **The interquartile range** (IQR): $Q_3-Q_1$, the spread of the middle 50%. Robust.
- **The coefficient of variation** $s/\bar x$: the standard deviation as a proportion of the mean, with no unit, useful for comparing different scales.

> ⚠️ **Why $n-1$ and not $n$?** Pandas and NumPy do not always give the same thing: `pandas` divides by $n-1$ by default, `np.var` by $n$. We prove in 3.2 that $n-1$ is the right version for **estimating** the population variance from a sample. For $n=400$ the difference is tiny, but for $n=5$ it is 25%.

```python hide
print("standard deviation (pandas, n-1):", round(m.std(), 2))
print("standard deviation (numpy,  n)  :", round(np.std(m), 2))
print("range                           :", round(m.max() - m.min(), 1))
q1, q3 = m.quantile(0.25), m.quantile(0.75)
print("IQR                             :", round(q3 - q1, 1))
print("coefficient of variation        :", round(m.std() / m.mean(), 2))
```
<!--output-->
```text
standard deviation (pandas, n-1): 38.02
standard deviation (numpy,  n)  : 37.97
range                           : 247.1
IQR                             : 41.6
coefficient of variation        : 0.63
```

For our amounts: a standard deviation of \$38.02 (with $n-1$) versus \$37.97 (with $n$), a range of \$247.1, an interquartile range of \$41.6. A standard deviation of \$38 for a mean of \$60 gives a coefficient of variation of 0.63 (63%), which is **very spread out** (typical of amounts).

### 3.1.5 Shape: histograms, skewness, box plots

Numbers do not tell the whole story. **The histogram** cuts the axis into bins and counts the observations in each one. The **box plot** sums up the distribution in five numbers: the box runs from the first to the third quartile, the line inside it is the median, and the "whiskers" extend to the last values lying within $1.5\times\text{IQR}$ of the box; points beyond that are flagged as **outliers**.

![Left: histogram of the 400 amounts, with the mean (orange) pulled to the right of the median (violet). Right: box plots of the amount by channel.](figures/ch03-amount-distribution.png)

The histogram shows **right skew**: many small orders, a few very large ones. On the box plot, the shop has higher orders than the website, which in turn is higher than the Social channel. (Is this a real difference or sampling luck? That is the question of 3.4.)

**Skewness** is measured by a number: zero for a symmetric curve, positive for right skew. For our amounts it is **1.75**: clearly to the right. The upper outlier threshold ($Q_3+1.5\times\text{IQR}$) is \$138.3, and 17 orders exceed it.

```python hide
print("skewness:", round(stats.skew(m), 2))
q1, q3 = m.quantile([0.25, 0.75])
upper_bound = q3 + 1.5 * (q3 - q1)
print("upper outlier threshold: $" + str(round(upper_bound, 1)))
print("number of orders above :", int((m > upper_bound).sum()))
```
<!--output-->
```text
skewness: 1.75
upper outlier threshold: $138.3
number of orders above : 17
```

> 💡 **What should you do with an outlier?** Above all, **do not delete it automatically**. Ask yourself: is it an *error* (a typo: 2,500 instead of 25.00)? Then correct it. Is it a *legitimate* but rare value (a large business customer)? Then keep it and use robust summaries. Outliers are often the most interesting information of all: a fraudster, a breakdown, an opportunity.

**Transforming to restore symmetry.** For very skewed positive variables, the **logarithm** brings the shape closer to a bell.

```python hide
lm = np.log(m)
print("skewness of the amount          :", round(stats.skew(m), 2))
print("skewness of the logarithm       :", round(stats.skew(lm), 2))
print("mean and median of log(amount)  :", round(lm.mean(), 2), round(lm.median(), 2))
```
<!--output-->
```text
skewness of the amount          : 1.75
skewness of the logarithm       : -0.07
mean and median of log(amount)  : 3.92 3.93
```

On our data, skewness goes from 1.75 to −0.07, and the mean and median of the logarithm are 3.92 and 3.93. After the transformation, then, skewness is almost zero and mean ≈ median: the amount approximately follows a **log-normal** distribution (its logarithm is normal). Many economic quantities behave this way, because they result from **multiplying** effects (whereas the normal distribution comes from adding them, by the CLT of 2.4).

### 3.1.6 Categorical variables and comparing groups

For a categorical variable, we count (**counts**) and compute **proportions** (frequencies). To compare groups, we use `groupby`.

```python
print(df.groupby("channel")["amount"].agg(["count", "mean", "median", "std"]).round(1))
```
<!--output-->
```text
         count  mean  median   std
channel                           
Shop       114  74.8    64.8  40.6
Social     138  49.0    41.5  31.1
Website    148  59.5    49.5  38.3
```

The three channels bring in 138, 148 and 114 orders respectively (Social, Website, Shop). Their average order values are about 49, 60 and 75 dollars: the shop leads in value per order. But be careful:

> ⚠️ **An observed difference is not necessarily a real difference.** With 114 to 148 orders per channel, chance alone can create gaps of a few dollars. To know whether the gap between 49 and 75 dollars is "large enough" to be credible, you need a **test** (3.4) or a **confidence interval** (3.3). Descriptive statistics describes; it does not *conclude*.

### 3.1.7 Linking two variables: correlation, and why you should always draw

**Pearson correlation** (2.3.3), computed on the sample, measures the *linear* link between two quantitative variables.

```python
print(df[["amount", "delivery_days", "satisfaction"]].corr().round(2))
```
<!--output-->
```text
               amount  delivery_days  satisfaction
amount           1.00          -0.20          0.07
delivery_days   -0.20           1.00         -0.53
satisfaction     0.07          -0.53          1.00
```

The correlation between delivery time and satisfaction is about −0.53 (Spearman correlation: −0.51, see below): the slower the delivery, the less satisfied the customers, which is common sense. The amount, on the other hand, is only weakly linked to satisfaction (+0.07).

**Spearman correlation** is the Pearson correlation computed on the **ranks** (1st, 2nd, 3rd…). It detects any **monotonic** relationship (not only a linear one) and resists extreme values.

```python hide
rho_s, _ = stats.spearmanr(df["delivery_days"], df["satisfaction"])
print("Spearman (delivery_days, satisfaction):", round(rho_s, 2))
```
<!--output-->
```text
Spearman (delivery_days, satisfaction): -0.51
```

> 🧪 **Anscombe's quartet: why we always draw.** In 1973, the statistician Francis Anscombe built **four datasets** with almost exactly the same means, variances, correlation and regression line… but totally different shapes.

```python hide
x = [10, 8, 13, 9, 11, 14, 6, 4, 12, 7, 5]
ys = [[8.04, 6.95, 7.58, 8.81, 8.33, 9.96, 7.24, 4.26, 10.84, 4.82, 5.68],
      [9.14, 8.14, 8.74, 8.77, 9.26, 8.10, 6.13, 3.10, 9.13, 7.26, 4.74],
      [7.46, 6.77, 12.74, 7.11, 7.81, 8.84, 6.08, 5.39, 8.15, 6.42, 5.73],
      [6.58, 5.76, 7.71, 8.84, 8.47, 7.04, 5.25, 12.50, 5.56, 7.91, 6.89]]
xs = [x, x, x, [8] * 7 + [19] + [8] * 3]

for name, a, b in zip(["I", "II", "III", "IV"], xs, ys):
    slope, intercept = np.polyfit(a, b, 1)
    print(f"set {name:<3}: mean x = {np.mean(a):.2f}  mean y = {np.mean(b):.2f}  "
          f"corr = {np.corrcoef(a, b)[0, 1]:.3f}  line: y = {slope:.2f} x + {intercept:.2f}")
```
<!--output-->
```text
set I  : mean x = 9.00  mean y = 7.50  corr = 0.816  line: y = 0.50 x + 3.00
set II : mean x = 9.00  mean y = 7.50  corr = 0.816  line: y = 0.50 x + 3.00
set III: mean x = 9.00  mean y = 7.50  corr = 0.816  line: y = 0.50 x + 3.00
set IV : mean x = 9.00  mean y = 7.50  corr = 0.817  line: y = 0.50 x + 3.00
```

The four sets have the same mean in $x$ (9.00), the same mean in $y$ (7.50), the same correlation to within a thousandth (0.816 or 0.817) and the same regression line ($y=3+0.5\,x$). And yet here they are:

![Anscombe's quartet: same statistics, radically different shapes. I: an ordinary linear relationship. II: a curved relationship. III: one outlier distorts the line. IV: a single point (on the right) creates all the correlation.](figures/ch03-anscombe.png)

> ✅ **Golden rule: draw first, calculate second.** A numerical summary compresses information, and something is lost. Only a chart reveals what was lost.

> ✅ **Key takeaways (descriptive statistics).**
>
> - Population (unknown) vs sample (observed); parameters vs statistics.
> - Location: mean (sensitive to extremes), median (robust), quantiles. Spread: standard deviation ($n-1$), IQR, coefficient of variation.
> - Amounts, incomes, durations: often right-skewed; the logarithm restores symmetry. Do not delete outliers without thinking.
> - Histogram and box plot for the shape; `groupby` to compare groups; Pearson (linear) and Spearman (monotonic) for two variables.
> - **Always plot** (Anscombe). An observed difference is not yet a proven difference.
>
> 📒 **Practice.** Workbook, chapter 3: application 3.1, exercise 3.1.
