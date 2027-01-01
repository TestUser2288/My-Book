# Chapter 1: Data Cleaning

> "Data are never dirty in themselves: they are dirty *for a given question*."


The owner is waiting for you with three folders under her arm. "In the customer file, **income is missing for 17% of the people**: do I delete them, or do I put the average in its place? In the website export, the orders of the year add up to **more than 25 million dollars**, when the website does not even sell one million. And the cash register software sends me twelve files a year that cannot all be read the same way. Can you tell me what I can believe?"

These three questions are what **data cleaning** is about: turning files as life produces them (typed by hand, exported by software that changes version, merged without care) into a table you can calculate on without going wrong. The numbers above give an idea of what is at stake: a sum **forty times too large** is anything but subtle, but other errors are discreet (one row in fifty in double, an income missing more often among young people) and shift a result by a few percent **without anything to warn you**.

## Why cleaning takes so much time

People often say that an analyst spends most of her time preparing data. This is not a side chore: **it is where the decisions that determine the result are made**. Delete or impute, cap or keep, merge two spellings of the same name: each choice changes the mean, the total, or the breakdown that you are going to announce. And none of these choices can be read in the final result.

> 💡 **Intuition.** Data are "clean" **with respect to a question**. An address without a postal code is perfectly usable for counting customers by city, and unusable for computing a delivery distance. So there is no universal cleaning: you clean *for* a use, and you write down what you did.

Four rules of method run through the whole chapter.

- **Never modify the original file.** You read the source, and you produce a cleaned copy. The raw file serves to prove, later on, what you changed.
- **Count before and after.** Every correction has an effect that you measure: "121 duplicates removed", "85 amounts corrected". A correction whose size you do not know is a risk.
- **Write scripts, not clicks.** A cleaning done by hand in a spreadsheet cannot be replayed the next month; a function can.
- **Check against an independent source.** A displayed total, a reference table, a second file: reconciliation (chapter 3) is the check that turns a plausible cleaning into a proven one.

## The path through this chapter

The core path follows the four main families of defects.

- **1.1 Missing values**: spot them, tell an absence from a zero or a special code, understand **why** a value is missing (chance, dependence on another variable, dependence on the value itself) and what a deletion costs.
- **1.2 Outliers**: separate the typing error, the real extreme, and the rare case; compare statistical methods and business rules.
- **1.3 Duplicates**: exact or fuzzy, what a key is, which record to keep, what the effect on the totals is.
- **1.4 Inconsistencies and format errors**: types, mixed units, ambiguous dates, categories written in six ways, schemas that change from one file to the next.

Two optional sections extend this path: **➕ 1.5 Cleaning text, dates and times, encoding, multilingual data** and **➕ 1.6 Imputation strategies and their impact**, where each method is compared with the truth.

## The chapter's data

All the data are **simulated** from the clean database of Volume I, then dirtied in a controlled way: we know exactly what was damaged, which lets us **judge** each cleaning (something you cannot do in real life!). The files whose name starts with `truth_` or ends with `_truth` hold that truth: we use them **only at the end of a study**, to measure the error, like an answer key.

| File | Contents | Rows | Sections |
|--------------------------------|------------------------------------------|--------|------------|
| `customer_profiles.csv` | profile of 6,000 customers, with **holes** (`annual_income`, `spend_2025`, `avg_satisfaction`) | 6,000 | 1.1, 1.6 |
| `customer_profiles_truth.csv` | the same customers, **with no holes** | 6,000 | 1.1, 1.2, 1.6 |
| `entered_amounts.csv` | amounts of order lines from 2023 and early 2024, with injected **anomalies** | 6,000 | 1.2 |
| `site_orders.csv` | export of the web platform (website orders in 2025) | 6,259 | 1.3, 1.4, 1.5 |
| `crm_customers.csv` | the customer file of the CRM (customer relationship software), with **duplicates** and uneven typing | 7,140 | 1.3, 1.4, 1.5 |
| `register/register_2025-MM.csv` | 12 monthly exports from the shop's cash register | 12,678 | 1.3, 1.4, 1.5 |
| `supplier_catalog.csv` | a supplier's catalog, with names written in its own way | 118 | 1.5 |

As in Volume I, the cash register, the CRM, and the website's export were set up with **European settings**: dates with the day first (`03/11/2025` is November 3), and, in part of the files, a decimal comma and the dollar sign after the amount (`34,92 $`). For an American reader, this is one more trap, and a very ordinary one.

> 📒 **Practice.** Workbook, chapter 1: applications 1.1 to 1.8 (missing-value report, missingness mechanisms, outlier detection, website duplicates, change of unit, twelve register files, CRM cleaning, imputations compared with the truth) and exercises 1.1 to 1.12.


## 1.1 Missing values

A missing value is a cell that you expected to find filled. It looks harmless, and yet it is the defect that, when badly handled, **distorts the most results**: rows are deleted without a word, holes are filled with the mean without measuring anything, an absence is mistaken for a zero. This section teaches you to spot missing values, to understand **why** they are missing, and to decide with full knowledge of the facts.

### 1.1.1 Spotting what is missing

Let us open the customer profiles (the file `customer_profiles.csv`) and ask the first question of any quality analysis: **how much is missing, and where?** With pandas, `isna()` returns a table of true/false values, which you only have to sum or average by column.

```python
profile = pd.read_csv(os.path.join(D, "customer_profiles.csv"))
summary = pd.DataFrame({"missing": profile.isna().sum(), "share_%": (profile.isna().mean() * 100).round(1)})
print(summary[summary["missing"] > 0])
```
<!--output-->
```text
                  missing  share_%
annual_income        1039     17.3
spend_2025            297      5.0
avg_satisfaction      562      9.4
```

