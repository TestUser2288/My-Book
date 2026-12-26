# The data and the environment of the volume

## One shop, ten years of business

In Volume I, we observed the shop over one year. Here, we follow **ten years of business**: a store opened in 2016, a website, then a presence on social media. The owner has grown her business, lived through a sudden stop in the spring of 2020, and launched a **welcome offer** assigned at random to new customers.

Three datasets, supplied in the `data/` folder, serve almost every chapter. They are produced by the script `build/shop_data2.py` with fixed seeds: you will get exactly the same figures as in the book.

| File | Contents | Rows | Used mainly in |
|---|---|---|---|
| `customers.csv` | one customer per row: age, city, acquisition channel, welcome offer, orders, average order value, spend, repurchase, tenure | 2,000 | chapters 1, 2, 5, 6, 7 |
| `satisfaction_survey.csv` | eight satisfaction questions (ratings from 1 to 5) for the customers who answered | 1,212 | chapter 3 |
| `monthly_sales.csv` | revenue and number of orders per month, 2016 to 2025 | 120 | chapter 4 |

No value is missing in the three files. To load them with pandas (Volume I, section 4.4), one line is enough:

```python
import pandas as pd
customers = pd.read_csv("data/customers.csv", parse_dates=["signup_date"])
print(customers.shape)
```
<!--output-->
```text
(2000, 12)
```

```python hide
import numpy as np
survey = pd.read_csv("data/satisfaction_survey.csv")
sales = pd.read_csv("data/monthly_sales.csv", parse_dates=["month"])
for name, tab in [("customers", customers), ("survey", survey), ("sales", sales)]:
    print(f"{name:9s} {tab.shape[0]:5d} rows, {tab.shape[1]:2d} columns, {int(tab.isna().sum().sum())} missing value(s)")
```
<!--output-->
```text
customers  2000 rows, 12 columns, 0 missing value(s)
survey     1212 rows,  9 columns, 0 missing value(s)
sales       120 rows,  5 columns, 0 missing value(s)
```

### The customer table

Here are the variables of `customers.csv`, with their statistical type, because the type is what will decide the model (chapters 1 and 2):

| Variable | Type | Meaning |
|---|---|---|
| `age` | quantitative | age at signup (18 to 75) |
| `city` | categorical, nominal | "City A" to "City E", or "Another city" |
| `acquisition_channel` | categorical, nominal | channel through which the customer arrived: `Shop` (the store), `Website` or `Social` (social media) |
| `signup_date` | date | between January 2019 and June 2025 |
| `welcome_offer` | binary (0/1) | 1 if the customer received a welcome offer; **assigned at random** |
| `orders_per_year` | count (0, 1, 2…) | number of orders over the year |
| `average_order` | quantitative ≥ 0 | average amount of an order in \$ (0 if there is no order) |
| `annual_spend` | quantitative ≥ 0 | total spend over the year in \$: many zeros, very skewed |
| `repurchase_12m` | binary (0/1) | did the customer buy again within twelve months? |
| `tenure_months` | quantitative, positive | length of the relationship, in months, **until departure or until the end of observation** |
| `churn` | binary (0/1) | 1: the departure was observed; 0: no departure observed (the customer is still here on 2025-12-31, or was lost to follow-up before that), so the duration is **censored** |

This last pair of columns, `tenure_months` and `churn`, deserves a moment. A customer who signed up in late June 2024 and is still active at the end of 2025 has a tenure of *at least* eighteen months, but we do not know how long it will be in the end. Ignoring these customers, or treating them as if they had left, would distort any analysis: this is the subject of chapter 5.

