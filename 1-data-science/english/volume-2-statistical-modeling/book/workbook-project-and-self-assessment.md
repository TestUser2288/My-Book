# Volume project and self-assessment — exercises and applications

> 🧭 This workbook chapter closes Volume II. It contains the **volume project** (a complete modeling study: forecast the sales, understand who buys again, put a value on a customer, measure their lifetime, then decide) and **forty-two self-assessment questions** with their answers. It goes with the key points of the book and uses the data `customers.csv` and `monthly_sales.csv` from the `data/` folder: these data are **simulated**, which lets us reveal at the end what had been programmed.

## Volume project

> "Forecasting is easy: you only have to be wrong honestly, and say by how much."

In the workbook of Volume I, the closing project put simple measurements together. Here, we put **models** together: a time series to forecast, a generalized linear model to understand who buys again and how much each customer spends, a survival model to know how long a customer stays. In the end, these three results combine into a **decision**: is the welcome offer worth its cost?

> 🧭 **How to read this project.** It introduces no new concept: each step points to the section where the method is explained. The best way to use it: read the brief (P.1), close the book, try to answer by yourself, then compare. The data are **simulated** (see the introduction of the volume): in P.8, we will reveal what had been programmed and see how much of it our models recovered.

### P.1 The brief

Early January 2026, the owner writes to you:

> *"Hello! 2025 is closed and I am preparing the budget for 2026. I have four questions.*
>
> *1. How much am I going to sell in 2026, month by month? I need a range, not just a figure: I have to plan my cash flow.*
>
> *2. The welcome offer that I give at random to new customers: does it make them come back? And by how much?*
>
> *3. How much does a customer bring me per year? Does it depend on age, on the channel?*
>
> *4. And how long does a customer stay? What I would really like to know is what a customer is worth, and whether the welcome offer (it costs me about \$10 per customer) is worth it. Thank you!"*

The method follows six steps. Each one relies on a chapter of the volume.

| Step | Question | Tool | Chapter |
|---|---|---|---|
| **1. Check** | Are the data reliable? | checks, assertions | workbook of Volume I (project) |
| **2. Forecast** | The sales of 2026 | SARIMA with exogenous variables, backtest | 4 |
| **3. Understand repurchase** | Effect of the welcome offer | logistic regression | 2 (2.2, 2.4) |
| **4. Put a value** | How much does a customer bring in? | Tweedie / Gamma model | 2 (2.3, 2.6), 1 |
| **5. Last** | How long does a customer stay? | Kaplan-Meier, Cox | 5 |
| **6. Decide** | What is a customer worth? Does the offer pay for itself? | combining the models + uncertainty | 5, 6 (bootstrap: Volume I, section 3.3.5) |

### P.2 Step 1: load and check

```python
import warnings
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

warnings.filterwarnings("ignore")        # convergence warnings are examined one by one in the text

customers = pd.read_csv("data/customers.csv", parse_dates=["signup_date"])
sales = pd.read_csv("data/monthly_sales.csv", parse_dates=["month"], index_col="month")
sales.index.freq = "MS"
```

Before any analysis, we **test** the data: each check is a question whose expected answer we already know.

```python
checks = {
    "2,000 customers, unique identifiers": customers["customer_id"].is_unique and len(customers) == 2000,
    "no missing value (customers)": int(customers.isna().sum().sum()) == 0,
    "welcome_offer is only 0 or 1": set(customers["welcome_offer"]) == {0, 1},
    "spend is zero if and only if there is no order": bool(((customers["annual_spend"] == 0) == (customers["orders_per_year"] == 0)).all()),
    "tenure is zero or positive": bool((customers["tenure_months"] >= 0).all()),
    "120 consecutive months with no gap": len(sales) == 120 and bool((sales.index == pd.date_range("2016-01-01", periods=120, freq="MS")).all()),
    "revenue strictly positive": bool((sales["revenue"] > 0).all()),
}
for name, ok in checks.items():
    print("OK  " if ok else "FAIL", name)
assert all(checks.values())
```
<!--output-->
```text
OK   2,000 customers, unique identifiers
OK   no missing value (customers)
OK   welcome_offer is only 0 or 1
OK   spend is zero if and only if there is no order
OK   tenure is zero or positive
OK   120 consecutive months with no gap
OK   revenue strictly positive
```

As in the project of Volume I, a check that fails **stops** the program: a noisy crash is better than a wrong report.

### P.3 Step 2: forecast the sales of 2026 (question 1)

#### P.3.1 Look first, then set benchmarks

A time series is **drawn** before it is modeled (chapter 4, section 4.1). On the log scale, the seasonality becomes additive and the trend almost linear:

```python
y = np.log(sales["revenue"])
fig, ax = plt.subplots(1, 2, figsize=(11, 3.8))
ax[0].plot(sales.index, sales["revenue"], color="#2a78d6", lw=1.6)
ax[0].axvspan(pd.Timestamp("2020-03-01"), pd.Timestamp("2020-06-30"), color="#e34948", alpha=0.15)
ax[0].text(pd.Timestamp("2020-03-15"), sales["revenue"].max() * 0.93, "2020", color="#e34948", fontsize=9)
ax[0].set_title("Monthly revenue ($)")
ax[0].set_ylabel("$")
ax[1].plot(sales.index, y, color="#2a78d6", lw=1.6)
ax[1].set_title("Same series on the log scale")
ax[1].set_ylabel("log($)")
plt.tight_layout()
plt.savefig("figures/ch10-sales-series.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
figure saved
```

