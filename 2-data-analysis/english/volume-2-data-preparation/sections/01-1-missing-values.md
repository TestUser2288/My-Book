```python hide
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, "build")
import tools_ch01 as C
D = os.environ["DATA"]
```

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

```python hide
C.fig_missing(profile, "figures/ch01-missing.png")
```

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

```python hide
C.fig_mechanisms(profile, truth, "figures/ch01-mechanisms.png")
```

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
