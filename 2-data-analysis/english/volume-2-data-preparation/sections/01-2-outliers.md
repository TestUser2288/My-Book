```python hide
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, "build")
import tools_ch01 as C
D = os.environ["DATA"]
```

## 1.2 Outliers

An outlier is a value that **stands out**: an amount of \$10,180 for two items at \$50.90, a customer who spends \$3,400 a year when the median customer spends \$98. The instinctive reaction, "it is an error, I will remove it", is exactly what you must keep yourself from doing. This section teaches you to **tell the cases apart**, to compare detection methods, and to choose a treatment.

### 1.2.1 Error, real extreme, or rare case?

Three very different situations give the same impression of a "strange value".

| Situation | Example in the shop | What to do |
|------------------|--------------------------------|--------------------------------|
| **Error** | a shifted decimal point: \$10,180 instead of \$101.80 | correct or set aside, **if you know that it is an error** |
| **Real extreme** | a customer who spends \$3,382 in one year | **keep**: it is true information, often the most valuable |
| **Rare case** | a wave of returns after a defective delivery | keep, but **flag** it; analyze it separately |

> 💡 **Intuition.** A statistical method does not detect *errors*: it detects values that are **far from the others**. Whether the distance comes from a typo or from a very good customer, the formula has no idea. An outlier is a **suspect**, not a culprit: knowledge of the business decides.

### 1.2.2 Three statistical methods

We have 6,000 order lines, from January 2023 to February 2024, whose amounts were typed by hand, and **85 anomalies were injected** into them (decimal point shifted by ×10 or ×100, sign flipped, zero, filler value 9999). Let us load them with their truth, which we will use only to **judge** the methods.

```python
entered = pd.read_csv(os.path.join(D, "entered_amounts.csv"))
entered = entered.merge(pd.read_csv(os.path.join(D, "truth_amounts.csv")), on="line_id")
entered["true_anomaly"] = entered["anomaly"].notna()
print(len(entered), "lines including", int(entered["true_anomaly"].sum()), "injected anomalies")
print(entered["amount"].describe().round(1).to_string())
```
<!--output-->
```text
6000 lines including 85 injected anomalies
count     6000.0
mean        74.7
std        570.0
min       -153.8
25%         17.5
50%         31.4
75%         54.2
max      26070.0
```

The median is \$31.40 and the third quartile \$54.20, but the maximum reaches \$26,070: the standard deviation (\$570) is itself inflated by the anomalies. Let us test three classic methods, measuring for each one how many lines it **flags**, how many of those are **real anomalies** (precision), and how many of the anomalies it **finds** (recall).

```python
def report(name, flag):
    hits = int((flag & entered["true_anomaly"]).sum())
    print(f"{name:34s} flagged {int(flag.sum()):4d} | real {hits:3d} | precision {hits / flag.sum() * 100:5.1f}% | recall {hits / entered['true_anomaly'].sum() * 100:5.1f}%")
m = entered["amount"]
q1, q3 = m.quantile([0.25, 0.75])
report("1.5 × IQR rule", (m < q1 - 1.5 * (q3 - q1)) | (m > q3 + 1.5 * (q3 - q1)))
report("z-score > 3 (mean, std. dev.)", ((m - m.mean()) / m.std()).abs() > 3)
mad = (m - m.median()).abs().median()
report("robust z-score (MAD) > 3.5", (0.6745 * (m - m.median()) / mad).abs() > 3.5)
```
<!--output-->
```text
1.5 × IQR rule                     flagged  412 | real  61 | precision  14.8% | recall  71.8%
z-score > 3 (mean, std. dev.)      flagged   24 | real  24 | precision 100.0% | recall  28.2%
robust z-score (MAD) > 3.5         flagged  324 | real  55 | precision  17.0% | recall  64.7%
```

All three methods go wrong, **each in its own way**.

- **The interquartile range rule** (a value is suspect beyond $Q_3+1.5\,(Q_3-Q_1)$, here \$109, or below $Q_1-1.5\,(Q_3-Q_1)$) flags 412 lines, **351 of which are genuine high amounts** (two or three items, an expensive product): a precision of 14.8%. It finds 72% of the anomalies, but at the price of tedious sorting.
- **The z-score** (the distance to the mean, in standard deviations) flags only 24 lines, **all of them real anomalies**, but finds only 28% of the total: the anomalies **inflate the standard deviation** (\$570 instead of \$41 without them) and set a threshold of \$1,785 that the smaller errors do not reach. This is the **masking** effect: errors hide errors.
- **The robust z-score**, which replaces the mean with the median and the standard deviation with the median absolute deviation (MAD), is not inflated by the anomalies; but since the distribution of the amounts is **heavily skewed** (many small amounts, a few large ones, all legitimate), it too flags hundreds of valid lines.

> 📐 **For those who want the formula.** The robust z-score is $0.6745\,(x-\text{median})/\text{MAD}$, where $\text{MAD}=\text{median}(|x_i-\text{median}|)$; the factor 0.6745 makes it comparable to the usual z-score when the distribution is normal. It is compared with a threshold of 3.5 (the rule of Iglewicz and Hoaglin).

![Amount entered against the expected value (quantity × price): the correct amounts stay in the band from 80% to 100%, the anomalies move away from it.](figures/ch01-outliers.png)

```python hide
C.fig_outliers(entered, "figures/ch01-outliers.png")
```