Three columns out of eight have holes: income for 17.3% of the customers (the owner's number), 2025 spending for 5.0%, and average satisfaction for 9.4%. But these percentages by column do not say **how the holes combine**: is the customer whose income is missing also the one whose satisfaction is missing? Let us count the combinations.

```python
columns = ["annual_income", "spend_2025", "avg_satisfaction"]
combinations = profile[columns].isna().value_counts()
print(combinations.rename("customers").reset_index().to_string(index=False))
print("customers with at least one hole:", int(profile[columns].isna().any(axis=1).sum()))
```
<!--output-->
```text
 annual_income  spend_2025  avg_satisfaction  customers
         False       False             False       4277
          True       False             False        886
         False       False              True        435
         False        True             False        229
          True       False              True        105
          True        True             False         46
         False        True              True         20
          True        True              True          2
customers with at least one hole: 1723
```

Out of 6,000 customers, **4,277 are complete**; 1,723 (28.7%) have at least one hole. This is the number that matters for what follows: if you deleted every incomplete row, you would lose more than one customer in four, even though each column, taken alone, seems to have few holes. The holes **add up** from one column to the next.

![Missing values in the customer profiles: on the left the share by column, on the right the combinations of missing columns.](figures/ch01-missing.png)


> 🧭 **In practice.** Go through this ritual **before any calculation**: count the missing values by column, then by combination. In a spreadsheet, `COUNTBLANK` counts the empty cells; in SQL, `COUNT(*) - COUNT(column)` gives the number of `NULL` values in a column; in R, `colSums(is.na(profile))`. All three say the same thing, each with its own syntax.

### 1.1.2 Absence, zero, and special code

Not all empty cells are alike, and not all "strange" values are holes. Three situations are easily confused.

- **A real absence**: you do not know the value (the income of a customer who did not give it).
- **A zero**: you know the value, and it is zero (a customer who bought nothing spent \$0, not "an unknown amount").
- **A special code**: some software writes `ND`, `-`, `999`, `9999`, or `-1` in place of a hole. Read as a number, this code ruins everything; read as text, it blocks the calculation.

The following table gives the interpretation to keep for a few entries found in the shop's files.

| What you read | What it means | Treatment |
|------------------------------|--------------------------|--------------------------------|
| empty cell in `annual_income` | we do not know | missing (`NaN`) |
| `0` in `spend_2025` | no spending | a true zero, to be kept |
| `ND` in a stock table | no data | missing |
| `out` in a stock table | there is no product left | **zero**, not a missing value |
| `9999` in an amount | filler value written by the software | missing (or an error, section 1.2) |

The customer profiles happen to contain an instructive case. Customers **with no order in 2025** necessarily spent \$0: their spending is not "unknown", it can be **deduced**. Let us check whether the file knows it.

```python
no_order = profile["orders_2025"] == 0
print("customers with no order:", int(no_order.sum()))
print("with spending at 0:", int((profile.loc[no_order, "spend_2025"] == 0).sum()), "| with spending missing:", int(profile.loc[no_order, "spend_2025"].isna().sum()))
```
<!--output-->
```text
customers with no order: 2125
with spending at 0: 2024 | with spending missing: 101
```

Of the 2,125 customers with no order, 2,024 do have a spending of 0, and for **101 the spending is missing**: these 101 holes (out of 297) are not really missing values, and you can **fill them with certainty**. No statistical imputation matches a logical rule: before bringing out a model, look for what can be **deduced**.

```python
deduced_spend = profile["spend_2025"].where(~no_order, 0.0)        # $0 for those who bought nothing
print("spending values still missing after deduction:", int(deduced_spend.isna().sum()))
```
<!--output-->
```text
spending values still missing after deduction: 196
```

> ⚠️ **Pitfall.** Replacing **all** the holes with 0 is a common mistake: it turns an absence of information into information ("this customer spent \$0"), which drags the means down. Conversely, leaving the word `out` or the code `9999` in a numeric column ruins the reading. For each column, write down **what each special value means** before you treat it.

### 1.1.3 Why a value is missing: three mechanisms

Knowing **how much** is missing is not enough. What decides the treatment is **why** it is missing. Statisticians distinguish three mechanisms.

| Mechanism | Definition | Example from the shop |
|--------------------------|------------------------------|------------------------------|
| **MCAR** (*missing completely at random*) | the probability of being missing is the same for everyone | a spending value lost in a technical incident |
| **MAR** (*missing at random*) | it depends on **another, known variable** | income is missing more often among young people |
| **MNAR** (*missing not at random*) | it depends on **the missing value itself** | an unhappy customer does not answer the satisfaction question |

> 💡 **Intuition.** The words "*at random*" are misleading. MAR does not mean "by pure chance": it means that, **once you know** another variable (age, channel), the hole no longer depends on anything else. MNAR is the dreaded case: what is missing is precisely what is different about the empty cells, and nothing you have lets you recover it.

Let us see what the data allow us to say. For each of the three columns, we test whether being missing depends on age or on the acquisition channel, with a chi-square test (tests are covered in detail in Volume III; here the reading is simple: a tiny **p-value** signals a dependence).

```python
from scipy.stats import chi2_contingency
profile["age_class"] = pd.cut(profile["age"], [0, 29, 44, 59, 200], labels=["under 30", "30-44", "45-59", "60 and over"])
for col in ["spend_2025", "annual_income", "avg_satisfaction"]:
    for var in ["age_class", "acquisition_channel"]:
        p = chi2_contingency(pd.crosstab(profile[var], profile[col].isna()))[1]
        print(f"{col:17s} by {var:20s} p = {p:.2g}")
```
<!--output-->
```text
spend_2025        by age_class            p = 0.72
spend_2025        by acquisition_channel  p = 0.53
annual_income     by age_class            p = 7.2e-49
annual_income     by acquisition_channel  p = 1.4e-09
avg_satisfaction  by age_class            p = 0.76
avg_satisfaction  by acquisition_channel  p = 0.36
```

The reading is clear. **Spending** depends neither on age nor on channel (p-values of 0.72 and 0.53: nothing contradicts the idea of a hole made by chance). **Income**, on the other hand, is missing according to age and according to channel, with tiny p-values: the mechanism is not MCAR. The rates speak for themselves.

```python
print((profile.groupby("age_class", observed=True)["annual_income"].apply(lambda s: s.isna().mean() * 100)).round(1).to_string())
print((profile.groupby("acquisition_channel")["annual_income"].apply(lambda s: s.isna().mean() * 100)).round(1).to_string())
```
<!--output-->
```text
age_class
under 30       33.7
30-44          14.1
45-59          14.2
60 and over    13.4
acquisition_channel
Shop       16.4
Social     25.8
Website    15.8
```

Income is missing for **33.7% of the under-30s** against about 14% after that age, and for 25.8% of the customers who came through social media against 16% elsewhere: this is the profile of a **MAR** mechanism, which depends on two variables that we know (and the simulation was indeed built that way).

That leaves satisfaction. The tests find **no** dependence on age or channel (0.76 and 0.36): it looks like a random absence. Yet it is not one, and we can show it because, for once, we have **the truth**.

```python
truth = pd.read_csv(os.path.join(D, "customer_profiles_truth.csv"))
true_class = pd.cut(truth["avg_satisfaction"], [0, 2.5, 3.5, 4.5, 5.01], labels=["≤ 2.5", "2.5-3.5", "3.5-4.5", "> 4.5"])
print((profile["avg_satisfaction"].isna().groupby(true_class, observed=True).mean() * 100).round(1).to_string())
```
<!--output-->
```text
avg_satisfaction
≤ 2.5      37.6
2.5-3.5     7.5
3.5-4.5     8.9
> 4.5       7.1
```

The customers whose true satisfaction is 2.5 or less leave their cell empty **nearly five times as often** (37.6%) as the others (around 8%). The hole depends on the value that is missing: this is **MNAR**. Note what this implies: **no test on the observed data could have revealed it**, since the dependence goes through the value that we do not have.

![Three missingness mechanisms: spending is missing at random, income is missing according to age, satisfaction is missing according to its own value.](figures/ch01-mechanisms.png)


> ✅ **Key takeaways.** You can **refute** MCAR with the data (a hole that depends on age). You **cannot prove** MAR against MNAR with the observed data alone: it is a statement about the world, defended with knowledge of the business ("unhappy people do not answer"), not with a test.

### 1.1.4 What a deletion costs

The most natural reaction is to delete the incomplete rows (*listwise deletion*, or *complete cases*). Let us measure what it does, **by comparing with the truth**.

```python
complete = profile.dropna(subset=columns)
print(f"customers kept: {len(complete)} out of {len(profile)} ({len(complete) / len(profile) * 100:.1f}%)")
print("share of under-30s: truth", round((truth["age"] < 30).mean() * 100, 1), "% | complete cases", round((complete["age"] < 30).mean() * 100, 1), "%")
print("mean age: truth", round(truth["age"].mean(), 2), "| complete cases", round(complete["age"].mean(), 2))
```
<!--output-->
```text
customers kept: 4277 out of 6000 (71.3%)
share of under-30s: truth 16.7 % | complete cases 13.4 %
mean age: truth 43.29 | complete cases 44.08
```

We lose 28.7% of the customers, and those who remain are **older**: the share of under-30s goes from 16.7% to 13.4%. This is easy to explain: young people's incomes are missing more often (the MAR mechanism seen above), so they are underrepresented among the complete cases. What is the effect on the indicators themselves?

```python
for col in ["annual_income", "spend_2025", "avg_satisfaction"]:
    print(f"{col:17s} truth {truth[col].mean():10.2f} | observed values {profile[col].mean():10.2f} | complete cases {complete[col].mean():10.2f}")
low = lambda s: (s.dropna() <= 2.5).mean() * 100
print("share of satisfaction ≤ 2.5 (%): truth", round(low(truth["avg_satisfaction"]), 2), "| observed", round(low(profile["avg_satisfaction"]), 2))
```
<!--output-->
```text
annual_income     truth   28321.77 | observed values   28540.66 | complete cases   28462.78
spend_2025        truth     220.79 | observed values     221.47 | complete cases     220.55
avg_satisfaction  truth       3.73 | observed values       3.75 | complete cases       3.75
share of satisfaction ≤ 2.5 (%): truth 4.08 | observed 2.81
```

The lesson is **nuanced**: on the **means** of the observed values, the gap stays modest (+0.8% for income, +0.3% for spending, +0.5% for satisfaction), because in these data income depends little on age, and because missing satisfaction concerns only 9% of the customers. But on the **tail** of the distribution the error is heavy: the share of very unhappy customers is 4.1% in reality and 2.8% in the observed answers, or **nearly a third less**. Leaving these customers out paints **too rosy** a picture, and nobody sees it in the mean.

> ⚠️ **Pitfall.** "The mean hardly moves, so deleting is safe" is faulty reasoning. A mean can stay stable while the makeup of the sample changes (fewer young people) and the tail of the distribution disappears (fewer unhappy customers). Measure **what you are interested in**, not only the mean.

You also lose **precision**: with 4,277 customers instead of 6,000, confidence intervals widen by about 18% (the square root of the ratio of the sample sizes). So deletion is neither neutral nor free.

### 1.1.5 Four options, and how to choose

Faced with a column with holes, you have four strategies.

| Option | Principle | When it fits | Risk |
|--------------------|----------------------|--------------------------|------------------------|
| **Delete** the rows (or the column) | remove what is incomplete | few holes, MCAR mechanism, column not needed for the question | bias if MAR or MNAR, loss of precision |
| **Leave as is** | leave `NaN` and let the tool ignore it | means, counts by group, charts | forgetting that the calculation covers only a subset |
| **Impute** | replace with an estimated value (section 1.6) | a model or a table requires complete values | distorts the spread and the links between variables |
| **Flag** | add a "was missing" column | the absence itself is informative (MNAR plausible) | makes the table heavier; to be interpreted with care |

Tools do not all behave the same way in front of a hole, and this difference is a classic source of disagreement between two numbers. pandas, Excel (`AVERAGE`), and SQL (`AVG`) **ignore** missing values; R returns `NA` as long as you have not explicitly asked it to ignore them.

```r
profile <- read.csv(file.path(Sys.getenv("DATA"), "customer_profiles.csv"))
print(c(without_na_rm = mean(profile$annual_income), with_na_rm = mean(profile$annual_income, na.rm = TRUE)))
```
<!--output-->
```text
without_na_rm    with_na_rm 
           NA      28540.66 
```

The mean of \$28,540.66 is the same as in pandas: the number does not depend on the tool, only the **explicit request** (`na.rm = TRUE`) differs.

> 🧭 **In practice: how to decide.** Ask four questions, in this order. (1) *Can the value be deduced?* (a logical zero, another column): then deduce it. (2) *How much is missing, and by which likely mechanism?* Less than 5%, at random: deleting is defensible; more, or dependent on another variable: avoid it. (3) *What do you want to compute?* A mean by group can live with holes; many models cannot. (4) *Can you say it?* Whatever the choice, **write it down**: "income missing for 17.3% of the customers, ignored in the means".

> 📒 **Practice.** Workbook, chapter 1: applications 1.1 and 1.2, exercises 1.1 to 1.3.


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


## 1.3 Duplicates

A duplicate is one and the same fact recorded twice: an order exported in double, an item scanned twice, a customer entered under two spellings. It inflates the totals (revenue, number of customers), and it goes unnoticed, since a duplicated row looks like any ordinary row. This section teaches you to **define** duplicates, to **spot** them even when they are not identical, and to decide **which one to keep**.

### 1.3.1 Exact or fuzzy, natural key or surrogate key

An **exact** duplicate is a row identical, character for character, to another one. A **fuzzy** duplicate refers to the same reality written differently: "Mirela Dorvane" and "MIRELA DORVANE", "Mirela" and "M.". To know whether two rows are alike *enough*, you must first decide **what identifies** a record: its **key**.

- A **surrogate key** is a number assigned by the system (`crm_id`, `order_ref`). It is unique **by construction**... and therefore useless for detecting a customer entered twice: two entries of the same customer receive two different numbers.
- A **natural key** is a property of the real world that identifies the thing: a customer's email, the pair (ticket, product) of a register line. It is unique only **if the world is willing**.

pandas offers `duplicated()` (which marks the repeated rows) and `drop_duplicates()` (which removes them). The two arguments to know are `subset` (the columns that form the key) and `keep` (keep the first occurrence, the last one, or none). Let us apply them to the CRM's customer file: 7,140 rows for 6,000 customers.

```python
crm = pd.read_csv(os.path.join(D, "crm_customers.csv"), dtype=str)
without_id = crm.drop(columns="crm_id")
print("rows:", len(crm), "| exact duplicates (leaving out the surrogate key):", int(without_id.duplicated().sum()))
print(crm[without_id.duplicated(keep=False)][["first_name", "last_name", "email"]].drop_duplicates().to_string(index=False))
```
<!--output-->
```text
rows: 7140 | exact duplicates (leaving out the surrogate key): 139
first_name last_name            email
      Test      TEST test@example.com
```

There are 139 exact duplicates, and they are all **test rows** ("Test TEST", address `test@example.com`): 140 identical rows (the first one and its 139 copies) that must be set aside, but that are not customers. The CRM's real duplicates are **fuzzy**: looking for them with `duplicated()` over all the columns finds nothing. Let us take a natural key, the email, normalized (no spaces, no capitals).

```python
crm["email_key"] = crm["email"].str.strip().str.lower()
real = crm[crm["email_key"].notna() & (crm["email_key"] != "test@example.com")].copy()
email_duplicates = real.duplicated("email_key", keep="first")
print("rows with a usable email:", len(real), "| marked as duplicates by the normalized email:", int(email_duplicates.sum()))
```
<!--output-->
```text
rows with a usable email: 6769 | marked as duplicates by the normalized email: 677
```

The normalized email marks 677 rows as duplicates. How many **really** are? This is where the truth, which we do not have in real life, lets us judge the key.

```python
true_crm = pd.read_csv(os.path.join(D, "truth_crm.csv"))
real["crm_id"] = real["crm_id"].astype(int)
real = real.merge(true_crm[["crm_id", "customer_id"]], on="crm_id")
first = real.groupby("email_key")["customer_id"].transform("first")
wrongly = email_duplicates.values & (real["customer_id"] != first).values
print("wrongly marked (two different customers, same email):", int(wrongly.sum()))
actual = true_crm.loc[true_crm["customer_id"] > 0, "customer_id"]
print("real duplicates in the file (without the test rows):", int(actual.duplicated().sum()), "| found by the email:", int(email_duplicates.sum() - wrongly.sum()))
```
<!--output-->
```text
wrongly marked (two different customers, same email): 3
real duplicates in the file (without the test rows): 1000 | found by the email: 674
```

The record of this key: **674 real duplicates found out of 1,000** (a recall of 67%), **3 false alarms** (a precision of 99.6%). Two lessons. First, a natural key is never perfect: here, some different people were given the same address (they have the same name), and a third of the duplicates escape the email because theirs is missing or badly written. Second, no single key is enough: you **combine several** (email, then name and birth date, then phone), or you move on to **fuzzy matching**, the subject of section 2.5 in the next chapter.

> ⚠️ **Pitfall.** Removing duplicates over **all** the columns removes only the perfect copies. Removing them on a key that is **too loose** (the last name alone) merges different people. In both cases you go wrong without seeing it: always measure the number of rows removed, and look at a sample of them.

### 1.3.2 Export duplicates from the web platform

The shop's website exports its orders to `site_orders.csv`. An export that is launched again after an incident sometimes writes the same orders a second time: here is what that gives, and what it costs. We look only at January to August, before September's change of unit (section 1.4.2), so that the amounts can be compared.

```python
site = pd.read_csv(os.path.join(D, "site_orders.csv"), dtype=str)
print("rows:", len(site), "| distinct orders:", site["order_ref"].nunique(), "| strictly identical rows:", int(site.duplicated().sum()))
before = site[site["created_at"] < "2025-09-01"].copy()
before["total_n"] = before["total"].str.replace("$", "", regex=False).str.replace(" ", "", regex=False).str.replace(",", ".", regex=False).astype(float)
```
<!--output-->
```text
rows: 6259 | distinct orders: 6138 | strictly identical rows: 121
```

There are 121 rows too many: all the repeated rows are **exact copies**, easy to remove. But **two other types of rows must not count** in revenue: the test orders (address `test@example.com`) and the canceled orders (status `cancelled`; the other orders are marked paid, written `paid`, `Paid`, or `PAID`, so the case has to be normalized). Let us chain the three filters, counting at each step.

```python
a = before.drop_duplicates("order_ref")
b = a[~a["customer_email"].str.strip().str.lower().eq("test@example.com")]
c = b[b["status"].str.lower() != "cancelled"]
for name, t in [("raw rows", before), ("without export duplicates", a), ("without test orders", b), ("without canceled orders", c)]:
    print(f"{name:26s} {len(t):5,d} orders ${t['total_n'].sum():12,.2f}")
```
<!--output-->
```text
raw rows                   3,493 orders $  358,029.54
without export duplicates  3,431 orders $  350,778.16
without test orders        3,397 orders $  350,744.16
without canceled orders    3,295 orders $  340,260.31
```

From January to August, the raw total is \$358,029.54 for 3,493 rows. The duplicates inflate the count by 62 (1.8%) and the amount by \$7,251.38 (2.1%), the test orders add \$34, and the canceled orders another \$10,484 (3.1%). In all, **raw revenue overestimates the true figure by 5.2%**. The ultimate check is the truth: the valid orders are exactly 3,295, for \$340,260.31, just as the chain of three filters says.

```python
ts = pd.read_csv(os.path.join(D, "truth_site.csv"))
dates = site.drop_duplicates("order_ref").set_index("order_ref")["created_at"]
ts = ts[ts["defect"].isna() & (ts["order_ref"].map(dates) < "2025-09-01")]
print("truth:", f"{len(ts):,}", "valid orders,", f"${ts['true_total'].sum():,.2f}")
```
<!--output-->
```text
truth: 3,295 valid orders, $340,260.31
```

Remember the **method**: three filters, applied in an explicit order, each one with its count. This is what lets you answer the question "where does the difference between my number and the website's come from?".

### 1.3.3 Scan duplicates at the register: when the copy may be legitimate

The shop's cash register raises a subtler problem. When a cashier scans the same item twice by mistake, you get two identical lines on the same ticket. But **a customer may also buy the same item twice**: two identical, legitimate lines. Nothing in the file tells the two cases apart. Let us read the twelve files (the function `read_register`, which absorbs their different formats, is written in 1.4.6) and look for the identical lines.

```python
reg = pd.concat([C.read_register(f)[0] for f in sorted(glob.glob(os.path.join(D, "register", "*.csv")))], ignore_index=True)
reg["item"] = reg["item"].str.lower()
identical = reg.duplicated(["ticket", "item", "quantity", "unit_price", "amount"], keep="first")
print("lines in the files:", len(reg), "| lines identical to an earlier one:", int(identical.sum()))
```
<!--output-->
```text
lines in the files: 12678 | lines identical to an earlier one: 163
```

163 lines are identical to an earlier line of the same ticket. Should they all be removed? To decide, you need a **reference**: the shop's database does know what each ticket contains. We match each register line with a line of the database, using a key (ticket, item, quantity, price) completed with a **rank**: the first line "Throw, 1, \$22.56" of a ticket corresponds to the first one in the database, the second to the second, and so on. A register line **without a match** is a line too many.

```python
products = pd.read_csv(os.path.join(D, "products.csv"))[["product_id", "product_name"]]
base = pd.read_csv(os.path.join(D, "order_lines.csv")).merge(pd.read_csv(os.path.join(D, "orders.csv"))[["order_id", "channel", "order_date"]], on="order_id").merge(products, on="product_id")
base = base[(base["channel"] == "Shop") & (base["order_date"] >= "2025-01-01")].copy()
base["item"] = base["product_name"].str.lower()
key = ["order_id", "item", "quantity", "unit_price"]
for t in (reg, base):
    t["rank"] = t.groupby(key).cumcount()
matched = reg.merge(base[key + ["rank", "amount"]].rename(columns={"amount": "base_amount"}), on=key + ["rank"], how="left", indicator=True)
extra = matched["_merge"] == "left_only"
print("lines in the database:", len(base), "| register lines without a match:", int(extra.sum()))
```
<!--output-->
```text
lines in the database: 12611 | register lines without a match: 67
```

The database has 12,611 lines for the same tickets: there are **67 lines too many**, not 163. The **96 other "identical" lines** are real sales of two units of the same item. Let us measure the mistake that removing duplicates without a reference would make.

```python
usd = lambda x: f"${x:,.2f}"
print("with the reference:   ", int(extra.sum()), "lines removed, amount", usd(matched.loc[extra, "amount"].sum()))
print("without the reference:", int(identical.sum()), "lines removed, amount", usd(reg.loc[identical, "amount"].sum()))
```
<!--output-->
```text
with the reference:    67 lines removed, amount $3,126.29
without the reference: 163 lines removed, amount $7,576.01
```

With the reference, you remove exactly 67 lines (\$3,126.29). Without it, you remove 163 (\$7,576.01): **\$4,449.72 of real sales** would have disappeared. Reconciliation (chapter 3) generalizes this idea: a duplicate is proven against an **independent source**.

> 🧪 **Remark.** The last line of each monthly register file contains a **total**. The sum of these twelve totals (\$560,973.91) is **exactly** the database's revenue for these tickets: the register was right, and it is the export that lost some amounts and added duplicates (section 1.4.6). A displayed total is an excellent checkpoint, well worth keeping.

### 1.3.4 Which record to keep?

Once the duplicates are identified, you must keep **one**. Four criteria are common.

| Criterion | Principle | Suitable when |
|------------------------|------------------------------|------------------------------|
| **The most recent** | keep the last entry | the data change (address, phone) |
| **The most complete** | keep the row with the fewest holes | the copies differ in what they contain |
| **The most reliable source** | keep the record of the system of reference | one source is authoritative (the register software rather than the spreadsheet) |
| **The merge** | keep, column by column, the first value filled in | each copy has useful pieces |

Let us look at a pair from the CRM, found by the normalized email: records 3921 and 3922.

```python
pair = real[real["crm_id"].isin([3921, 3922])].sort_values("crm_id")[["crm_id", "first_name", "last_name", "city", "postal_code", "birth_date"]]
print(pair.to_string(index=False))
```
<!--output-->
```text
 crm_id first_name last_name   city postal_code birth_date
   3921     Ardare  Brentier  Cty A         NaN 05/02/1960
   3922     ARDARE  BRENTIER City A       01601 1960-05-02
```

The two rows describe the same person. The first has a typo in the city ("Cty A") and no postal code; the second has everything, but the name in capitals. The birth dates are not written in the same way: the second, `1960-05-02`, is May 2, 1960 without any doubt, and it reveals that the first, `05/02/1960`, was typed American style, month first, in a file that is supposed to put the day first (section 1.4.3 comes back to this trap). Keeping **the most complete row** and filling its holes with the other one gives the best record. In pandas, `groupby(...).first()` does exactly that: it takes, column by column, the first **non-empty** value.

```python
real["missing"] = real.isna().sum(axis=1)
merged = real.sort_values(["email_key", "missing"]).groupby("email_key", as_index=False).first()
print("rows before:", len(real), "| after merging by email:", len(merged))
print("postal codes missing before:", int(real["postal_code"].isna().sum()), "| after:", int(merged["postal_code"].isna().sum()))
```
<!--output-->
```text
rows before: 6769 | after merging by email: 6092
postal codes missing before: 408 | after: 328
```

We go from 6,769 rows to 6,092 records, and the number of missing postal codes from 408 to 328: **80 fewer holes**, because the code missing from one copy was almost always present in another. Two cautions. Three of these merges join two different customers (the three false alarms above): before merging for good, you would also require a similar name or birth date. And the 231 rows without an email are not merged (they escape this key): they will be matched in another way in the next chapter (section 2.5).

> ✅ **Key takeaways.** Dealing with duplicates takes **four acts**: (1) define the key; (2) spot the duplicates, **measuring** what is found and what is wrongly flagged; (3) choose the record to keep; (4) **log** what you removed (keep a table of the rows set aside, with the reason). A total that changes after duplicates are removed must be explainable line by line.

> 📒 **Practice.** Workbook, chapter 1: application 1.4, exercises 1.6 and 1.7.


## 1.4 Inconsistencies and format errors

Here is the last family of defects, and the most varied: everything that is *written* correctly... in a format other than the one you expected. A number that contains a currency symbol, a unit that changes without warning, a date that can be read in two ways, a city written in six ways, software that changes the format of its exports from one month to the next. These defects do not show in a table of counts; you have to go and **look at the values**.

### 1.4.1 Types: read as text first, convert explicitly

A CSV file contains nothing but text: it is the reading software that **guesses** the types. This guess is the first source of surprises. The website's export, for example, writes the order totals in three different ways. Let us read it **without guessing anything** (`dtype=str`), then ask pandas what it can convert directly.

```python
site = pd.read_csv(os.path.join(D, "site_orders.csv"), dtype=str)
direct = pd.to_numeric(site["total"], errors="coerce")
print("amounts converted directly:", int(direct.notna().sum()), "out of", len(site))
print("examples of amounts that resist:", site.loc[direct.isna(), "total"].head(4).tolist())
```
<!--output-->
```text
amounts converted directly: 4004 out of 6259
examples of amounts that resist: ['34,92 $', '63,66 $', '195,40 $', '81,07 $']
```

Only 4,004 totals out of 6,259 convert as they are: the others carry a "\$" symbol, a decimal comma, or a space between thousands ("1 245,00", the European way of writing 1,245.00). They are not wrong, they are **written for humans**. Let us write a small conversion function, and **check** that no value escapes it. It treats every comma as a decimal comma: that is right for this file, and wrong for an American one, where "1,245" would silently become 1.245. Look at the values before choosing the rule.

```python
def number(text):
    """"1 245,00 $" -> 1245.0; "45.9" -> 45.9"""
    return float(text.replace("$", "").replace(" ", "").replace(",", ".").strip())
site["total_n"] = site["total"].map(number)
print(site["total_n"].describe().round(1).to_string())
```
<!--output-->
```text
count     6259.0
mean      3996.3
std       6926.6
min          1.0
25%         68.9
50%        170.6
75%       5954.0
max      62883.0
```

No conversion error, but **this summary is suspicious**: a median order of \$171, when the third quartile is \$5,954 and the maximum \$62,883? The shop does not sell \$60,000 orders. The conversion succeeded technically; what remains is a defect of **unit**, which the next section tracks down.

> ⚠️ **Pitfall.** Two type errors are especially costly. **Identifiers read as numbers**: the postal code `01601` becomes `1601.0` (the leading zero disappears, and the column turns into decimal numbers if it has holes). **Dates read as text**: alphabetical sorting puts "10/03/2025" before "2/03/2025", whichever way you read them. Identifiers are read as **text**; dates are **converted explicitly, with a format**.

```python
default_crm = pd.read_csv(os.path.join(D, "crm_customers.csv"))
zero = pd.read_csv(os.path.join(D, "crm_customers.csv"), dtype=str)["postal_code"].str.startswith("0", na=False)
print("guessed type:", default_crm["postal_code"].dtype, "| codes starting with 0 read this way:", default_crm.loc[zero, "postal_code"].head(3).tolist())
```
<!--output-->
```text
guessed type: float64 | codes starting with 0 read this way: [5723.0, 9321.0, 5723.0]
```

### 1.4.2 Mixed units: the September change

Let us go back to the suspicious summary. A unit that changes **in the middle** of a file is detected by looking at the number **over time**. Let us compute, month by month, the median amount of a website order.

```python
site["dt"] = pd.to_datetime(site["created_at"].str.replace("Z", "", regex=False), format="mixed")
site["month"] = site["dt"].dt.strftime("%Y-%m")
print(site.groupby("month")["total_n"].median().round(0).rename_axis(None).to_string())
```
<!--output-->
```text
2025-01      74.0
2025-02      82.0
2025-03      84.0
2025-04      77.0
2025-05      80.0
2025-06      86.0
2025-07      90.0
2025-08      86.0
2025-09    1641.0
2025-10    8396.0
2025-11    7087.0
2025-12    7808.0
```

From January to August, the median order is between \$74 and \$90. In September it leaps to \$1,641, then moves between \$7,000 and \$8,400 until December: a factor of **nearly one hundred**. September is a "transition" month, with a median in between: this points to a change **in the middle of the month**. Let us look for the exact day.

```python
daily = site.set_index("dt")["total_n"].resample("D").median()
for day, value in daily["2025-09-12":"2025-09-17"].items():
    print(day.date(), round(value))
```
<!--output-->
```text
2025-09-12 97
2025-09-13 79
2025-09-14 49
2025-09-15 11676
2025-09-16 6979
2025-09-17 4419
```

The break is sharp: **on September 15**, the amount of an order is multiplied by roughly one hundred. The platform started exporting the totals **in cents**, without anyone announcing it. This kind of error is the most dangerous of all: no value is invalid in itself, a check such as "the amount is positive" stays silent, and the website's annual sum (more than 25 million) is wrong by a factor of forty.

![Median amount of a website order, by month, before and after correcting the unit (logarithmic scale).](figures/ch01-unit.png)

To correct it, we divide by one hundred **from the date of the break onward**, then we check. Three clues justify the correction: the break has a date, its ratio is one hundred, and it affects **all** the rows from September 15 on.

```python
site["corrected_total"] = np.where(site["dt"] >= "2025-09-15", site["total_n"] / 100, site["total_n"])
site_truth = pd.read_csv(os.path.join(D, "truth_site.csv")).drop_duplicates("order_ref")
checked = site.merge(site_truth[site_truth["defect"] != "test"], on="order_ref")
print("rows compared with the truth:", len(checked), "| largest gap: $", round((checked["corrected_total"] - checked["true_total"]).abs().max(), 2))
```
<!--output-->
```text
rows compared with the truth: 6199 | largest gap: $ 0.0
```

Over the 6,199 comparable rows (everything except the test orders), the largest gap is **\$0.00**: the correction recovers the original amounts exactly. Now let us go back to the website's revenue, applying in order the corrections seen since 1.3: duplicates, tests, canceled orders, unit.

```python
clean = site.drop_duplicates("order_ref")
clean = clean[~clean["customer_email"].str.strip().str.lower().eq("test@example.com") & (clean["status"].str.lower() != "cancelled")]
valid = site_truth[site_truth["defect"].isna()]
print("clean revenue:", f"${clean['corrected_total'].sum():,.2f}", "over", f"{len(clean):,}", "orders | truth:", f"${valid['true_total'].sum():,.2f}", "over", f"{len(valid):,}")
```
<!--output-->
```text
clean revenue: $600,164.13 over 5,897 orders | truth: $600,164.13 over 5,897
```

After the four corrections, the website's revenue is **\$600,164.13 over 5,897 orders**, **identical** to the truth, whereas the raw sum exceeded 25 million: a factor of forty.


> ✅ **Key takeaways.** To detect a change of unit or format: (1) **look at the distribution over time** (median by month or by day); (2) look for a **dated break** and a **simple ratio** (100, 1,000, or 1.2 for a 20% sales tax); (3) correct **from the date onward**, never "wherever the value is large"; (4) **check** with an independent source. And warn the team that runs the platform: the error will happen again.

### 1.4.3 Ambiguous dates: day/month or month/day?

Dates are the minefield of formats. In the CRM, birth dates are written in three forms: `1960-05-02` (year-month-day, no ambiguity), `2 May 1960` (the month in words, no ambiguity either), and `05/02/1960`, which is **ambiguous**. An American reader sees May 2 at once; but this CRM was set up with European settings, where the same characters mean February 5. Which one is it? Let us see what the values themselves can tell us.

```python
crm = pd.read_csv(os.path.join(D, "crm_customers.csv"), dtype=str)
crm["crm_id"] = crm["crm_id"].astype(int)
crm = crm.merge(pd.read_csv(os.path.join(D, "truth_crm.csv")), on="crm_id")
crm = crm[crm["customer_id"] > 0].copy()                      # set aside the 140 test rows
slash = crm["birth_date"].str.fullmatch(r"\d\d/\d\d/\d{4}")
field1, field2 = (pd.to_numeric(crm.loc[slash, "birth_date"].str[a:b]) for a, b in ((0, 2), (3, 5)))
print("dates with a '/':", int(slash.sum()), "out of", len(crm))
print("day/month for certain (1st field > 12):", int((field1 > 12).sum()), "| month/day for certain (2nd field > 12):", int((field2 > 12).sum()), "| ambiguous:", int(((field1 <= 12) & (field2 <= 12)).sum()))
```
<!--output-->
```text
dates with a '/': 4534 out of 7000
day/month for certain (1st field > 12): 2083 | month/day for certain (2nd field > 12): 634 | ambiguous: 1829
```

Of the 4,534 dates with a "/", 2,083 can **only** be day/month (the first number is greater than 12), 634 **only** month/day (the second is greater than 12), and **1,829 are ambiguous**. (The three counts exceed the total by 12: the impossible date "15/13/1990", which appears 12 times, is in both of the first two.) So part of the CRM was typed American style, in a system set up the European way, and nothing in the file says so. Can another column help? Let us see whether the entry source (checkout, website, import) explains the format, **using the truth** to know which rows are really American.

```python
american = crm["defects"].fillna("").str.contains("us_format")
print((american.groupby(crm["entry_source"]).mean() * 100).round(1).to_string())
wrong_ambiguous = american[slash] & (field1 <= 12) & (field2 <= 12) & (field1 != field2)
print("American dates wrongly read as day/month, with no visible error:", int(wrong_ambiguous.sum()), "out of", len(crm), "rows")
```
<!--output-->
```text
entry_source
checkout    14.8
import      15.9
website     15.0
American dates wrongly read as day/month, with no visible error: 398 out of 7000 rows
```

The share of American-style dates is the same (about 15%) whatever the source: **no column settles the question**. If you assume "day/month" everywhere, the American dates whose second number is greater than 12 become impossible ("05/27/1970" gives a month 27) and are detected; those whose two numbers are both 12 or less are read **without an error... but wrongly**. There are **398** of them, or 5.7% of the 7,000 rows: about one birth date in eighteen is wrong, without the slightest error message. And an American analyst who assumed "month/day" everywhere, out of habit, would do worse still: day/month is the majority here.

> 💡 **Intuition.** An ambiguous date is not a defect of the data, it is a defect of **the information**: the format was not passed on. It is settled at the source (ask the department that typed the data, require the ISO format `YYYY-MM-DD` in exports), not by an algorithm. The algorithm can only **measure** the risk: how many rows cannot be decided?

A defensible choice is to read as day/month (the majority hypothesis: more than three quarters of the dates that are certain are written that way), to **switch** to month/day when the month would be impossible, and to **flag** the risk for the ambiguous dates.

```python
def read_birth(s):
    if re.fullmatch(r"\d\d/\d\d/\d{4}", s) and int(s[3:5]) > 12:       # 2nd field impossible as a month: it is mm/dd
        return C.mixed_date(s, american=True)
    return C.mixed_date(s)                                             # otherwise dd/mm (a bet, risky if ambiguous)
crm["birth"] = crm["birth_date"].map(read_birth)
print("unreadable dates (NaT):", int(crm["birth"].isna().sum()), "| read:", int(crm["birth"].notna().sum()))
```
<!--output-->
```text
unreadable dates (NaT): 44 | read: 6956
```

This leaves 44 **unreadable** dates (February 31, "00/00/0000", month 13): they cannot be corrected, they are **flagged**. These are real typing errors, which section 1.4.5 will handle with consistency rules.

> ⚠️ **Pitfall.** A reading that "works" is not a correct reading. By default, `pd.to_datetime("05/02/1960")` reads month/day; `dayfirst=True` reads day/month; in both cases, **no error is raised**. Always write the **expected format** (`format="%d/%m/%Y"` here, `format="%m/%d/%Y"` for an American file): it fails loudly on what it cannot understand, which is precisely what you want.

### 1.4.4 Categories written in six ways

A categorical column (the city, the channel, the consent) should contain only a handful of values. Free typing produces dozens. How many distinct spellings of the city name are there in the CRM?

```python
print("distinct spellings of the city:", crm["city"].nunique())
print(crm["city"].value_counts().head(6).to_string())
```
<!--output-->
```text
distinct spellings of the city: 119
city
City A    618
City B    507
City C    440
City D    391
City E    331
City F    261
```

There are 119 spellings for 20 cities. The most frequent ones are clean; the long tail contains **capitals** ("CITY A"), **lowercase** ("city a"), **typos** ("Cty A"), a **final period** ("City A."), and, for about 2.7% of the rows, **Arabic** ("المدينة أ": "city A"). Let us look at the spellings of City A.

```python
print(sorted(crm.loc[crm["city"].str.strip().str.lower().str.rstrip(".").isin(["city a", "cty a"]) | crm["city"].str.endswith("أ"), "city"].unique()))
```
<!--output-->
```text
['CITY A', 'City A', 'City A.', 'Cty A', 'city a', 'المدينة أ']
```

Six spellings for a single city. The method is always the same: a **normalization function** (remove the spaces and the period, fix the case, correct the known typo, translate the Arabic) and, above all, a **lookup table** kept with the process, so that you know where each value comes from.

```python
def clean_city(s):
    s = s.strip()
    if s.startswith("المدينة"):                                  # Arabic: "المدينة أ" = "city A"
        return "City " + chr(65 + C.AR.index(s.split()[-1]))
    return C.normalize_city(s)
crm["clean_city"] = crm["city"].map(clean_city)
lookup = crm.groupby(["clean_city", "city"]).size().rename("rows").reset_index()
print("distinct spellings after cleaning:", crm["clean_city"].nunique(), "| rows in the lookup table:", len(lookup))
```
<!--output-->
```text
distinct spellings after cleaning: 20 | rows in the lookup table: 119
```

We go from 119 values to 20, with a 119-row table that documents each substitution. What remains is to **check**: is the cleaned city really the customer's city?

```python
true_city = crm.merge(pd.read_csv(os.path.join(D, "customers.csv"))[["customer_id", "city"]].rename(columns={"city": "city_true"}), on="customer_id")
print("cleaned cities identical to the truth:", round((true_city["clean_city"] == true_city["city_true"]).mean() * 100, 1), "% of", len(true_city), "rows")
```
<!--output-->
```text
cleaned cities identical to the truth: 100.0 % of 7000 rows
```

Marketing consent is another example, and a more delicate one: seven ways of writing it (`yes`, `Yes`, `YES`, `Y`, `1`, `TRUE`, empty).

```python
consent = {"yes": True, "y": True, "1": True, "true": True, "no": False}
crm["clean_consent"] = crm["marketing_consent"].str.strip().str.lower().map(consent)
print(crm["clean_consent"].value_counts(dropna=False).to_string())
```
<!--output-->
```text
clean_consent
True    4839
NaN     2161
```

Among the 7,000 rows, 4,839 express consent; **2,161 are empty**. The important point: an empty cell is **not a "no"**. It is not a "yes" either. It is the absence of an answer, treated as a **missing value**, with a concrete consequence: without explicit consent, no promotional message is sent (chapter 5, on privacy). The value `False` does not appear in these rows: the only "no" values in the original file are in the test rows.

### 1.4.5 Consistency rules between columns

A value can be correct **on its own** and absurd **next to another one**, such as a signup date earlier than the birth date. Other rules concern the form of a single value: a postal code with four digits, an email address without an at sign. These **consistency rules** are written as small logical expressions; you count the rows that break them.

```python
signup = pd.to_datetime(crm["signup_date"], format="%d/%m/%Y")
readable = crm["birth"].notna()
rules = {"readable birth date": readable,
         "birth between 1920 and 2010 (among the readable)": ~readable | crm["birth"].between("1920-01-01", "2010-12-31"),
         "signup after birth": ~readable | (signup >= crm["birth"]),
         "5-digit postal code (when filled in)": crm["postal_code"].isna() | crm["postal_code"].str.fullmatch(r"\d{5}"),
         "email of valid form (when filled in)": crm["email"].isna() | crm["email"].str.fullmatch(r"(?!.*\.\.)[\w.+-]+@[\w-]+\.[\w.]+")}
for name, ok in rules.items():
    print(f"{name:50s} {int((~ok).sum()):4d} rows break the rule")
```
<!--output-->
```text
readable birth date                                  44 rows break the rule
birth between 1920 and 2010 (among the readable)     24 rows break the rule
signup after birth                                   11 rows break the rule
5-digit postal code (when filled in)                199 rows break the rule
email of valid form (when filled in)                 95 rows break the rule
```

Each rule counts its violations, and each count can be **checked** against the truth: the 44 unreadable dates and the 24 dates outside 1920-2010 make **68 impossible dates**, exactly the number injected. The 199 postal codes with four digits are those that lost their leading zero (you **repair** them by padding on the left: `.str.zfill(5)`), and the 95 invalid addresses come from double at signs or consecutive dots (a regular expression that is too permissive lets the latter through: here they are explicitly forbidden with `(?!.*\.\.)`). As for the 11 violations of the rule "signup after birth", they are the birth dates set in 2030.

```python
repaired_code = crm["postal_code"].str.zfill(5)
print("5-digit postal codes after repair:", int(repaired_code.str.fullmatch(r"\d{5}").sum()), "out of", int(repaired_code.notna().sum()), "filled in")
```
<!--output-->
```text
5-digit postal codes after repair: 6576 out of 6576 filled in
```

> 🧭 **In practice.** Write your rules **in a table** (name, formula, number of violations, decision) and replay it with each new delivery of data. This is the beginning of a quality check (chapter 3). And tell apart **what can be repaired** (a lost zero), **what must be flagged** (an impossible date), and **what must be asked**: how many customers were under 18 when they signed up? Does the shop accept minors? A business rule that you **made up** is worth less than a question put to the owner.

### 1.4.6 When the schema changes from one file to the next

The cash register software sends one file a month. It looks the same from one month to the next; it is not. Let us look at the header and the first line of three months.

```python
for month in ("01", "07", "10"):
    raw = open(os.path.join(D, "register", f"register_2025-{month}.csv"), "rb").read()
    text = (raw.decode("cp1252") if month == "01" else raw.decode("utf-8-sig")).splitlines()
    print(month, "|", text[3][:78], "\n   |", text[4][:78])
```
<!--output-->
```text
01 | Ticket no.;Date;Time;Item;Category;Qty;Unit price;Amount 
   | T23468;01/01/2025;11:18;Skillet matte;Cookware;1;40,07;40,07
07 | Ticket no.;Date;Time;Item;Category;Quantity;Unit price;Amount 
   | T29050;01/07/25;10:59;Planter modern;Garden;1;51,40;51,40
10 | Ticket,Date,Time,Item,Category,Qty,Unit price,Discount (%),Amount 
   | "T31901","01/10/2025","10:05","Planter modern","Garden","3","51.40","0","154.2
```

The three months have **three formats**: `cp1252` encoding, then UTF-8 (an encoding is the code that turns bytes into characters, see 1.5.5); separator `;`, then `,`; decimal comma, then decimal point; "Qty", then "Quantity", then "Qty" again; a date such as `01/07/25` (July 1), with two digits for the year; an extra "Discount (%)" column; fields in quotation marks. You do not read twelve files with twelve scripts: you write **one reading function that detects** the format, in three small steps. The first **opens** the file, trying UTF-8 and then the old Windows encoding.

```python
def open_file(file):
    """lines of the file, trying UTF-8 and then the old Windows encoding"""
    raw = open(file, "rb").read()
    try:
        return raw.decode("utf-8-sig").splitlines(), "utf-8"
    except UnicodeDecodeError:
        return raw.decode("cp1252").splitlines(), "cp1252"
```

The second **cuts up** the file: it skips the title lines, finds the header, deduces the separator, removes the headers repeated on each "page", and reads the **displayed total** on the last line.

```python
is_header = lambda l: re.match(r'^"?(Ticket no\.|Ticket)', l) is not None
def cut_up(lines):
    """(header, data lines, separator, displayed total)"""
    i0 = next(i for i, l in enumerate(lines) if is_header(l))
    sep = ";" if lines[i0].count(";") > lines[i0].count(",") else ","
    total = float(lines[-1].split(sep)[-1].strip('"').replace(",", "."))
    return lines[i0], [l for l in lines[i0 + 1:-1] if not is_header(l)], sep, total
```

The third **standardizes** the column names, converts the numbers and the dates, and puts everything together.

```python
RENAME = {"Ticket no.": "ticket", "Ticket": "ticket", "Qty": "quantity", "Quantity": "quantity", "Date": "date", "Time": "time", "Item": "item",
          "Category": "category", "Unit price": "unit_price", "Discount (%)": "discount_pct", "Amount": "amount"}
def read_register(file):
    lines, enc = open_file(file)
    header, body, sep, total = cut_up(lines)
    t = pd.read_csv(io.StringIO("\n".join([header] + body)), sep=sep, dtype=str).rename(columns=RENAME)
    for c in ("unit_price", "amount"):
        t[c] = pd.to_numeric(t[c].str.replace(",", "."), errors="coerce")
    t["date"] = pd.to_datetime(t["date"], format="%d/%m/%y" if len(t["date"].iloc[0]) == 8 else "%d/%m/%Y")
    t["quantity"], t["order_id"] = t["quantity"].astype(int), t["ticket"].str[1:].astype(int)
    return t, total, f"{enc}, separator '{sep}'"
```

The most important part remains: **checking**. Each file ends with a displayed total. If our reading is faithful, the sum of the amounts read must match this total, or else the gap must be **explained**.

```python
files = sorted(glob.glob(os.path.join(D, "register", "*.csv")))
for f in files:
    t, total, desc = read_register(f)
    print(f"{os.path.basename(f)[9:16]} {desc:22s} {len(t):5d} lines {int(t['amount'].isna().sum()):3d} empty  sum {t['amount'].sum():9.2f}  total {total:9.2f}  gap {total - t['amount'].sum():8.2f}")
```
<!--output-->
```text
2025-01 cp1252, separator ';'    955 lines  36 empty  sum  37826.31  total  38882.41  gap  1056.10
2025-02 cp1252, separator ';'    770 lines  22 empty  sum  32273.46  total  33079.41  gap   805.95
2025-03 cp1252, separator ';'    916 lines  28 empty  sum  37863.67  total  39038.90  gap  1175.23
2025-04 cp1252, separator ';'   1013 lines  31 empty  sum  45426.14  total  45832.57  gap   406.43
2025-05 cp1252, separator ';'   1028 lines  31 empty  sum  43381.31  total  44905.92  gap  1524.61
2025-06 cp1252, separator ';'    973 lines  30 empty  sum  42277.42  total  43118.16  gap   840.74
2025-07 utf-8, separator ';'     877 lines  21 empty  sum  41035.68  total  41595.82  gap   560.14
2025-08 utf-8, separator ';'     814 lines  20 empty  sum  42350.83  total  42873.50  gap   522.67
2025-09 utf-8, separator ';'    1048 lines  31 empty  sum  45600.67  total  46354.25  gap   753.58
2025-10 utf-8, separator ','    1138 lines  38 empty  sum  49839.95  total  51321.48  gap  1481.53
2025-11 utf-8, separator ','    1452 lines  48 empty  sum  59096.64  total  60586.62  gap  1489.98
2025-12 utf-8, separator ','    1694 lines  63 empty  sum  70924.34  total  73384.87  gap  2460.53
```

The function reads all twelve files, whatever their format. Each month shows a **positive gap** (the displayed total exceeds the sum read) and a number of **empty** amounts: this is the signature of lost amounts. But the duplicated lines do the opposite (they add amounts that the total does not include). So is the gap **fully explained**? This is the moment to take up again the table `matched` from section 1.3.3, which matches each register line with a line of the database.

```python
sum_read = matched["amount"].sum()
empty_recovered = matched.loc[matched["amount"].isna() & ~extra, "base_amount"].sum()
doubles = matched.loc[extra, "amount"].sum()
displayed = sum(read_register(f)[1] for f in files)
print(f"sum read {sum_read:,.2f} − duplicated lines {doubles:,.2f} + empty amounts found in the database {empty_recovered:,.2f} = ${sum_read - doubles + empty_recovered:,.2f}")
print("total displayed by the register (sum of the twelve files):", f"${displayed:,.2f}")
```
<!--output-->
```text
sum read 547,896.42 − duplicated lines 3,126.29 + empty amounts found in the database 16,203.78 = $560,973.91
total displayed by the register (sum of the twelve files): $560,973.91
```

The overall gap (\$13,077.49) is explained **to the cent**: the empty amounts take \$16,203.78 away, and the duplicated lines add \$3,126.29. This is the most satisfying form of check: not "it looks right", but "the gap is explained, line by line".

> ✅ **Key takeaways.** A robust reading of a file that evolves follows four principles: **detect** (encoding, separator, header) rather than assume; **read everything as text**, then convert explicitly; **standardize** the column names with a lookup table; **check** each file against a fixed point (the displayed total) and explain the gaps. And keep the **original file** intact.

> 📒 **Practice.** Workbook, chapter 1: applications 1.5 and 1.6, exercises 1.8 and 1.9.


## 1.5 ➕ Going further: text, dates and times, encoding, multilingual data

> 🧭 **Supplementary section.** It extends section 1.4 with the defects specific to **text**: spaces, case, accents, invisible characters, encoding, and Arabic turning up in a column of cities. The rest of the chapter does not assume it.

A table of numbers is cleaned with comparisons; a table of **text** is cleaned with conventions, because two strings that look identical on the screen may be different for the computer. This section gives the few rules that prevent most of the nasty surprises.

### 1.5.1 Spaces, case, and accents: comparing without going wrong

Two files talk about the same products: the shop's catalog and the supplier's. To know how many of the supplier's descriptions correspond to a product of the shop, we compare them. Let us see what a naive comparison gives, then a **normalized** comparison.

```python
cat = pd.read_csv(os.path.join(D, "supplier_catalog.csv"), dtype=str)
names = set(pd.read_csv(os.path.join(D, "products.csv"))["product_name"])
print("supplier descriptions:", len(cat), "| distinct names in the shop:", len(names))
print("exact match:", int(cat["description"].isin(names).sum()))
print(cat["description"].head(4).tolist())
```
<!--output-->
```text
supplier descriptions: 118 | distinct names in the shop: 60
exact match: 38
[' Folder compact ', 'CUTTING BOARD COMPACT', 'CUSHION MATTE', 'Diffu. modern']
```

Of the 118 descriptions, only 38 match a name of the shop exactly. The examples show why: unnecessary spaces (`' Folder compact '`), capitals (`'CUTTING BOARD COMPACT'`), abbreviations (`'Diffu. modern'`). The first two defects are corrected by **normalization**; the third calls for fuzzy matching (section 2.5).

We build a **comparison key**: remove the spaces at both ends, reduce multiple spaces to one, switch to lowercase, and remove the accents. This key does not replace the original text (you keep the original for display): it serves only to **compare**.

```python
from unidecode import unidecode
def key(text):
    return re.sub(r"\s+", " ", unidecode(text).strip().lower())
keys = {key(n) for n in names}
print("after strip and lowercase:", int(cat["description"].str.strip().str.lower().isin({n.lower() for n in names}).sum()), "| after the full key (accents and spaces):", int(cat["description"].map(key).isin(keys).sum()))
print("same key for 'Étagère compact' and ' ETAGERE  Compact ':", key("Étagère compact") == key(" ETAGERE  Compact "))
```
<!--output-->
```text
after strip and lowercase: 78 | after the full key (accents and spaces): 78
same key for 'Étagère compact' and ' ETAGERE  Compact ': True
```

We go from 38 matches to 78 by removing spaces and capitals. Removing the accents adds none **in this file**: the only accented name in the shop, `Étagère` (a shelf unit), was not retyped without its accents in any description that could match. The last line shows why the step stays in the key all the same: many keyboards and programs write `ETAGERE`, and without it the match would be lost. The 40 remaining descriptions are abbreviations, words in another order or in another language, or products that the shop does not carry: a matching problem, not a normalization problem.

> ⚠️ **Pitfall.** Removing accents is **a destructive operation**: `resume` and `résumé`, `rose` and `rosé` become identical. Do it to **compare**, never to **store**. The same care applies to case: `str.title()` turns "d'Alembert" into "D'Alembert" and "McDonald" into "Mcdonald". Normalize in a key column, and keep the original next to it.

### 1.5.2 Unicode: the same character in two ways, and mojibake

An accented character can be written in two ways in Unicode: as **a single sign** (`é`, the composed form, NFC) or as **two signs** (the letter `e` followed by a combining accent, the decomposed form, NFD). On the screen they are identical. For the computer, they are two different strings.

```python
a, b = "Zoé", "Zoé"                      # "Zoé": combining accent, then composed character
print(a == b, "| lengths:", len(a), len(b), "| equal after NFC normalization:", unicodedata.normalize("NFC", a) == unicodedata.normalize("NFC", b))
```
<!--output-->
```text
False | lengths: 4 3 | equal after NFC normalization: True
```

Two strings that display alike but are not equal, and that have different lengths: this is the kind of defect that makes **a join fail for no apparent reason**. The remedy is to normalize to NFC as soon as you read the data (`unicodedata.normalize("NFC", text)`, or `.str.normalize("NFC")` in pandas).

The most visible defect of this kind is **mojibake**: text read with the wrong encoding. The CRM contains some. In UTF-8, the character `é` is written with **two bytes**; if a program reads them as two characters of the old Windows encoding (cp1252), it displays `Ã©`.

```python
crm = pd.read_csv(os.path.join(D, "crm_customers.csv"), dtype=str)
mojibake = crm["last_name"].str.contains("Ã|Â", regex=True)
print("é in UTF-8:", "é".encode("utf-8"), "| read as cp1252:", "é".encode("utf-8").decode("cp1252"))
print("damaged names in the CRM:", int(mojibake.sum()), "|", crm.loc[mojibake, "last_name"].head(3).tolist())
```
<!--output-->
```text
é in UTF-8: b'\xc3\xa9' | read as cp1252: Ã©
damaged names in the CRM: 213 | ['TarvaneÃ©', 'SomariÃ©', 'RavtierÃ©']
```

A library, `ftfy` (*fixes text for you*), detects these typical sequences and **reverses the error**: it guesses that `Ã©` is a badly decoded `é`.

```python
import ftfy
fixed = crm.loc[mojibake, "last_name"].map(ftfy.fix_text)
print(list(zip(crm.loc[mojibake, "last_name"].head(3), fixed.head(3))))
print("intact names wrongly changed by ftfy:", int((crm.loc[~mojibake, "last_name"].map(ftfy.fix_text) != crm.loc[~mojibake, "last_name"]).sum()))
```
<!--output-->
```text
[('TarvaneÃ©', 'Tarvaneé'), ('SomariÃ©', 'Somarié'), ('RavtierÃ©', 'Ravtieré')]
intact names wrongly changed by ftfy: 0
```

The correction gives the text back **as it was typed** (the final `é` really is part of the damaged entry) and changes none of the correct names: this is what you expect from a good repair tool, which must be **conservative**. But the best repair is not to break the text in the first place: read the file with the **right encoding** from the start (section 1.5.5).

### 1.5.3 Invisible characters and regular expressions

Two defects escape the eye: the **non-breaking space** (the character `\xa0`, which looks like a space) and zero-width characters, which take up no room on the screen. They make comparisons and joins fail.

```python
v1, v2 = "City A", "City\u00a0A"
print(v1 == v2, "|", repr(v2), "| with \\s in a regular expression:", re.sub(r"\s+", " ", v2) == v1)
```
<!--output-->
```text
False | 'City\xa0A' | with \s in a regular expression: True
```

In a **regular expression**, `\s` stands for any space (including the non-breaking one): `re.sub(r"\s+", " ", text)` is therefore a good cleaning reflex. It does not catch zero-width characters, which are not spaces: remove them by name, for example with `text.replace("\u200b", "")`. Regular expressions are the natural tool for anything that has a **shape**: phone number, postal code, email address, product reference. Here are the most useful patterns.

| Need | Pattern | Example |
|------------------------|----------------------|------------------------------------------|
| a digit, several digits | `\d`, `\d+` | `\d{5}`: exactly five digits |
| anything but a digit | `\D` | `re.sub(r"\D", "", "02 19.86")` removes the separators |
| space(s) | `\s`, `\s+` | `re.sub(r"\s+", " ", t)` |
| a set of characters | `[a-z]`, `[\w.+-]` | `[\w.+-]+@`: the start of an email address |
| start, end of the string | `^`, `$` | `str.fullmatch` requires the whole text to match |

Let us apply them to the CRM's **phone numbers**, written in five different ways. First, let us classify the formats (without displaying the numbers themselves: you do not spread personal data to illustrate a cleaning).

```python
def shape(s):
    if s.startswith("+"):
        return "international prefix"
    return "parentheses" if s.startswith("(") else "dots" if "." in s else "spaces" if " " in s else "digits only"
print(crm["phone"].map(shape).value_counts().to_string())
```
<!--output-->
```text
phone
digits only             1516
dots                    1469
international prefix    1420
parentheses             1408
spaces                  1327
```

Five shapes, in roughly equal shares. In this fictional country, a local number has ten digits and starts with 0, and the country code is `+99`. The normalization keeps the **digits** and handles the international prefix separately (its country code is replaced with the initial zero, as in the local convention). The result is accepted if it has the expected shape (ten digits starting with 0), otherwise it is **rejected**: an invalid value is worth more than an invented one.

```python
def clean_phone(s):
    digits = re.sub(r"\D", "", s)
    if s.startswith("+"):                                    # international prefix: the country code (2 digits here) becomes 0
        digits = "0" + digits[2:]
    return digits if re.fullmatch(r"0\d{9}", digits) else None
crm["tel"] = crm["phone"].map(clean_phone)
print("invalid numbers:", int(crm["tel"].isna().sum()), "| distinct lengths after cleaning:", int(crm["tel"].str.len().nunique()))
```
<!--output-->
```text
invalid numbers: 0 | distinct lengths after cleaning: 1
```

The 7,140 numbers come down to a single shape. What remains is to **check** that the normalization invents nothing: if two rows describe the same customer, they must have **the same normalized number**.

```python
truth = pd.read_csv(os.path.join(D, "truth_crm.csv"))
crm["crm_id"] = crm["crm_id"].astype(int)
x = crm.merge(truth, on="crm_id")
x = x[x["customer_id"] > 0]
print("customers whose rows have several different normalized numbers:", int((x.groupby("customer_id")["tel"].nunique() > 1).sum()), "out of", x["customer_id"].nunique())
```
<!--output-->
```text
customers whose rows have several different normalized numbers: 0 out of 6000
```

> ✅ **Key takeaways.** Four moves to normalize a text: **trim** the spaces, **reduce** multiple spaces (`\s+`), **standardize** the case and, if you are comparing, the accents, then **check** the shape with `fullmatch`. And always **keep the original** next to the cleaned value.

### 1.5.4 Dates and times: time zones and daylight saving time

A time without a time zone is ambiguous. The website's export writes dates in two ways: `2025-03-04 14:22:05` until September 14 (a time with no further indication) and `2025-09-15T14:22:05Z` from September 15 on (the `Z` means "UTC time", the world's reference time). If the times had been local and had really switched to UTC on that day, the orders would be spread differently over the day: a shop located one or two hours away from UTC would see its order times **shifted by as much**. Let us look.