![Left: the shop's monthly revenue from 2016 to 2025 (the red band marks the shutdown of spring 2020). Right: the same series on the log scale, where the seasonality has the same amplitude at every level.](figures/ch10-sales-series.png)

To judge a forecasting model, we need a **benchmark**: a method so simple that failing to beat it would be worrying. The most useful one here is the **seasonal naive forecast**: "each month will look like the same month of the last known year". Its variant **with drift** adds the mean yearly growth observed so far.

We train on 2016-2023 and test on 2024-2025: neither the model nor the benchmarks see the months they have to forecast (chapter 4, section 4.3). The error measure is the **MAPE**, the mean absolute percentage error.

```python
X = sales[["promo", "covid"]].astype(float)
train, test = slice(None, "2023-12-01"), slice("2024-01-01", None)

def mape(actual, forecast):
    return float(np.mean(np.abs(actual - forecast) / actual) * 100)

last_year = sales["revenue"]["2023"].to_numpy()                # the last known year
growth = (y[train] - y[train].shift(12)).mean()                # mean yearly growth, on the log scale
seasonal_naive = np.tile(last_year, 2)
naive_drift = np.concatenate([last_year * np.exp(growth), last_year * np.exp(2 * growth)])
print(f"MAPE of the seasonal naive over 2024-2025            : {mape(sales['revenue'][test], seasonal_naive):.2f}%")
print(f"MAPE of the seasonal naive with drift over 2024-2025 : {mape(sales['revenue'][test], naive_drift):.2f}%")
```
<!--output-->
```text
MAPE of the seasonal naive over 2024-2025            : 13.49%
MAPE of the seasonal naive with drift over 2024-2025 : 6.70%
```

#### P.3.2 Fit and compare SARIMA models

Four candidates, all with a yearly seasonal component and the two exogenous variables `promo` (promotion this month) and `covid` (the 2020 shutdown):

```python
candidates = {
    "SARIMA(1,1,0)(0,1,1)12": dict(order=(1, 1, 0), seasonal_order=(0, 1, 1, 12), trend="n"),
    "SARIMA(1,1,1)(0,1,1)12": dict(order=(1, 1, 1), seasonal_order=(0, 1, 1, 12), trend="n"),
    "SARIMA(1,0,0)(0,1,1)12 + constant": dict(order=(1, 0, 0), seasonal_order=(0, 1, 1, 12), trend="c"),
    "SARIMA(2,0,0)(0,1,1)12 + constant": dict(order=(2, 0, 0), seasonal_order=(0, 1, 1, 12), trend="c"),
}
rows, fits = [], {}
for name, spec in candidates.items():
    res = sm.tsa.SARIMAX(y[train], exog=X[train], **spec).fit(disp=False)
    forecast = np.exp(res.get_forecast(24, exog=X[test]).predicted_mean)
    fits[name] = res
    rows.append({"model": name, "AIC": round(res.aic, 1), "test MAPE (%)": round(mape(sales["revenue"][test], forecast), 2)})
comparison = pd.DataFrame(rows)
print(comparison.to_string(index=False))
```
<!--output-->
```text
                            model    AIC  test MAPE (%)
           SARIMA(1,1,0)(0,1,1)12 -164.5           6.93
           SARIMA(1,1,1)(0,1,1)12 -176.7           8.23
SARIMA(1,0,0)(0,1,1)12 + constant -185.0           8.36
SARIMA(2,0,0)(0,1,1)12 + constant -184.0           8.29
```

> ⚠️ **AIC values can only be compared between models with the same order of differencing.** The two models "with a constant" received only the seasonal difference (d = 0), while the first two also received an ordinary difference (d = 1): their AICs are about different series. Comparing the AICs of one group with those of the other makes no sense, even if the table puts them side by side. It is the **MAPE over the test period**, measured on data the model has not seen, that decides here (chapter 4, section 4.3).

We keep the model that does best on the test. Its MAPE, 6.93%, clearly beats the seasonal naive (13.49%), but it is only level with the naive with drift (6.70%): over this window, most of the gain comes from growth (chapter 4, section 4.3). What the model adds is the effect of promotions and forecast intervals. We then look at whether its residuals resemble white noise: if they do not, the model has left some signal behind.

```python
best = comparison.sort_values("test MAPE (%)").iloc[0]["model"]
res = fits[best]
print("model kept:", best)
from statsmodels.stats.diagnostic import acorr_ljungbox
residuals = res.resid[13:]          # we drop the first residuals, dominated by the initialization
lb = acorr_ljungbox(residuals, lags=[12, 24], model_df=2, return_df=True)    # 2 AR/MA parameters estimated
print(lb.round(3).to_string())
```
<!--output-->
```text
model kept: SARIMA(1,1,0)(0,1,1)12
    lb_stat  lb_pvalue
12   13.760      0.184
24   25.206      0.287
```

The Ljung-Box p-values (chapter 4, section 4.1) are high: we detect no residual autocorrelation. The model has captured the structure.

#### P.3.3 Forecast 2026

We refit the chosen model on **all 120 months**, then forecast the 12 months of 2026. We have to supply the future values of the exogenous variables: no new shutdown (`covid` = 0), and an assumption about promotions. The owner plans a promotion in December, as in 2025:

```python
spec = candidates[best]
final = sm.tsa.SARIMAX(y, exog=X, **spec).fit(disp=False)
future = pd.date_range("2026-01-01", periods=12, freq="MS")
X_future = pd.DataFrame({"promo": 0.0, "covid": 0.0}, index=future)
X_future.loc["2026-12-01", "promo"] = 1.0
pred = final.get_forecast(12, exog=X_future)
ci = pred.conf_int(alpha=0.05)
outlook = pd.DataFrame({
    "forecast": np.exp(pred.predicted_mean),
    "low_95": np.exp(ci.iloc[:, 0]),
    "high_95": np.exp(ci.iloc[:, 1]),
}).round(0)
outlook.index = outlook.index.strftime("%Y-%m")
print(outlook.to_string())
print()
total_2025 = sales.loc["2025", "revenue"].sum()
total_2026 = outlook["forecast"].sum()
print(f"2025 total: ${total_2025:,.0f}   2026 forecast total: ${total_2026:,.0f}   ({100 * (total_2026 / total_2025 - 1):+.1f}%)")
```
<!--output-->
```text
         forecast  low_95  high_95
2026-01    1517.0  1306.0   1762.0
2026-02    1835.0  1504.0   2241.0
2026-03    2407.0  1893.0   3060.0
2026-04    2531.0  1923.0   3331.0
2026-05    2838.0  2091.0   3852.0
2026-06    3087.0  2212.0   4309.0
2026-07    3215.0  2245.0   4603.0
2026-08    2972.0  2026.0   4360.0
2026-09    2324.0  1549.0   3487.0
2026-10    2023.0  1320.0   3101.0
2026-11    2681.0  1714.0   4194.0
2026-12    4599.0  2883.0   7335.0

2025 total: $27,630   2026 forecast total: $32,029   (+15.9%)
```

The 95% bounds move apart as we go further into the future: the uncertainty accumulates. Here is the forecast as a picture:

```python
fig, ax = plt.subplots(figsize=(10, 3.9))
recent = sales.loc["2023":]
ax.plot(recent.index, recent["revenue"], color="#2a78d6", lw=1.8, label="observed")
ax.plot(future, np.exp(pred.predicted_mean), color="#eb6834", lw=1.8, label="2026 forecast")
ax.fill_between(future, np.exp(ci.iloc[:, 0]), np.exp(ci.iloc[:, 1]), color="#eb6834", alpha=0.18, label="95% interval")
ax.set_ylabel("revenue ($)")
ax.set_title("Forecast of monthly revenue for 2026")
ax.legend(frameon=False, loc="upper left")
plt.tight_layout()
plt.savefig("figures/ch10-forecast-2026.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
figure saved
```

![Revenue observed since 2023 and month-by-month forecast for 2026, with a 95% prediction interval.](figures/ch10-forecast-2026.png)

> ⚠️ **What the interval does not cover.** The 95% interval assumes that the **mechanism stays the same** in 2026. It covers neither a new crisis, nor new competition, nor a change of strategy. Moreover, the forecast is made on the logarithm and then brought back to the original scale: it is a forecast of the **median** of the month, slightly below its mean (chapter 4, section 4.3: the expected value of an exponential is greater than the exponential of the expected value). For cash flow, it is therefore wiser to look at the lower bound than at the central value.

> 🧪 **Two forecasts for the same year: which one should we believe?** In chapter 4 (section 4.3.7), the chosen model combines a seasonal difference and a deterministic trend; it forecasts **\$29,169** for 2026 (+5.6%), with a 95% interval from \$27,073 to \$31,397. The model chosen here (ordinary and seasonal differences, no trend) forecasts **\$32,029** (+15.9%), **above** the upper bound of that interval. The two models describe the same series and both can be defended, but their assumptions about the trend differ. The gap is a reminder that, on top of the statistical uncertainty that each interval measures, there is a **model uncertainty** that no interval measures. In practice, we deal with it by comparing several models, by looking at how far apart they are in a backtest (which is what this step does), and by presenting a **range** rather than a single figure.

### P.4 Step 3: does the welcome offer bring customers back? (question 2)

The variable to be explained is binary (`repurchase_12m`): a **logistic regression** (chapter 2, section 2.2). Above all, the offer was **assigned at random**: this is the ideal situation, in which the effect can be read as a **causal** effect (chapter 7 explains why). The other variables (age, channel) are there to refine, not to identify.

First the raw comparison, then the model:

```python
print(customers.groupby("welcome_offer")["repurchase_12m"].agg(customers="count", repurchase_rate="mean").round(3).to_string())
print()
logit = smf.logit("repurchase_12m ~ welcome_offer + I(age - 36) + C(acquisition_channel)", customers).fit(disp=0)
tab = pd.DataFrame({"coef": logit.params, "odds_ratio": np.exp(logit.params),
                    "CI95_low": np.exp(logit.conf_int()[0]), "CI95_high": np.exp(logit.conf_int()[1]),
                    "p": logit.pvalues}).round(3)
print(tab.to_string())
```
<!--output-->
```text
               customers  repurchase_rate
welcome_offer                            
0                    985            0.448
1                   1015            0.569

                                    coef  odds_ratio  CI95_low  CI95_high      p
Intercept                          0.031       1.031     0.847      1.255  0.761
C(acquisition_channel)[T.Social]  -0.463       0.629     0.502      0.789  0.000
C(acquisition_channel)[T.Website] -0.168       0.846     0.669      1.069  0.161
welcome_offer                      0.493       1.638     1.370      1.957  0.000
I(age - 36)                       -0.015       0.985     0.976      0.993  0.000
```

A coefficient is interpreted on the **logit** scale; we make it readable by taking its exponential, which gives an **odds ratio**. But an odds ratio is not a difference in probability, and the difference is what the owner wants: "by how much does the offer raise the probability of buying again?". We compute it by **predicting two worlds**: the world where every customer received the offer, and the one where nobody did (the "average marginal effect"). We then give it a confidence interval with the **bootstrap** (Volume I, section 3.3.5).

```python
def offer_effect(df):
    m = smf.logit("repurchase_12m ~ welcome_offer + I(age - 36) + C(acquisition_channel)", df).fit(disp=0)
    return float((m.predict(df.assign(welcome_offer=1)) - m.predict(df.assign(welcome_offer=0))).mean())

ame = offer_effect(customers)
rng = np.random.default_rng(2026)
boot = np.array([offer_effect(customers.sample(len(customers), replace=True, random_state=int(s)))
                 for s in rng.integers(0, 2**31 - 1, 300)])
ame_low, ame_high = np.percentile(boot, [2.5, 97.5])
print(f"average effect of the offer on the probability of buying again: {100 * ame:+.1f} points")
print(f"95% confidence interval (bootstrap, 300 resamples): [{100 * ame_low:+.1f}, {100 * ame_high:+.1f}] points")
```
<!--output-->
```text
average effect of the offer on the probability of buying again: +12.1 points
95% confidence interval (bootstrap, 300 resamples): [+7.6, +16.3] points
```

It remains to check that the model is **usable**. Two checks (chapter 2, section 2.4): its power to discriminate (the area under the ROC curve) and its **calibration** (when the model says "60%", do we see about 60% of repurchases?).

```python
from sklearn.metrics import roc_auc_score
p = logit.predict(customers)
print(f"AUC: {roc_auc_score(customers['repurchase_12m'], p):.3f}")
fifth = pd.qcut(p, 5, labels=False)
calib = customers.assign(p=p, group=fifth).groupby("group").agg(
    customers=("p", "size"), mean_predicted_prob=("p", "mean"), observed_rate=("repurchase_12m", "mean")).round(3)
print(calib.to_string())
```
<!--output-->
```text
AUC: 0.597
       customers  mean_predicted_prob  observed_rate
group                                               
0            410                0.386          0.371
1            394                0.462          0.497
2            398                0.512          0.515
3            400                0.560          0.538
4            398                0.630          0.631
```

> 💡 **Reading a modest AUC.** An AUC close to 0.6 means that the model does not rank customers very well one by one: knowing that a customer is young, came from social media and received the offer helps little to predict **their** repurchase, because most of the variability comes from factors that we do not observe. This does not contradict the quality of the estimate of the **average effect** of the offer: you can estimate an average difference very precisely and still predict each individual badly. Predicting and explaining are two different tasks.

### P.5 Step 4: how much does a customer bring in? (question 3)

Annual spend is positive, skewed, with **13% of zeros** (the customers without an order): neither the normal distribution nor the Gamma model alone (which requires strictly positive values) is suitable. Two solutions from chapter 2:

1. the **Tweedie** model (section 2.6), which handles the zeros and the positive part in one go;
2. a **two-part model** (sections 2.3 and 2.6): a logistic regression for "does the customer place at least one order?", then a Gamma on the spend of the buyers.

```python
customers["buys"] = (customers["orders_per_year"] > 0).astype(int)
formula = "~ I(age - 36) + C(acquisition_channel) + welcome_offer"

tweedie = smf.glm("annual_spend " + formula, customers,
                  family=sm.families.Tweedie(var_power=1.5, link=sm.families.links.Log())).fit()
part1 = smf.logit("buys " + formula, customers).fit(disp=0)
part2 = smf.glm("annual_spend " + formula, customers[customers["buys"] == 1],
                family=sm.families.Gamma(sm.families.links.Log())).fit()

two_parts = part1.predict(customers) * part2.predict(customers)
print(f"mean annual spend observed              : ${customers['annual_spend'].mean():.1f}")
print(f"predicted by the Tweedie model          : ${tweedie.predict(customers).mean():.1f}")
print(f"predicted by the two-part model         : ${two_parts.mean():.1f}")
print(f"correlation between the two predictions : {np.corrcoef(tweedie.predict(customers), two_parts)[0, 1]:.3f}")
print()
coefs = pd.DataFrame({"Tweedie": tweedie.params, "Gamma (buyers)": part2.params}).round(3)
coefs["Tweedie effect (%)"] = ((np.exp(coefs["Tweedie"]) - 1) * 100).round(1)
coefs.loc["Intercept", "Tweedie effect (%)"] = np.nan      # the intercept is not read as a percentage
print(coefs.to_string())
print()
print(f"effect of the offer on the probability of at least one order: logit coef = {part1.params['welcome_offer']:+.3f}, p = {part1.pvalues['welcome_offer']:.2f}")
```
<!--output-->
```text
mean annual spend observed              : $247.0
predicted by the Tweedie model          : $247.0
predicted by the two-part model         : $247.0
correlation between the two predictions : 1.000

                                   Tweedie  Gamma (buyers)  Tweedie effect (%)
Intercept                            5.766           5.880                 NaN
C(acquisition_channel)[T.Social]    -0.555          -0.499               -42.6
C(acquisition_channel)[T.Website]   -0.151          -0.152               -14.0
I(age - 36)                          0.008           0.008                 0.8
welcome_offer                       -0.014          -0.010                -1.4

effect of the offer on the probability of at least one order: logit coef = -0.027, p = 0.84
```

The two approaches give practically identical predictions. The coefficients of a model with a log link are read as **percentages**: `exp(coef) - 1` is the relative change in mean spend for one unit of the variable. The table shows a result that is **nuanced, and important for what follows**: the welcome offer has practically **no effect** on annual spend (nor on the probability of placing an order), whereas the acquisition channel has a clear one.

```python
profiles = pd.DataFrame({"age": [25, 25, 40, 40], "acquisition_channel": ["Social", "Shop", "Social", "Shop"],
                         "welcome_offer": [0, 0, 0, 0]})
profiles["annual_value_$"] = tweedie.predict(profiles).round(1)
print(profiles.to_string(index=False))
```
<!--output-->
```text
 age acquisition_channel  welcome_offer  annual_value_$
  25              Social              0           167.5
  25                Shop              0           291.8
  40              Social              0           189.2
  40                Shop              0           329.8
```

### P.6 Step 5: how long does a customer stay? (question 4)

Here, the duration is **censored**: for 1,023 customers out of 2,000, no departure was observed (they are still here in December 2025, or were lost to follow-up before that). Ignoring them, or treating them as departures, would bias everything (chapter 5, section 5.1). We start with the **Kaplan-Meier estimator** of the survival function, written by hand (section 5.2): at each departure date, we multiply the survival by the proportion of customers who survived among those who were still here.

```python
def kaplan_meier(durations, events):
    """Returns the departure times and the matching survival S(t)."""
    durations, events = np.asarray(durations, float), np.asarray(events, int)
    times = np.unique(durations[events == 1])
    s, curve = 1.0, []
    for t in times:
        at_risk = np.sum(durations >= t)
        departures = np.sum((durations == t) & (events == 1))
        s *= 1 - departures / at_risk
        curve.append(s)
    return times, np.array(curve)

def survival_at(t, times, curve):
    """S(t): value of the step function at t (1 before the first departure)."""
    i = np.searchsorted(times, t, side="right") - 1
    return 1.0 if i < 0 else curve[i]

def median_survival(times, curve):
    below = np.where(curve <= 0.5)[0]
    return float(times[below[0]]) if len(below) else np.nan

for name, g in customers.groupby("welcome_offer"):
    t, s = kaplan_meier(g["tenure_months"], g["churn"])
    print(f"offer = {name}: median = {median_survival(t, s):.1f} months;  "
          f"survival at 12, 24, 36 months = {survival_at(12, t, s):.3f}, {survival_at(24, t, s):.3f}, {survival_at(36, t, s):.3f}")
```
<!--output-->
```text
offer = 0: median = 28.1 months;  survival at 12, 24, 36 months = 0.790, 0.573, 0.393
offer = 1: median = 36.6 months;  survival at 12, 24, 36 months = 0.858, 0.691, 0.509
```

Let us check our implementation against the one in `statsmodels`, then fit the **Cox model** (section 5.3), which estimates the effect of several variables at once on the hazard of leaving:

```python
from statsmodels.duration.survfunc import SurvfuncRight
g1 = customers[customers["welcome_offer"] == 1]
sf = SurvfuncRight(g1["tenure_months"], g1["churn"])
t_h, s_h = kaplan_meier(g1["tenure_months"], g1["churn"])
gaps = [abs(survival_at(t, t_h, s_h) - float(sf.surv_prob[max(np.searchsorted(sf.surv_times, t, side="right") - 1, 0)]))
        for t in range(6, 61, 6)]
print(f"largest gap with statsmodels on the grid 6, 12, ..., 60 months: {max(gaps):.1e}")

from statsmodels.duration.hazard_regression import PHReg
exog = pd.get_dummies(customers[["welcome_offer", "age", "acquisition_channel"]], columns=["acquisition_channel"], drop_first=True, dtype=float)
cox = PHReg(customers["tenure_months"], exog, status=customers["churn"]).fit()
summary = pd.DataFrame({"coef": cox.params, "hazard_ratio": np.exp(cox.params),
                        "CI95_low": np.exp(cox.params - 1.96 * cox.bse), "CI95_high": np.exp(cox.params + 1.96 * cox.bse),
                        "p": cox.pvalues}, index=exog.columns).round(3)
print(summary.to_string())
```
<!--output-->
```text
largest gap with statsmodels on the grid 6, 12, ..., 60 months: 2.2e-16
                              coef  hazard_ratio  CI95_low  CI95_high    p
welcome_offer               -0.406         0.666     0.587      0.756  0.0
age                         -0.014         0.986     0.981      0.992  0.0
acquisition_channel_Social   0.635         1.887     1.600      2.226  0.0
acquisition_channel_Website  0.326         1.385     1.164      1.648  0.0
```

A **hazard ratio** below 1 means that the variable *reduces* the hazard of leaving. The welcome offer reduces the hazard of leaving by about a third; the customers who arrived through social media or the website leave faster than those of the shop (the reference).

### P.7 Step 6: what is a customer worth, and does the offer pay for itself?

Let us put the pieces together. The **value of a customer** over a given horizon is the sum of what they will spend as long as they stay, **discounted** (a dollar in five years is worth less than a dollar today). Let $A$ be the yearly **margin** (the part of the spend that is left after the cost of the products: this is what pays for the offer, not the revenue) and $S(t)$ the probability of staying at least $t$ years. Then, with a discount rate $\delta$:

$$\text{value}=A\int_0^{\tau}S(t)\,e^{-\delta t}\,dt$$

The integral is the **discounted restricted mean lifetime**: the number of weighted years that a customer spends with us within the horizon $\tau$. We take $\tau=5$ years and $\delta=8\%$ (working assumptions, to be discussed with the owner), and a gross margin rate of 40% (a working assumption, to be checked with the accountant), applied to the mean annual spend predicted by the Tweedie model.

```python
def discounted_lifetime(times, curve, horizon_months=60, rate=0.08):
    """Integrates S(t) e^(-rate t) over [0, horizon] (t in years), with the trapezoidal rule on a fine grid."""
    grid = np.linspace(0, horizon_months, 6001)
    S = np.array([survival_at(t, times, curve) for t in grid])
    f = S * np.exp(-rate * grid / 12)
    return float(np.sum((f[:-1] + f[1:]) / 2 * np.diff(grid)) / 12)

annual_spend = tweedie.predict(customers).mean()
margin_rate = 0.40
annual_margin = margin_rate * annual_spend
offer_cost = 10.0
results = {}
for name, g in customers.groupby("welcome_offer"):
    t, s = kaplan_meier(g["tenure_months"], g["churn"])
    d = discounted_lifetime(t, s)
    results[name] = d
    print(f"offer = {name}: discounted lifetime over 5 years = {d:.2f} years;  customer value = ${annual_margin * d:.0f}")
gain = annual_margin * (results[1] - results[0])
print(f"\ngross gain from the offer: ${gain:.0f} per customer; cost: ${offer_cost:.0f}; net gain: ${gain - offer_cost:.0f} per customer")
```
<!--output-->
```text
offer = 0: discounted lifetime over 5 years = 2.23 years;  customer value = $220
offer = 1: discounted lifetime over 5 years = 2.65 years;  customer value = $262

gross gain from the offer: $42 per customer; cost: $10; net gain: $32 per customer
```

Is the net gain really positive, or could the luck of the sample explain it? The **bootstrap** gives an answer: we resample the customers, we recompute the survival curves and the gain (the annual margin itself stays fixed), and we look at the spread of the net gain.

```python
def net_gain(df):
    d = {}
    for name, g in df.groupby("welcome_offer"):
        t, s = kaplan_meier(g["tenure_months"], g["churn"])
        d[name] = discounted_lifetime(t, s)
    return annual_margin * (d[1] - d[0]) - offer_cost

rng = np.random.default_rng(99)
sim = np.array([net_gain(customers.sample(len(customers), replace=True, random_state=int(s))) for s in rng.integers(0, 2**31 - 1, 200)])
gain_low, gain_high = np.percentile(sim, [2.5, 97.5])
print(f"net gain per customer: ${net_gain(customers):.0f}   bootstrap 95% CI (200 resamples): [{gain_low:.0f}, {gain_high:.0f}]")
print(f"share of the resamples in which the offer pays for itself: {np.mean(sim > 0):.2f}")
```
<!--output-->
```text
net gain per customer: $32   bootstrap 95% CI (200 resamples): [18, 44]
share of the resamples in which the offer pays for itself: 1.00
```

### P.8 The report for the owner, and what had been programmed

As in the project of Volume I, the report is **generated** from the results already computed, without a single number copied by hand.

```python
def fmt(x, d=0):
    return f"{x:,.{d}f}"

t_2025 = sales.loc["2025", "revenue"].sum()
report = f"""2026 PLAN: THE SHOP
{"=" * 60}

1. Sales in 2026
   - Forecast revenue: ${fmt(total_2026)} (2025: ${fmt(t_2025)}, that is {100 * (total_2026 / t_2025 - 1):+.1f}%).
   - Strongest month: December (${fmt(outlook['forecast'].iloc[-1])}); weakest: {outlook['forecast'].idxmin()}.
   - Expected accuracy: an average error of about {mape(sales['revenue'][test], np.exp(fits[best].get_forecast(24, exog=X[test]).predicted_mean)):.0f}% month by month in the backtest.

2. The welcome offer
   - It raises the probability of buying again by {100 * ame:.0f} points (95% interval: {100 * ame_low:.0f} to {100 * ame_high:.0f} points).
   - It reduces the risk of leaving by about {100 * (1 - np.exp(cox.params[0])):.0f}%.
   - It does not change a customer's annual spend.

3. Value of a customer (5-year horizon, discounted at 8%)
   - Mean annual spend: ${fmt(annual_spend)} (assumed margin of 40%).
   - Customers of the Shop channel are more profitable than those of the Social channel.
   - Net gain from the offer: ${fmt(net_gain(customers))} per customer (95% interval: ${fmt(gain_low)} to ${fmt(gain_high)}).

Assumptions and limits: annual spend assumed constant as long as the customer stays; gross margin of 40%;
offer cost of $10; no new shutdown in 2026; data from a single shop.
"""
print(report)
```
<!--output-->
```text
2026 PLAN: THE SHOP
============================================================

1. Sales in 2026
   - Forecast revenue: $32,029 (2025: $27,630, that is +15.9%).
   - Strongest month: December ($4,599); weakest: 2026-01.
   - Expected accuracy: an average error of about 7% month by month in the backtest.

2. The welcome offer
   - It raises the probability of buying again by 12 points (95% interval: 8 to 16 points).
   - It reduces the risk of leaving by about 33%.
   - It does not change a customer's annual spend.

3. Value of a customer (5-year horizon, discounted at 8%)
   - Mean annual spend: $247 (assumed margin of 40%).
   - Customers of the Shop channel are more profitable than those of the Social channel.
   - Net gain from the offer: $32 per customer (95% interval: $18 to $44).

Assumptions and limits: annual spend assumed constant as long as the customer stays; gross margin of 40%;
offer cost of $10; no new shutdown in 2026; data from a single shop.
```

> 🛠️ **Reread this report as if you were the owner**: no technical word should bother her. The technical appendix is the rest of this project.

#### What had been programmed

Since the data are simulated, we can now compare what our models **recovered** with what the generator contained (script `build/shop_data2.py`):

| Quantity | Programmed value | Estimated here |
|---|---|---|
| Effect of the offer on the logit of repurchase | +0.55 | see P.4 (≈ +0.49, compatible interval) |
| Effect of the Social channel on the logit of repurchase (ref. Shop) | −0.30 | see P.4 (≈ −0.46, compatible interval) |
| Effect of the offer on spend (log) | 0 | see P.5 (≈ −0.01) |
| Weibull shape of the tenure | 1.35 | not estimated here (chapter 5, section 5.4) |
| Trend of the series (log, per month) | +0.0075 | consistent with the growth from 2016 to 2025 |

> 💡 **Why are the estimates not exactly the programmed values?** Two reasons, which hold well beyond this project. First, **sampling variation**: the confidence intervals of P.4 contain the programmed values (for example, the one for the effect of Social contains −0.30), which is exactly what the theory promises. Then, **unobserved variability**: the generator makes repurchase depend on two latent "tastes" (products and service, those that the factor analysis of chapter 3 reveals) that our model does not contain. Omitting variables that influence the response **attenuates** the coefficients of a logistic regression, even if these variables have nothing to do with the offer: the estimated effect of the offer (+0.49) is slightly below the programmed +0.55. This phenomenon, the *non-collapsibility* of the odds ratio (chapter 2, section 2.2), does not exist in linear regression. In real life, you never have the programmed value to compare with: you have to know the trap.

### P.9 A detour through real data

The models above were tested on simulated data. One last check: do these methods work on **real data**? Two datasets ship with the libraries, so they are available offline: the concentration of CO₂ in the atmosphere measured at Mauna Loa (Hawaii), and a study of reoffending among released prisoners (the "Rossi" dataset, a classic of survival analysis).

```python
co2 = sm.datasets.co2.load_pandas().data["co2"].resample("MS").mean().interpolate()
yc = np.log(co2)
m = sm.tsa.SARIMAX(yc[:"1999-12"], order=(1, 1, 1), seasonal_order=(0, 1, 1, 12)).fit(disp=False)
f = np.exp(m.get_forecast(len(yc["2000-01":])).predicted_mean)
actual = co2["2000-01":]
print(f"CO2: {len(co2)} months ({co2.index[0]:%Y-%m} to {co2.index[-1]:%Y-%m}), out-of-sample forecast of {len(actual)} months")
print(f"mean percentage error: {mape(actual.values, f.values):.2f}%")
print(f"seasonal naive: {mape(actual.values, np.tile(co2['1999'].values, 2)):.2f}%")
```
<!--output-->
```text
CO2: 526 months (1958-03 to 2001-12), out-of-sample forecast of 24 months
mean percentage error: 0.13%
seasonal naive: 0.51%
```

Same method, same code as in P.3: a seasonal SARIMA (1,1,1)(0,1,1)₁₂ on the log series, trained on the data up to 1999 and evaluated on what follows.

The Rossi dataset: 432 released prisoners were followed for one year; the event is a new arrest (`arrest`), the durations are in weeks (`week`), censored at 52 weeks for those who were not arrested again.

```python
from lifelines.datasets import load_rossi
rossi = load_rossi()
X_r = rossi[["fin", "age", "race", "wexp", "mar", "paro", "prio"]].astype(float)
cox_r = PHReg(rossi["week"], X_r, status=rossi["arrest"]).fit()
res_r = pd.DataFrame({"hazard_ratio": np.exp(cox_r.params), "p": cox_r.pvalues}, index=X_r.columns).round(3)
print(f"{len(rossi)} released prisoners, {int(rossi['arrest'].sum())} new arrests observed ({100 * (1 - rossi['arrest'].mean()):.0f}% censored)")
print(res_r.to_string())
```
<!--output-->
```text
432 released prisoners, 114 new arrests observed (74% censored)
      hazard_ratio      p
fin          0.685  0.048
age          0.944  0.009
race         1.369  0.308
wexp         0.860  0.476
mar          0.649  0.257
paro         0.919  0.664
prio         1.095  0.001
```

The hazard ratios are read as in P.6: financial aid (`fin`) is associated with a hazard of a new arrest about 31% lower (hazard ratio of 0.685, p = 0.048, at the edge of significance), each extra year of age with a hazard 5.6% lower, and each prior conviction (`prio`) with a hazard about 9.5% higher.

> ⚠️ **Read with caution.** In this study, only the financial aid (`fin`) was assigned **at random**; the other variables (age, prior record, marriage…) are merely observed. So only the effect of the aid can be read causally; the other coefficients describe associations. This example is here to show that the code seen in this volume works as it is on real data, not to draw conclusions about criminal justice policy.

### P.10 Limits, and what comes next

- **One shop, one simulated dataset.** Real life has forgotten variables, data entry errors, and phenomena that we did not program.
- **Strong assumptions in the customer value**: spend constant over time, margin rate (40%) and discount rate (8%) fixed, cost of the offer (\$10) known. Whether the offer pays for itself depends on these choices: a serious study would vary these assumptions (sensitivity analysis).
- **The forecast is conditional.** It assumes that the future resembles the past, including for the exogenous variables that we had to set (`promo`, `covid`).
- **Predicting is not explaining.** The modest AUC of P.4 is a reminder: a model can estimate an average effect correctly without predicting each case well.

> ✅ **Key takeaways.** A complete modeling study goes through these steps: *check → look → model → validate the model out of sample → quantify the uncertainty → turn it into a decision → acknowledge the limits*. Volume III, devoted to machine learning, takes up this cycle with other, more flexible models, for **prediction**, and with the same demand: to know by how much we are wrong.

## Self-assessment

**How to use it.** Answer out loud or in writing **before** reading the solution, in one or two sentences. The sections of the book to reread are given in the answers. Thirty correct answers out of the first thirty-six are the sign of a volume well learned.

### Linear regression (chapter 1)

1. What are the normal equations, and what does the least squares solution represent geometrically?
2. In a regression of $\ln(\text{order value})$ on the channel, the coefficient of "Shop" (relative to "Social") is $0.22$. By what percentage is the order value higher in the shop?
3. What is the difference between a confidence interval for the **mean response** and a **prediction** interval? Which one is wider, and why?
4. Two explanatory variables have a correlation of $0.95$. What is the variance inflation factor (VIF) of each one, and what does it mean?
5. Why should you not choose the model with the largest $R^2$?
6. Which of Ridge and Lasso can set coefficients exactly to zero, and why?

### Generalized linear models (chapter 2)

7. What are the three ingredients of a GLM?
8. A logistic regression gives a coefficient of $0.49$ for the welcome offer. The repurchase rate without the offer is $44.8\%$. What is the rate with the offer, according to the model?
9. What is overdispersion in a count, and what should you do about it?
10. Why is a Gamma regression with a log link suited to positive amounts?
11. What does the deviance measure, and how do we compare two nested models?
12. Your annual spend data contain 13% of exact zeros and a skewed positive part. Name two suitable models.

### Multivariate analysis (chapter 3)

13. The eigenvalues of the correlation matrix of four variables are $2.4$, $1$, $0.4$ and $0.2$. What share of the variance does the first component summarize?
14. When should you standardize the variables before a PCA?
15. What is the difference in nature between PCA and factor analysis?
16. How do you choose the number of components or factors?
17. What does the k-means algorithm minimize, and why do we run it several times?
18. Why is a high silhouette not enough to prove that there are clusters?

### Time series (chapter 4)

19. What is a weakly stationary series?
20. What does the ACF of an AR(1) with $\varphi=0.8$ look like? What is its value at lag 3?
21. In an augmented Dickey-Fuller test, what is the null hypothesis, and what do we conclude from a p-value of $0.40$?
22. Why can we not use the AIC to compare a differenced model with one that is not?
23. What is a *rolling-origin* backtest, and why do we always compare with a naive benchmark?
24. The Ljung-Box statistic of the residuals of a SARIMA model gives $p=0.002$. What should you do?

### Survival analysis (chapter 5)

25. Why is the mean duration computed only on the customers who left biased?
26. A customer leaves at a constant rate of $0.05$ per month. What is the median length of the relationship?
27. Five customers have the observed durations $2,\ 3^+,\ 5,\ 7,\ 8^+$ months ($^+$: censored). Compute the Kaplan-Meier estimator by hand at 2, 5 and 7 months.
28. A hazard ratio of $0.67$ for the welcome offer: what does it mean, and what assumption does the Cox model make?
29. What is the null hypothesis of the log-rank test?
30. Why does "$1-$ Kaplan-Meier" overestimate the incidence of a cause when there are competing risks?

### Bayesian statistics and simulation (chapter 6)

31. A Beta(1, 1) prior, then 12 repurchases among 20 customers: what is the posterior distribution, and its mean?
32. What is the difference between a 95% credible interval and a 95% confidence interval?
33. A simulation has a standard deviation of $0.5$: how many Monte Carlo draws are needed for the standard error of the mean to be $0.001$?
34. In Metropolis-Hastings, with a symmetric proposal, what is the probability of accepting a candidate $x'$ from $x$? Why is the normalizing constant of the target distribution not needed?
35. Four MCMC chains give an $\hat R$ of $1.4$. What should you do?
36. What is a posterior predictive check?

### Optional chapters (7, 8, 9)

37. Should you adjust for a common cause? For a common effect (a collider)? Why?
38. Why does randomization allow a causal reading of the difference in means?
39. An instrumental variable (a reminder sent at random) raises the mean spend by \$3 and the probability of opening the email by $0.6$. What is the Wald estimator?
40. Three groups of 10 observations: $SS_{\text{between}}=24$ and $SS_{\text{within}}=60$. What is the $F$ statistic of the ANOVA?
41. How many runs does a full factorial design with three factors at two levels need, and what do we compute for the main effect of a factor?
42. A Moran's I of $+0.4$ with $n=50$: what does it indicate, and what is its expected value under spatial independence?

## Solutions to the questions

### Checking the numerical answers

For the numerical questions, let us **compute** rather than trust our memory.

**Chapters 1 and 2:**

```python
import numpy as np
from scipy import stats

# Q2: coefficient of a model on the log scale
print(f"Q2  exp(0.22) - 1 = {100 * (np.exp(0.22) - 1):.1f}%")

# Q4: VIF for two variables with a correlation of 0.95
r = 0.95
print(f"Q4  VIF = 1 / (1 - r^2) = {1 / (1 - r**2):.2f}")

# Q8: odds ratio -> probability
p0, coef = 0.448, 0.49
odds = p0 / (1 - p0) * np.exp(coef)
print(f"Q8  odds ratio = {np.exp(coef):.3f}; probability with the offer = {odds / (1 + odds):.3f}")
```
<!--output-->
```text
Q2  exp(0.22) - 1 = 24.6%
Q4  VIF = 1 / (1 - r^2) = 10.26
Q8  odds ratio = 1.632; probability with the offer = 0.570
```

**Chapters 3 and 4:**

```python
# Q13: share of variance of the first component (correlation matrix: sum of the eigenvalues = number of variables)
ev = np.array([2.4, 1.0, 0.4, 0.2])
print(f"Q13 {ev[0] / ev.sum():.0%} of the variance")

# Q20: ACF of the AR(1)
print("Q20 ACF at lags 1, 2, 3:", [round(0.8**k, 3) for k in (1, 2, 3)])
```
<!--output-->
```text
Q13 60% of the variance
Q20 ACF at lags 1, 2, 3: [0.8, 0.64, 0.512]
```

**Chapter 5:**

```python
# Q26: median of an exponential duration
print(f"Q26 ln(2) / 0.05 = {np.log(2) / 0.05:.2f} months")

# Q27: Kaplan-Meier by hand
durations = np.array([2, 3, 5, 7, 8]); events = np.array([1, 0, 1, 1, 0])
S = 1.0
for t in sorted(durations[events == 1]):
    at_risk = np.sum(durations >= t)
    S *= 1 - 1 / at_risk
    print(f"Q27 t = {t}: {at_risk} at risk, S = {S:.4f}")
```
<!--output-->
```text
Q26 ln(2) / 0.05 = 13.86 months
Q27 t = 2: 5 at risk, S = 0.8000
Q27 t = 5: 3 at risk, S = 0.5333
Q27 t = 7: 2 at risk, S = 0.2667
```

**Chapters 6 to 9:**

```python
# Q31: beta-binomial
a, b = 1 + 12, 1 + 8
print(f"Q31 posterior Beta({a}, {b}), mean = {a / (a + b):.3f}, 95% credible interval = [{stats.beta.ppf(0.025, a, b):.3f}, {stats.beta.ppf(0.975, a, b):.3f}]")

# Q33: size of the simulation
print(f"Q33 n = (0.5 / 0.001)^2 = {(0.5 / 0.001) ** 2:,.0f}")

# Q39: Wald
print(f"Q39 3 / 0.6 = ${3 / 0.6:.1f}")

# Q40: F of the ANOVA
k, n = 3, 30
F = (24 / (k - 1)) / (60 / (n - k))
print(f"Q40 F = {F:.2f}, p = {stats.f.sf(F, k - 1, n - k):.4f}")

# Q42: expected value of Moran's I
print(f"Q42 E[I] = -1/(n-1) = {-1 / 49:.4f}")
```
<!--output-->
```text
Q31 posterior Beta(13, 9), mean = 0.591, 95% credible interval = [0.384, 0.782]
Q33 n = (0.5 / 0.001)^2 = 250,000
Q39 3 / 0.6 = $5.0
Q40 F = 5.40, p = 0.0106
Q42 E[I] = -1/(n-1) = -0.0204
```

### Answers

**1.** The **normal equations** $\mathbf X^\top\mathbf X\,\boldsymbol\beta=\mathbf X^\top\mathbf y$ say that the residual is **orthogonal** to all the columns of $\mathbf X$. Geometrically, $\mathbf X\hat{\boldsymbol\beta}$ is the **orthogonal projection** of $\mathbf y$ onto the subspace spanned by the columns of $\mathbf X$. (1.1)

**2.** $e^{0.22}-1\approx 24.6\%$: in the shop, the order value is about **a quarter higher**, all else being equal. In a model on the log scale, a coefficient $\beta$ is read as a **multiplicative** effect $e^\beta$, not as a difference in dollars. (1.1)

**3.** The interval for the **mean response** brackets the mean value of $y$ for given values of $x$; the **prediction** interval brackets a single **new observation**. The second is wider: it adds the variance of the individual noise $\sigma^2$ to the uncertainty about the mean. (1.2)

**4.** $\text{VIF}=1/(1-r^2)\approx10.26$: the variance of the coefficient is multiplied by more than ten because of the collinearity. Each coefficient is hard to interpret on its own, even if the predictions remain correct. (1.3)

**5.** $R^2$ **never goes down** when we add variables, even pure noise: it rewards overfitting. We choose with the AIC, the BIC, the adjusted $R^2$ or, better, a **cross-validation** on data not used for the fit. (1.4)

**6.** The **Lasso** ($\ell_1$ penalty), because the geometry of the constraint $\sum|\beta_j|\le t$ has **corners** on the axes: the solution often lands on them. Ridge ($\ell_2$ penalty, spherical constraint) shrinks all the coefficients without ever setting them exactly to zero. (1.5)

**7.** A **distribution** from the exponential family for the response, a **linear predictor** $\eta=\mathbf x^\top\boldsymbol\beta$, and a **link function** $g$ that connects the mean to the predictor: $g(\mu)=\eta$. (2.1)

**8.** About **57%**: the odds without the offer are $0.448/0.552\approx0.81$, multiplied by $e^{0.49}\approx1.63$, then converted back into a probability. The odds ratio of $1.63$ is **not** a ratio of probabilities: odds multiplied by $1.63$ do not multiply the probability by $1.63$. (2.2)

**9.** There is **overdispersion** when the observed variance exceeds the mean, whereas the Poisson distribution imposes variance = mean. The standard errors are then too optimistic. We move to a **negative binomial** distribution, or to a Poisson with robust standard errors (quasi-likelihood). (2.3)

**10.** Amounts are **strictly positive** and their variability **grows with the level** (standard deviation proportional to the mean), which is what the Gamma distribution does ($\operatorname{Var}=\phi\mu^2$). The log link guarantees positive means and gives **multiplicative** effects. (2.3)

**11.** The **deviance** is $2\phi(\ell_{\text{saturated}}-\ell_{\text{model}})$: the gap in log-likelihood to the perfect model ($\phi=1$ for Bernoulli and Poisson). For two **nested** models, and if $\phi=1$, the difference in deviance approximately follows a $\chi^2$ distribution whose degrees of freedom equal the number of extra parameters (likelihood ratio test). (2.4)

**12.** A **Tweedie** model (with $1<p<2$), which combines a mass at zero and a continuous positive part; or a **two-part model** (logistic for "zero spend or not", then Gamma on the positive spends). (2.6)

**13.** $2.4/4=60\%$ (the eigenvalues of a correlation matrix add up to the number of variables). (3.1)

**14.** When the variables have **different units or scales** (dollars, ages, ratings): without standardization, the variable with the largest variance dominates the PCA. With variables of the same nature and on the same scale, we can work on the covariance matrix. (3.1)

**15.** PCA **summarizes**: it looks for the combinations of variables with maximum variance, without a model. Factor analysis **models**: it assumes that the correlations come from hidden factors, with a share of noise specific to each variable ($\Sigma=\Lambda\Lambda^\top+\Psi$). (3.2)

**16.** The scree plot of the eigenvalues (the elbow), Kaiser's criterion (eigenvalues $>1$, to be handled with caution), and above all **parallel analysis** (comparison with data that have no structure), together with interpretability. In factor analysis, we also have a **goodness-of-fit test**. (3.1 and 3.2)

**17.** The **within-cluster sum of squares** (within-cluster inertia). The algorithm converges to a **local minimum** that depends on the initialization: we run it several times (with k-means++) and keep the best result. (3.3)

**18.** Because a cloud of points **without structure** but skewed can also get a high silhouette: a clustering method always returns clusters. We must compare with a reference that has no clusters and test the **stability** (resampling, adjusted Rand index). (3.3)

**19.** A series whose **expected value** is constant, whose **variance** is constant, and whose **autocovariance** depends only on the gap between the dates, not on the dates themselves. (4.1)

**20.** A **geometric** decay: $\rho(k)=\varphi^k$, that is $0.8$, $0.64$ and $0.512$ at lags 1, 2 and 3. (4.1 and 4.2)

**21.** The null hypothesis is the **presence of a unit root** (non-stationarity). A p-value of $0.40$ does not allow us to reject it: the series is compatible with a random walk; we difference it. ("Not rejecting" is not "proving".) (4.1)

**22.** Because the likelihood is about **different data**: the differenced series has fewer observations and another scale. The AIC can only be compared between models fitted **to the same series**. To decide between orders of differencing, we compare **out-of-sample forecasts**. (4.2 and 4.3)

**23.** We forecast from several **successive origins**: we fit on the past up to $t$, forecast $t+1,\dots,t+h$, move $t$ forward and start again, to measure errors on data never seen before. The **naive benchmark** (the last value, or the same season last year) sets the bar: a sophisticated model that does not beat it is useless. (4.3)

**24.** A p-value of $0.002$ signals **residual autocorrelation**: the model has left some signal behind. We add AR/MA or seasonal terms, handle a break or a shock that was not modeled, then run the diagnostics again. (4.2)

**25.** Because we only look at the customers who **left early**: the loyal customers, who are still here at the time of the analysis, are excluded, although they are the ones with the longest durations. The mean is therefore underestimated. (5.1)

**26.** For a constant hazard $\lambda$, $S(t)=e^{-\lambda t}$, and the median is $\ln 2/\lambda\approx13.86$ months. (5.1)

**27.** At 2 months, 5 customers at risk, 1 departure: $S=0.8$. At 5 months, 3 customers are still at risk (5, 7 and $8^+$), 1 departure: $S=0.8\times\tfrac23\approx0.5333$. At 7 months, 2 are still at risk, 1 departure: $S=0.5333\times\tfrac12\approx0.2667$. The customer censored at 3 months is no longer at risk afterwards, but **they did count** in the denominator until they left the study. (5.2)

**28.** The hazard of leaving of customers with the offer is **67% of that** of customers without the offer, at every moment, that is **33% lower**. The Cox model assumes **proportional hazards**: this ratio is the same at all times. We check it (log-log plot, Grambsch-Therneau test). (5.3)

**29.** That the **survival functions of the groups are equal** at all times. (5.2)

**30.** Because "$1-$ Kaplan-Meier" treats departures from the **other causes** as censoring, as if these customers could still leave from the cause under study. But they no longer can: the incidence is therefore overestimated. We use the **Aalen-Johansen** estimator of the cumulative incidence. (5.5)

**31.** $\text{Beta}(13,\,9)$: we add the successes to $a$ and the failures to $b$. The mean is $13/22\approx0.591$; the 95% credible interval is given by the code above. (6.1)

**32.** The **credible** interval says: "*given the data and the prior*, the parameter has a 95% chance of being in this interval". The **confidence** interval says: "the *method* brackets the true value in 95% of possible samples". The first is a probability about the parameter, the second a property of the procedure. (6.1)

**33.** $(0.5/0.001)^2=250{,}000$ draws: the error decreases as $1/\sqrt n$, so dividing it by ten takes a hundred times more draws. (6.2)

**34.** We accept with probability $\min\!\left(1,\ \pi(x')/\pi(x)\right)$. In the ratio $\pi(x')/\pi(x)$, **the normalizing constant cancels out**: it is unknown in general (it is the integral of the product likelihood × prior), but it appears in both the numerator and the denominator. (6.3)

**35.** An $\hat R$ of $1.4$ (well above $1.01$) shows that the chains **have not converged to the same distribution**. Do not use the results: run longer chains, review the parametrization, the step of the proposal, the starting values, or the model itself (multimodality). (6.4)

**36.** We **simulate datasets** from the fitted model (drawing the parameters from their posterior distribution), and look at whether the observed data resemble these replicates on a well-chosen statistic (variance, number of zeros, maximum). If the real data fall outside the distribution of the replicates, the model fails to reproduce an important feature. (6.4)

**37.** For a **common cause** (a confounder): yes, we adjust, to block the confounding path. For a **common effect** (a collider): **no**, because conditioning on a common effect **opens** an artificial path between its two causes and creates an association that does not exist. (7.1)

**38.** Because, with assignment at random, the groups are **comparable on average in every respect**, including what we do not observe. The difference in means then measures only the effect of the treatment: the **selection bias** is zero in expectation. (7.1)

**39.** $3/0.6=5$ dollars: the effect of the reminder on spend (reduced form) divided by its effect on opening the email (first stage). It is the average effect **for the "compliers"**, that is, those whose behavior changes because of the reminder. (7.4)

**40.** $F=\dfrac{24/2}{60/27}=5.40$, with 2 and 27 degrees of freedom; the p-value is given by the code. (8.2)

**41.** $2^3=8$ runs. The main effect of a factor is the **difference between the mean response at the high level and the mean response at the low level**, each computed over the 4 runs at that level. (8.3)

**42.** A **positive** value indicates **positive spatial autocorrelation**: neighboring zones resemble each other more than chance would have it. Its expected value under independence is $-1/(n-1)=-1/49\approx-0.0204$. We then test the gap with **permutations**. (9.2)

### Your self-assessment grid

For each line: **I can explain it** / **I can do it** / **to review**.

| Skill | Where to work on it again |
|---|---|
| Write a linear model, estimate it and prove its properties | 1.1 |
| Interpret the coefficients (indicator variables, logarithms) | 1.1 |
| Test, compute confidence and prediction intervals | 1.2 |
| Diagnose a model (residuals, leverage, collinearity) | 1.3 |
| Choose a model without cheating | 1.4 |
| Regularize, resist outliers, model groups | 1.5, 1.6, 1.7 |
| Choose the distribution and the link of a GLM, estimate and check | 2.1 to 2.4 |
| Make an effect more flexible, model excess zeros | 2.5, 2.6 |
| Reduce the dimension (PCA, factor analysis) | 3.1, 3.2 |
| Cluster without labels and check that there are clusters | 3.3 |
| Diagnose stationarity, read an ACF | 4.1 |
| Fit a SARIMA model and evaluate forecasts | 4.2, 4.3 |
| Handle censored durations (Kaplan-Meier, Cox) | 5.1, 5.2, 5.3 |
| Fit parametric duration models | 5.4 |
| Reason the Bayesian way, choose a prior | 6.1 |
| Simulate (Monte Carlo, MCMC) and diagnose | 6.2, 6.3, 6.4 |
| Frame a causal question and choose a method | 7.1 to 7.4 |
| Design an experiment, analyze a design | 8.1 to 8.4 |
| Measure spatial autocorrelation, kriging | 9.2, 9.3 |
| Carry out a modeling study from start to finish | Volume project |