### 1.2.3 Business rules: look at the relationship, not the value

The figure above gives the idea that changes everything: you no longer look at the amount **alone**, but at its **relationship** with the other columns. An amount is not plausible or implausible in itself; it is so **with respect to the quantity and the price**. In the shop, a line is worth quantity × unit price, minus a discount of 0 to 20%: the amount must therefore lie between 80% and 100% of that product (the code allows half a point more on each side, for rounding).

```python
expected = entered["quantity"] * entered["unit_price"]
ratio = entered["amount"] / expected
suspect = ~ratio.between(0.795, 1.005)
report("rule: 80-100% of qty × price", suspect)
```
<!--output-->
```text
rule: 80-100% of qty × price       flagged   85 | real  85 | precision 100.0% | recall 100.0%
```

The rule flags **85 lines, which are exactly the 85 anomalies**. None of the three statistical methods reaches full precision and full recall at the same time, because the rule uses a piece of **business knowledge** (the maximum discount) that the formula does not have. Business rules are the best error detectors, provided you know them and write them down.

| Type of rule | Example | What it detects |
|--------------------------|----------------------------------|--------------------------|
| **Range of values** | a quantity between 1 and 100, a positive amount | flipped sign, zero |
| **Relationship between columns** | amount = quantity × price, with a discount ≤ 20% | shifted decimal point, 9999 |
| **External reference** | the price appears in the catalog | nonexistent product, wrong price |
| **Consistency over time** | return date later than the sale date | swapped dates |

> ✅ **Key takeaways.** Statistical methods serve to **explore** ("where should I look?"), business rules to **decide** ("this is an error"). Start with a statistical exploration; finish with rules that you can defend and replay.

### 1.2.4 What to do with an outlier?

Four actions are possible. The choice depends on what you **know** about the value and on the **question** asked.

| Action | Principle | When |
|----------------------|------------------------------|------------------------------|
| **Correct** | replace with the right value, from a reliable source | a reference table exists |
| **Flag** | add a "suspect" column, without changing anything | you do not know, or you want to keep a trace |
| **Cap** (*winsorize*) | bring extreme values back to a threshold (for example the 99th percentile) | you want a mean less sensitive to extremes, without losing rows |
| **Delete** | remove the row | you are sure that it is an error and that no correction is possible |

Let us measure what each choice does to a total: that of the 6,000 lines, whose true value we know (\$255,631).

```python
true_total = entered["true_amount"].sum()
options = {"leave as is": entered["amount"].sum(),
           "delete the suspect lines": entered.loc[~suspect, "amount"].sum(),
           "replace with qty × price": np.where(suspect, expected, entered["amount"]).sum(),
           "go back to the source amount": entered["true_amount"].sum()}
for name, total in options.items():
    print(f"{name:34s} ${total:10,.0f}  ({(total / true_total - 1) * 100:+6.1f}%)")
```
<!--output-->
```text
leave as is                        $   447,950  ( +75.2%)
delete the suspect lines           $   251,897  (  -1.5%)
replace with qty × price           $   255,711  (  +0.0%)
go back to the source amount       $   255,631  (  +0.0%)
```

Leaving the 85 anomalies in **inflates the total by 75%**: 85 wrong lines out of 6,000 (1.4%) are enough to add three quarters to the revenue. Deleting the suspect lines **underestimates** the total by 1.5% (real sales go out with them). Replacing with quantity × price (that is, assuming no discount) leaves a gap of only 0.03%: it is the right correction **when no source exists**, provided you describe it.

Let us finish with the most expensive trap. Here is the annual spending of our 6,000 customers. What happens if you remove the "outliers" in the sense of the z-score?

```python
spending = pd.read_csv(os.path.join(D, "customer_profiles_truth.csv"))["spend_2025"]
big = (spending - spending.mean()) / spending.std() > 3
print(f"customers more than 3 standard deviations away: {int(big.sum())} ({big.mean() * 100:.1f}%), who make {spending[big].sum() / spending.sum() * 100:.1f}% of revenue")
print("mean:", round(spending.mean(), 1), "->", round(spending[~big].mean(), 1), "| median:", round(spending.median(), 1), "->", round(spending[~big].median(), 1))
print("mean after capping at the 99th percentile ( $", round(spending.quantile(0.99)), "):", round(spending.clip(upper=spending.quantile(0.99)).mean(), 1))
```
<!--output-->
```text
customers more than 3 standard deviations away: 126 (2.1%), who make 14.6% of revenue
mean: 220.8 -> 192.5 | median: 98.5 -> 91.2
mean after capping at the 99th percentile ( $ 1452 ): 217.3
```

These 126 "outliers" are **the shop's best customers**: 2.1% of the customers, 14.6% of revenue. Removing them drops average spending from \$220.80 to \$192.50 (−13%) and would make the owner believe that her customers spend less than they do. Capping at the 99th percentile (\$1,452) keeps all the customers and moves the mean by only 1.6%: a reasonable option when you want a stable mean **without denying that big customers exist**.

> ⚠️ **Pitfall.** Never delete a value **because it is an outlier**, but because you **know** that it is wrong. A true extreme value tells the most interesting part of the story: a big customer, a big order, an incident. If you remove it, write it down ("126 customers more than 3 standard deviations away removed, 14.6% of revenue") and show the result with and without.

> 📒 **Practice.** Workbook, chapter 1: application 1.3, exercises 1.4 and 1.5.