```python
site = pd.read_csv(os.path.join(D, "site_orders.csv"), dtype=str)
site["utc"] = site["created_at"].str.endswith("Z")
site["hour"] = pd.to_datetime(site["created_at"].str.replace("Z", "", regex=False), format="mixed").dt.hour
print(site.groupby("utc")["hour"].agg(["size", "mean"]).round(2).rename(index={False: "no indication", True: "with Z"}).to_string())
```
<!--output-->
```text
               size   mean
utc                       
no indication  3741  15.45
with Z         2518  15.37
```

The mean hour of an order is 15.45 before September 15 and 15.37 after (in decimal hours, so the middle of the afternoon): **no shift** of one or two hours. So the `Z` did **not** come with a real change of time zone: either the platform labels local times "UTC", or the earlier times were already in UTC and nobody said so. A calculation does not settle this: you **ask the question** to the team that runs the platform. Remember the reasoning: **comparing a distribution before and after a change of format** is a good consistency test.

Daylight saving time adds a difficulty. When the clock moves forward (in spring), one local hour **does not exist**; when it moves back (in the fall), one local hour exists **twice**. The same text `02:30` then refers to two different instants, which only the offset from UTC tells apart. Here is the example of October 26, 2025, in central Europe; in most of the United States, the repeated hour was 1:00 to 2:00 a.m. on November 2.