```python hide
print(customers[["age", "orders_per_year", "average_order", "annual_spend", "tenure_months"]].describe().round(1).to_string())
print()
print("share of customers without an order  :", round((customers["orders_per_year"] == 0).mean(), 3))
print("share of customers who bought again  :", round(customers["repurchase_12m"].mean(), 3))
print("departures observed / censored       :", int(customers["churn"].sum()), "/", int((1 - customers["churn"]).sum()))
print("annual spend: mean", round(customers["annual_spend"].mean(), 1), "; median", round(customers["annual_spend"].median(), 1))
print()
print(customers["acquisition_channel"].value_counts().to_string())
```
<!--output-->
```text
          age  orders_per_year  average_order  annual_spend  tenure_months
count  2000.0           2000.0         2000.0        2000.0         2000.0
mean     35.8              3.9           53.3         247.0           23.4
std      10.5              3.6           32.1         297.2           17.2
min      18.0              0.0            0.0           0.0            0.0
25%      28.0              1.0           36.2          62.0           10.0
50%      35.0              3.0           52.0         156.5           19.5
75%      43.0              5.0           70.2         326.8           32.8
max      73.0             29.0          245.1        2576.3           82.7

share of customers without an order  : 0.13
share of customers who bought again  : 0.509
departures observed / censored       : 977 / 1023
annual spend: mean 247.0 ; median 156.5

acquisition_channel
Social     816
Website    680
Shop       504
```

A few observations will guide the choice of models:

- **13% of customers placed no order at all**: annual spend therefore contains many exact zeros;
- annual spend is very skewed: its mean (\$247) is well above its median (\$156.50), like the amounts in Volume I;
- **slightly more than half of the tenures (1,023 out of 2,000) are censored**: these customers are still here, or were lost to follow-up before the end (section 5.1), and their final tenure is unknown; 977 departures were observed;
- about one customer in two (50.9%) bought again within twelve months;
- 816 customers arrived through social media, 680 through the website and 504 through the store.

The welcome offer is the most precious variable in the dataset when it comes to **causation**: it was assigned by a random draw (a coin flipped for each new customer), so it is, by construction, independent of age, city and everything else. The draw did balance the groups:

```python hide
balance = customers.groupby("welcome_offer").agg(
    customers=("customer_id", "count"),
    mean_age=("age", "mean"),
    share_social=("acquisition_channel", lambda s: (s == "Social").mean()),
    share_city_e=("city", lambda s: (s == "City E").mean()),
).round(3)
print(balance.to_string())
```
<!--output-->
```text
               customers  mean_age  share_social  share_city_e
welcome_offer                                                 
0                    985    36.114         0.403         0.303
1                   1015    35.397         0.413         0.317
```

| `welcome_offer` | customers | mean age | share of "Social" | share of "City E" |
|---|---:|---:|---:|---:|
| 0 | 985 | 36.1 | 40.3% | 30.3% |
| 1 | 1,015 | 35.4 | 41.3% | 31.7% |

The two groups look alike: this is exactly what randomization promises (we will come back to it in chapter 7).

### The satisfaction survey

Six customers out of ten (1,212 out of 2,000) answered eight questions, rated from 1 (very dissatisfied) to 5 (very satisfied). The first four are about the **products** (quality, finish, authenticity, value for money); the next four about the **service** (delivery times, packaging, customer relations, ease of returns). This structure is hidden in the data; the factor analysis of chapter 3 will recover it.

```python hide
print(survey.drop(columns="customer_id").describe().loc[["count", "mean", "std", "min", "max"]].round(2).to_string())
print()
print("mean correlation among q1..q4 :", round(survey[["q1","q2","q3","q4"]].corr().values[np.triu_indices(4, 1)].mean(), 2))
print("mean correlation among q5..q8 :", round(survey[["q5","q6","q7","q8"]].corr().values[np.triu_indices(4, 1)].mean(), 2))
print("mean correlation between (q1..q4) and q5 :", round(survey[[f"q{i}" for i in range(1, 5)]].corrwith(survey["q5"]).mean(), 2))
```
<!--output-->
```text
            q1       q2       q3       q4       q5       q6       q7       q8
count  1212.00  1212.00  1212.00  1212.00  1212.00  1212.00  1212.00  1212.00
mean      3.63     3.64     3.59     3.60     3.56     3.54     3.51     3.54
std       0.92     0.90     0.93     0.91     0.94     0.93     0.94     0.94
min       1.00     1.00     1.00     1.00     1.00     1.00     1.00     1.00
max       5.00     5.00     5.00     5.00     5.00     5.00     5.00     5.00

mean correlation among q1..q4 : 0.42
mean correlation among q5..q8 : 0.48
mean correlation between (q1..q4) and q5 : 0.12
```