```python
earlier = pd.Timestamp("2025-10-26 02:30:00+02:00").tz_convert("UTC")
later = pd.Timestamp("2025-10-26 02:30:00+01:00").tz_convert("UTC")
print("02:30 local time, first pass:", earlier, "| second pass:", later, "| gap:", later - earlier)
```
<!--output-->
```text
02:30 local time, first pass: 2025-10-26 00:30:00+00:00 | second pass: 2025-10-26 01:30:00+00:00 | gap: 0 days 01:00:00
```

> 🧭 **In practice.** For dates: store them in **ISO 8601** (`YYYY-MM-DDTHH:MM:SS`); **state the time zone** (or store in UTC) as soon as data come from several sources; always write the **format** when reading (`format="%d/%m/%Y"`); and beware of durations computed across a clock change.

### 1.5.5 Encoding: cp1252, UTF-8, and the byte order mark

A text file is nothing but a sequence of bytes; the **encoding** says how to turn them into characters. The two that you will meet: **cp1252** (the old Windows encoding for English and the languages of Western Europe) and **UTF-8** (today's standard, which can write everything, from accents to Arabic characters). A UTF-8 file may start with three invisible bytes, the **byte order mark** (*BOM*), added by some programs. The twelve register files provide a demonstration.

```python
january = open(os.path.join(D, "register", "register_2025-01.csv"), "rb").read()
july = open(os.path.join(D, "register", "register_2025-07.csv"), "rb").read()
print("start of January:", january[:3], "| start of July:", july[:3])
print("July read as cp1252:", repr(july.decode("cp1252")[:25]))
try:
    january.decode("utf-8")
except UnicodeDecodeError as error:
    print("January read as UTF-8:", str(error))
    print("the word around that byte:", january[error.start - 1:error.start + 4])
```
<!--output-->
```text
start of January: b'Reg' | start of July: b'\xef\xbb\xbf'
July read as cp1252: 'ï»¿Register export - Shop'
January read as UTF-8: 'utf-8' codec can't decode byte 0xe9 in position 522: invalid continuation byte
the word around that byte: b'D\xe9cor'
```

The July file starts with the three bytes `ef bb bf` of the BOM: read as cp1252, they display as `ï»¿` in front of the first word (this is the "ï»¿" that you sometimes see at the head of a badly read column). The January file is **not** UTF-8: its first `é`, in the category `Décor`, is coded with a single byte (`0xe9`). In UTF-8, that byte announces a character of three bytes, and the letters that follow do not fit: hence the error. The reading rule is that of the function written in 1.4.6: **try UTF-8 first** (it fails loudly on a file that is not UTF-8), then cp1252; with `utf-8-sig`, the BOM is swallowed.

> ⚠️ **Pitfall.** Reading a cp1252 file as UTF-8 crashes at the first accent (loud, and so much the better); reading a UTF-8 file as cp1252 **almost never** crashes and produces mojibake (silent, therefore dangerous). When you see `Ã©` in your data, it is UTF-8 read as cp1252: read the file again with the right encoding rather than repairing the text afterward.

### 1.5.6 Multilingual data: Arabic in a column of cities

The shop has Arabic-speaking customers, and some of them typed their city in their own language: City A is written `المدينة أ` (literally "the city A"). Out of 7,000 rows, 191 (2.7%) are in this case. Three things are worth understanding before you process this text, without being a specialist of the language.

**Logical order and display order.** Arabic is written from right to left. But the file stores the characters **in the order in which they are read** (logical order); it is the display that arranges them from right to left. The last character of the string is therefore indeed the last letter read, whatever its position on the screen.

```python
city = "المدينة أ"
print("length:", len(city), "| last character:", city[-1], unicodedata.name(city[-1]), "| writing direction:", unicodedata.bidirectional(city[-1]), "(AL = Arabic, L = Latin)")
```
<!--output-->
```text
length: 9 | last character: أ ARABIC LETTER ALEF WITH HAMZA ABOVE | writing direction: AL (AL = Arabic, L = Latin)
```

**The signs that vary.** Arabic is written with or without **short vowels** (combining signs placed above or below the letters, in a vocalized text for example), and it can stretch letters with a decorative horizontal stroke (the *tatweel*). Two spellings that read the same are then two different strings, which you **normalize** by removing these signs.

```python
vocalized = "الْمَدِينَة"
plain = re.sub("[\u064b-\u065f\u0640]", "", vocalized)         # short vowels and tatweel
print("characters before:", len(vocalized), "| after:", len(plain), "| result:", plain)
```
<!--output-->
```text
characters before: 11 | after: 7 | result: المدينة
```

**A normalization that destroys.** Here the trap is subtle: the letter that distinguishes the cities (`أ`, alef with hamza) has close variants (`ا`, `إ`, `آ`) that many normalization recipes **merge**. Applied to `المدينة أ`, such a recipe would give `المدينة ا`: City A would no longer be recognized, and cities told apart by two of these letters would be confused, which would break our lookup table. Our function `clean_city` (section 1.4.4) relies on the **exact** letter, and the **lookup table** keeps a trace of each substitution.

> 🧪 **Remark.** There is no universal recipe for multilingual text. Three simple habits: **keep the original** and add a normalized column; **normalize only what you are sure of** (removing short vowels is safe for comparing city names, merging letters is not); **have a reader of the language validate** the matches that count. Moving a name from Arabic to the Latin alphabet, or the other way around, is not a simple substitution of characters.

> 📒 **Practice.** Workbook, chapter 1: application 1.7, exercise 1.10.


## 1.6 ➕ Going further: imputation strategies and their impact

> 🧭 **Supplementary section.** It assumes section 1.1 (the missingness mechanisms). Imputation methods are compared here **with the truth**, which is the only honest way to judge them.

To **impute** is to replace a missing value with an estimated one. It is tempting (models like complete tables) and risky (you are manufacturing data). The right question is not "which method is the best?" but: **what do you want to preserve, and what do the other columns let you know?** For once, the chapter's data let us measure what each method damages, since we know the truth.

### 1.6.1 Imputing is predicting: what you want to preserve

An imputation is a **prediction** of the missing value from what is known elsewhere. You can judge it on three criteria, which do not always go together.

| You want to preserve... | Why | A method that does it badly |
|--------------------------|------------------------------|--------------------------------|
| **the mean** | the number announced must not move | deleting the rows (if the mechanism is not MCAR) |
| **the spread** | a confidence interval, a standard deviation, a share of extreme cases | replacing with the mean: the imputed values are all **identical** |
| **the links between variables** | a model, a correlation, a cross tabulation | replacing with the mean: the link is **weakened** |

A few simple methods cover the essentials. The **mean** (or the **median**, less sensitive to extremes) fills in a single central value. The **group mean** fills in the mean of a similar group (age and channel). **Regression** predicts the value with a linear model of the other columns. The **k nearest neighbors** take the mean of the ten customers who are most alike, judging by their other columns. Let us write them in one function.

```python
from sklearn.linear_model import LinearRegression
from sklearn.impute import KNNImputer
profile = pd.read_csv(os.path.join(D, "customer_profiles.csv"))
truth = pd.read_csv(os.path.join(D, "customer_profiles_truth.csv"))
profile["age_class"] = pd.cut(profile["age"], [0, 29, 44, 59, 200], labels=["under 30", "30-44", "45-59", "60 and over"])
X = pd.get_dummies(profile[["age", "acquisition_channel", "orders_2025", "site_minutes"]], drop_first=True).astype(float)
def imputations(col):
    m, obs = profile[col].isna(), profile[col]
    res = {"mean": pd.Series(obs.mean(), index=obs.index[m]), "median": pd.Series(obs.median(), index=obs.index[m])}
    res["group mean"] = profile.groupby(["age_class", "acquisition_channel"], observed=True)[col].transform("mean")[m]
    res["regression"] = pd.Series(LinearRegression().fit(X[~m], obs[~m]).predict(X[m]), index=obs.index[m])
    A = X.join(obs); Z = (A - A.mean()) / A.std()
    res["k nearest neighbors"] = pd.Series(KNNImputer(n_neighbors=10).fit_transform(Z)[:, -1][m.values] * obs.std() + obs.mean(), index=obs.index[m])
    return res
```

To **judge** each method, we compare the imputed values with the true ones: the typical error (the root mean squared error, over the imputed cells only), the **bias** of the mean obtained after imputation, and the standard deviation of the completed column. The last row recalls the **deletion** of the missing values (keep the observed values, ignore the rest).

```python
def table(col):
    m = profile[col].isna(); true = truth.loc[m, col]; rows = []
    for name, imp in imputations(col).items():
        full = profile[col].copy(); full[m] = imp
        rows.append((name, np.sqrt(((imp - true) ** 2).mean()), full.mean() - truth[col].mean(), full.std()))
    rows.append(("deleting the missing", np.nan, profile[col].mean() - truth[col].mean(), profile[col].std()))
    print(f"truth: mean {truth[col].mean():.2f}, standard deviation {truth[col].std():.2f}")
    print(pd.DataFrame(rows, columns=["method", "typical_error", "bias_of_mean", "std_dev"]).round(2).to_string(index=False))
```

### 1.6.2 Income: a variable that is hard to predict

Let us start with annual income, missing for 17% of the customers through a MAR mechanism (section 1.1.3): it is missing more often among the under-30s and for the social media channel.

```python
table("annual_income")
```
<!--output-->
```text
truth: mean 28321.77, standard deviation 11212.22
              method  typical_error  bias_of_mean  std_dev
                mean       11188.57        218.89 10201.99
              median       11137.51       -117.17 10228.39
          group mean       10180.03        -24.14 10364.80
          regression       10079.84        -23.01 10369.30
 k nearest neighbors       10457.96        -20.77 10433.35
deleting the missing            NaN        218.89 11219.76
```

Three lessons. **First: the mean is recovered well by the methods that take age and channel into account** (a bias of about −\$20 to −\$24, against +\$219 for the simple mean and for deletion). The former correct the MAR mechanism, the latter **ignore it**. **Second: the individual error remains huge** (about \$10,000 on a mean value of \$28,000), because age, channel, and buying behavior say little about income: no method recovers a customer's value, they only respect the mean of a group. **Third: imputation flattens the spread**. With the simple mean, the standard deviation falls to \$10,202 instead of \$11,212 (−9%), because 1,039 customers receive exactly the same value; the other methods do hardly better here (\$10,228 to \$10,433), since each fills in a value from the middle of a group, never an extreme one.

![Distribution of income: the truth, then after imputation by the mean (an artificial spike) and by regression (a narrower distribution).](figures/ch01-imputation.png)


> ⚠️ **Pitfall.** An imputed table **looks complete** and therefore more reliable; it is in fact more **misleading** than a table with honest holes, because the manufactured values do not have the variability of the real ones. A standard deviation, a confidence interval, or a share of customers "at risk" computed after imputation by the mean is **underestimated**.

### 1.6.3 Spending: when the other columns know

The 2025 spending is missing for 5% of the customers, **at random** (MCAR). But, unlike income, it is very predictable from another known column: the number of orders (a correlation of 0.92 in the truth).

```python
table("spend_2025")
```
<!--output-->
```text
truth: mean 220.79, standard deviation 317.98
              method  typical_error  bias_of_mean  std_dev
                mean         286.54          0.68   311.53
              median         307.15         -5.52   312.71
          group mean         286.11          0.66   311.55
          regression         106.83          0.27   316.67
 k nearest neighbors         118.76         -0.17   316.17
deleting the missing            NaN          0.68   319.54
```

The contrast with income is striking. The methods that use the number of orders **divide the error by almost three** (\$107 for regression, \$119 for the neighbors, against \$287 for the mean) and preserve the standard deviation (\$317 and \$316, against \$318 in truth). When another column **knows** something, model-based imputation is valuable; when none knows anything, it brings almost nothing. An imputation never creates information: it **redistributes** what exists.

Finally, let us look at what imputation does to the **links**: the correlation between spending and number of orders is 0.923 in truth.

```python
md = profile["spend_2025"].isna()
print("true correlation:", round(truth["spend_2025"].corr(truth["orders_2025"]), 3), "| observed values alone:", round(profile["spend_2025"].corr(profile["orders_2025"]), 3))
for name, imp in imputations("spend_2025").items():
    full = profile["spend_2025"].copy(); full[md] = imp
    print(f"{name:24s} {full.corr(profile['orders_2025']):.3f}")
```
<!--output-->
```text
true correlation: 0.923 | observed values alone: 0.922
mean                     0.905
median                   0.902
group mean               0.905
regression               0.925
k nearest neighbors      0.924
```

The mean **weakens** the correlation (0.905 instead of 0.923: the imputed values have no link with the number of orders), while regression and the neighbors **preserve** it (0.925 and 0.924). Beware of the other side of the coin: imputation by regression **manufactures** a relationship (it uses the relationship to predict); if you then fit a model between these two variables, the relationship is partly **circular**.

### 1.6.4 Satisfaction: no method repairs MNAR

The last case is the most instructive: average satisfaction, missing for 9% of the customers **according to its own value** (section 1.1.3). No other column knows what the customer thinks.

```python
table("avg_satisfaction")
```
<!--output-->
```text
truth: mean 3.73, standard deviation 0.68
              method  typical_error  bias_of_mean  std_dev
                mean           0.83          0.02     0.64
              median           0.83          0.02     0.64
          group mean           0.82          0.02     0.64
          regression           0.82          0.02     0.64
 k nearest neighbors           0.84          0.02     0.64
deleting the missing            NaN          0.02     0.67
```

All the methods are equivalent: the individual error (about 0.83 points) is the one you would make by guessing the mean, and **all of them keep the same bias** of +0.02 points. On the mean, the damage is small. On the **share of very unhappy customers** (satisfaction of 2.5 or less), it is substantial.

```python
ms = profile["avg_satisfaction"].isna()
print("share of satisfaction ≤ 2.5: truth", round((truth["avg_satisfaction"] <= 2.5).mean() * 100, 2), "% | observed values alone", round((profile["avg_satisfaction"].dropna() <= 2.5).mean() * 100, 2), "%")
for name, imp in imputations("avg_satisfaction").items():
    full = profile["avg_satisfaction"].copy(); full[ms] = imp
    print(f"after imputation ({name}): {(full <= 2.5).mean() * 100:.2f}%")
```
<!--output-->
```text
share of satisfaction ≤ 2.5: truth 4.08 % | observed values alone 2.81 %
after imputation (mean): 2.55%
after imputation (median): 2.55%
after imputation (group mean): 2.55%
after imputation (regression): 2.55%
after imputation (k nearest neighbors): 2.55%
```

Very unhappy customers make up 4.08% of all customers in truth. The observed values alone show 2.81%, because unhappy people answer less. And **every imputation gives 2.55%**, **worse** than doing nothing: the holes are filled with central values, which are never "very unhappy". MNAR erased the information, and imputation did not find it again.

What can you do? You cannot **correct** MNAR, but you can measure how much it **matters** with a **sensitivity analysis**: assume that the nonrespondents are less satisfied than the respondents by a certain gap $\delta$, and look at what becomes of the conclusion.

```python
obs = profile["avg_satisfaction"]
for delta in (0, 0.1, 0.2, 0.3):
    full = obs.copy(); full[ms] = obs.mean() - delta
    print(f"if the nonrespondents are {delta:.1f} points less satisfied: mean {full.mean():.3f}")
print("truth:", round(truth["avg_satisfaction"].mean(), 3), "| real gap between respondents and nonrespondents:", round(obs.mean() - truth.loc[ms, "avg_satisfaction"].mean(), 3))
```
<!--output-->
```text
if the nonrespondents are 0.0 points less satisfied: mean 3.747
if the nonrespondents are 0.1 points less satisfied: mean 3.738
if the nonrespondents are 0.2 points less satisfied: mean 3.728
if the nonrespondents are 0.3 points less satisfied: mean 3.719
truth: 3.729 | real gap between respondents and nonrespondents: 0.195
```

In real life, you do not know the gap (0.195 points here, which only the built-in truth reveals); you try a plausible range and **say what becomes of the conclusion**: "with a gap between 0 and 0.3 points, average satisfaction lies between 3.72 and 3.75". If the decision changes with the assumption, you need to collect data, not impute.

> ✅ **Key takeaways.** No imputation repairs **MNAR**. For MCAR, almost all methods preserve the mean; for MAR, you need methods that use the variables on which the absence depends; for MNAR, what remains is **sensitivity analysis** and collecting more information.

### 1.6.5 Multiple imputation: stating the uncertainty

A single imputation has a fundamental flaw: the imputed value is treated **as if it were true**. The confidence intervals computed afterward are therefore **too narrow**: they ignore that 17% of the incomes are estimates. **Multiple imputation** corrects this by producing not one completed table but **several** (twenty, for example), each with imputed values **drawn at random** within the model's uncertainty. You analyze each table, then **combine** the results: the mean of the means is the estimate, and the uncertainty adds the variability inside each table to the variability **between** the tables.

> 📐 **Combination rules (Rubin).** With $m$ imputed tables, estimates $\hat Q_1,\dots,\hat Q_m$, and estimated variances $U_1,\dots,U_m$: the final estimate is $\bar Q=\frac1m\sum \hat Q_i$; the within variance is $\bar U=\frac1m\sum U_i$; the between variance is $B=\frac1{m-1}\sum(\hat Q_i-\bar Q)^2$; the total variance is $T=\bar U+\left(1+\frac1m\right)B$.

```python
from sklearn.experimental import enable_iterative_imputer
from sklearn.impute import IterativeImputer
A = X.join(profile["annual_income"]); estimates, variances = [], []
for seed in range(20):
    full = pd.Series(IterativeImputer(sample_posterior=True, random_state=seed, max_iter=10).fit_transform(A)[:, -1], index=profile.index)
    estimates.append(full.mean()); variances.append(full.var() / len(full))
estimates, variances = np.array(estimates), np.array(variances)
within, between = variances.mean(), estimates.var(ddof=1)
print("combined mean:", round(estimates.mean(), 1), "| total standard error:", round(np.sqrt(within + (1 + 1 / 20) * between), 1), "(within", round(np.sqrt(within), 1), ", between", round(np.sqrt(between), 1), ")")
```
<!--output-->
```text
combined mean: 28303.9 | total standard error: 159.3 (within 145.4 , between 63.4 )
```

Let us compare with what imputation by the mean would have given, and with the observed values alone.

```python
full = profile["annual_income"].fillna(profile["annual_income"].mean())
print("standard error after imputation by the mean:", round(full.std() / np.sqrt(len(full)), 1), "| with the observed values alone:", round(profile["annual_income"].std() / np.sqrt(profile["annual_income"].notna().sum()), 1))
```
<!--output-->
```text
standard error after imputation by the mean: 131.7 | with the observed values alone: 159.3
```

After imputation by the mean, the naive calculation finds a **standard error of \$131.70**, or 17% **less** than the \$159.30 of multiple imputation. The naive calculation **believes it is more precise than it is**. Multiple imputation, for its part, is no more precise than the observed values alone (\$159.30 as well): the other columns say little about income, so there was no precision to gain. What it does gain is a better-placed estimate: \$28,304, closer to the truth (\$28,322) than the \$28,541 obtained by deleting the rows. Multiple imputation is the reference method when you need honest intervals; it is heavier, and rarely necessary for a simple mean by group.

### 1.6.6 The missingness indicator and the final decision

One last technique, a simple one, avoids having to choose: **keep a trace of the absence**. Next to the column, you add a column `..._missing` (1 if the value was missing, 0 otherwise), and you can then impute whatever you like. The indicator gives a model the chance to **see** the absence, which is itself a piece of information. Here it is one: the customers whose satisfaction is missing are, in truth, **less satisfied** than the respondents (3.55 on average against 3.75).

```python
profile["satisfaction_missing"] = profile["avg_satisfaction"].isna().astype(int)
print("true mean satisfaction of the customers whose value is missing:", round(truth.loc[ms, "avg_satisfaction"].mean(), 2), "| of those who answered:", round(truth.loc[~ms, "avg_satisfaction"].mean(), 2))
```
<!--output-->
```text
true mean satisfaction of the customers whose value is missing: 3.55 | of those who answered: 3.75
```

Here is the decision table to keep for preparing a column with holes.

| Situation | What to do | Suitable method |
|--------------------------------|------------------------------|------------------------------|
| A logical rule gives the value | **deduce** (section 1.1.2) | logical zero, value from another column |
| Few holes (less than 5%), at random | delete or leave | means that ignore missing values |
| Holes that depend on a known variable (MAR) | impute **with** that variable | group mean, regression, neighbors |
| Another column predicts the value well | impute with a model | regression, neighbors, multiple imputation |
| You need confidence intervals | impute **several times** | multiple imputation |
| The hole depends on the missing value (MNAR) | **measure the sensitivity**, collect | missingness indicator, explicit assumptions |

> ⚠️ **Pitfall.** Never impute **before** separating the training set from the test set, when the imputation serves a prediction model: computing the mean over the whole table leaks information from the test set into the training set. Imputation is learned on the training set and applied to the test set (this is what a *pipeline* does).

> 📒 **Practice.** Workbook, chapter 1: application 1.8, exercises 1.11 and 1.12.


## Chapter 1 summary

You can now:

- **spot** missing values by column **and by combination**, tell a real absence from a logical zero or a special code (`ND`, `9999`, `out`), **deduce** what can be deduced (101 spending values out of 297), and understand the three missingness mechanisms (**MCAR, MAR, MNAR**), knowing that only the first can be tested and that the last cannot be seen in the observed data;
- **measure what a deletion costs**: 28.7% of the customers lost, young people underrepresented (16.7% → 13.4%), while ignoring the missing answers takes the share of very unhappy customers from 4.1% to 2.8% even though the mean hardly moves;
- **separate** the error, the real extreme, and the rare case; compare statistical methods (interquartile range, z-score, robust z-score) **with business rules**, and never delete a value because it is extreme (126 customers more than three standard deviations away make 14.6% of revenue);
- **define a key** to detect duplicates, exact or fuzzy, measure what a key finds and what it wrongly flags, **choose the record to keep** (the most recent, the most complete, the most reliable, the merge), and **log** what you remove;
- **detect** a change of unit through the distribution over time (the cents of September 15), an ambiguous date (day/month against month/day), a category written in six ways, a broken consistency rule, and **read a series of files whose format changes** with a function that detects instead of assuming;
- (optionally) **normalize text** (spaces, case, accents, Unicode NFC, invisible characters), repair **mojibake**, read with the right **encoding**, understand time zones and daylight saving time, and handle a little **Arabic** without destroying it;
- (optionally) **compare imputations with the truth**, know their effects on the mean, the spread, and the links between variables, **measure the sensitivity** when the mechanism is MNAR, and state the uncertainty with **multiple imputation**.

The chapter put numbers on defects that are usually underestimated:

| Defect | What we measured |
|------------------------------|----------------------------------------------------|
| Missing values | 17.3% of incomes missing; 1,723 customers (28.7%) with at least one hole |
| Deleting the incomplete rows | under-30s: 16.7% → 13.4% |
| Ignoring the missing answers | very unhappy customers: 4.08% → 2.81% |
| Outliers | 85 wrong lines out of 6,000 (1.4%) inflate the total by **75%** |
| Statistical detection | interquartile range: precision 14.8%; z-score: recall 28.2%; business rule: 100% and 100% |
| Website duplicates, tests, canceled orders | revenue from January to August overestimated by 5.2% (\$358,030 against \$340,260) |
| Register duplicates | 67 lines too many; without a reference, 163 would be removed, including \$4,450 of real sales |
| Fuzzy duplicates in the CRM | the normalized email finds 674 of them out of 1,000, with 3 false alarms |
| Change of unit (cents) | raw sum for the website: \$25.0 million; clean revenue: \$600,164 (identical to the truth) |
| Ambiguous dates | 398 birth dates misread, without the slightest error message |
| Categories | 119 spellings of the city for 20 real cities |
| Twelve register files | a gap of \$13,077 between the sum read and the displayed total, explained to the cent |
| Imputing a variable that is hard to predict (income) | an individual error of \$10,000 to \$11,000 whatever the method; standard deviation flattened by 9% by the mean |
| Imputing a predictable variable (spending) | an error of \$107 with regression against \$287 with the mean |
| Imputing under MNAR (satisfaction) | 2.55% of very unhappy customers after imputation, against 4.08% in truth: worse than doing nothing |

The chapter's common thread fits in one sentence: **a cleaning is a series of decisions that you measure, write down, and check against an independent source**. Count before and after, keep the raw data intact, write functions rather than click, and prefer the business rule to the formula: these habits make a cleaning defensible, that is, repeatable and open to discussion.

Chapter 2 takes over: now that the data are clean, they must be **transformed and merged**: creating derived variables, joining sources that do not share the same key (the CRM, the website, the cash register, the supplier's catalog), and matching records that talk about the same thing without being written the same way, which section 1.3 only touched on.

> 📒 **Practice.** Workbook, chapter 1: applications 1.1 to 1.8 (missing-value report, missingness mechanisms, outliers, website duplicates, change of unit, twelve register files, CRM cleaning, imputations compared with the truth) and exercises 1.1 to 1.12.