The means of the eight ratings are all close to 3.5 (between 3.51 and 3.64). But the questions on the same theme are clearly more correlated with one another (0.42 on average for the products, 0.48 for the service) than with a question from the other theme (0.12 on average between the product questions and question 5, on service): two "blocks" take shape, without our having to say so.

### The monthly sales

`monthly_sales.csv` gives, for each of the 120 months from January 2016 to December 2025, the revenue (`revenue`, in \$), the number of orders, a promotion indicator (`promo`) and an indicator of the business shutdown (`covid`, March to June 2020).

```python hide
print(sales.head(3).to_string(index=False))
print("...")
print(sales.tail(2).to_string(index=False))
yearly = sales.groupby(sales["month"].dt.year)["revenue"].sum().round(0).astype(int)
print()
print(yearly.to_string())
```
<!--output-->
```text
     month  revenue  orders  promo  covid
2016-01-01    620.0      14      0      0
2016-02-01    757.5      11      0      0
2016-03-01   1007.0      13      0      0
...
     month  revenue  orders  promo  covid
2025-11-01   2608.5      47      0      0
2025-12-01   4175.0      63      1      0

month
2016    12658
2017    13846
2018    15280
2019    16828
2020    15680
2021    20847
2022    22934
2023    22884
2024    25249
2025    27630
```

Yearly revenue goes from \$12,658 in 2016 to \$27,630 in 2025: strong growth, interrupted in 2020 (\$15,680 that year, against \$16,828 in 2019) and marked by a pause in 2023. We will decompose this series (trend, seasonality, noise) in chapter 4.

> 📦 **The figures of Volume I and these ones are not the same, and that is normal.** In Volume I, we had a sample of 400 orders from the year 2025. Here, `monthly_sales.csv` gives the revenue over ten years: the year 2025 is of the same order of magnitude as the \$24,098 observed in Volume I, but the two datasets are independent. Do not try to match them row by row.

## The working environment

This volume uses the same tools as Volume I (Python, R, a terminal), with a few more libraries. If you followed chapter 6 of Volume I, you know how to create a virtual environment; here are the commands (not run here: they install packages on *your* machine).

```bash noexec
python -m venv .venv
source .venv/bin/activate        # on Windows: .venv\Scripts\activate
pip install numpy pandas scipy matplotlib seaborn statsmodels scikit-learn lifelines arch
```

What each new library is for:

| Library | What it does | Chapters |
|---|---|---|
| `statsmodels` | regression, GLM, time series, survival, tests: the reference statistical library in Python | 1, 2, 4 to 8 |
| `scikit-learn` | dimension reduction, clustering, regularization, cross-validation | 1, 2, 3, 7 |
| `lifelines` | survival analysis (only a few functions in this book) | 5 |
| `arch` | GARCH models | 4 |

For R readers, the packages `lme4`, `mgcv`, `survival`, `cmprsk` and `forecast` are used to **compare** some results with those of Python: this is an excellent way to check that you have understood the model, since two independent programs must give the same numbers.

The outputs in this book were produced with the following versions:

```python hide-code
import platform
import scipy, statsmodels, sklearn
print("Python      :", platform.python_version())
print("numpy       :", np.__version__)
print("pandas      :", pd.__version__)
print("scipy       :", scipy.__version__)
print("statsmodels :", statsmodels.__version__)
print("scikit-learn:", sklearn.__version__)
```
<!--output-->
```text
Python      : 3.13.3
numpy       : 2.5.3
pandas      : 3.0.6
scipy       : 1.18.1
statsmodels : 0.15.0
scikit-learn: 1.9.1
```

> ⚠️ **Different versions sometimes give very slight differences** in the last decimal of the estimates (optimization algorithms, rounding), never in the conclusions. If your figures differ in the first one or two significant digits, that is a warning sign; if they differ in the last decimal, that is normal.

> 🧭 **Ready?** In chapter 1, we start with the simplest and most important model in all of statistics: the least squares line, which you met several times in Volume I, at last extended to several variables.
