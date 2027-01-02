## 5.3 ➕ Going further: seasonality and forecasting for planning

> 🧭 **Supplementary section.** It extends 5.1 and 5.2 toward the use the owner makes of a forecast: planning. It presents regression with indicator variables (which can take promotions and calendars into account), the seasonal ARIMA model (in one page), forecasting by channel, the effect of the horizon, scenarios, and the translation of a forecast into stock and staff. Nothing that follows is needed for the rest of the volume.

The methods of 5.2 extend the past without understanding **why** sales vary. Yet the owner knows things about the future: the promotion calendar, the planned weeks of advertising, the public holidays. A forecast made for **planning** must use them, and put an order of magnitude on them.

### 5.3.1 Regression with indicator variables

The idea is that of chapter 3 (linear regression), applied to time: we explain each day's level of sales by a **calendar** (the month, the weekday), by **decisions** (promotion, advertising spend), and by a **trend**. The categorical variables (month, weekday) become **indicator variables**: for each category, a column equal to 1 if the day belongs to it, 0 otherwise. We take the **logarithm** of the explained variable, so that the coefficients can be read as **percentage** effects (a coefficient of 0.17 corresponds to a rise of about 19%: $e^{0.17}-1$).

We explain the **number of orders** rather than revenue: the number of orders is not affected by discounts and price rises, which would blur the effects we want to isolate. For advertising, we use the spend of the **last seven days** (in thousands of dollars), because the effect of one day of advertising spreads over the following days.

```python
dj = j.reset_index()
dj["month"], dj["dow"] = dj["date"].dt.month, dj["date"].dt.dayofweek
dj["t"] = (dj["date"] - dj["date"].min()).dt.days / 365.25
dj["ads7"] = dj["ad_spend"].rolling(7, min_periods=1).sum() / 1000     # spend of the last 7 days, $ thousand
tr5, te5 = dj[dj["date"] < "2025-01-01"], dj[dj["date"] >= "2025-01-01"]
formula = "np.log(order_count) ~ C(month) + C(dow) + promo_active + ads7 + t"
mod = smf.ols(formula, tr5).fit(cov_type="HAC", cov_kwds={"maxlags": 7})
pct = lambda c: (np.exp(mod.params[c]) - 1) * 100
print({c: round(float(pct(c)), 1) for c in ("promo_active", "ads7", "t")})
```
<!--output-->
```text
{'promo_active': 21.7, 'ads7': -0.8, 't': 4.7}
```

```python hide
ci = (np.exp(mod.conf_int()) - 1) * 100
eff = pd.DataFrame({"estimate": [pct("promo_active"), pct("ads7"), pct("t")], "low": [ci.loc[c, 0] for c in ("promo_active", "ads7", "t")], "high": [ci.loc[c, 1] for c in ("promo_active", "ads7", "t")], "truth": [18.0, 1.5, 6.0]},
                   index=["Promotion day", "+$1,000 of advertising over 7 days", "Trend (per year)"])
for c, k in (("promo_active", "promo"), ("ads7", "ads"), ("t", "trend")):
    NUM(f"eff_{k}", fmt(pct(c))); NUM(f"eff_{k}_lo", fmt(ci.loc[c, 0])); NUM(f"eff_{k}_hi", fmt(ci.loc[c, 1]))
NUM("noise_orders", fmt((np.exp(np.sqrt(mod.mse_resid)) - 1) * 100, 0)); NUM("n_train_d", len(tr5)); NUM("r2_ols", fmt(mod.rsquared, 2))
FG.effects(eff)
```
<!--output-->
```text
NUM eff_promo 21.7
NUM eff_promo_lo 14.8
NUM eff_promo_hi 29.0
NUM eff_ads -0.8
NUM eff_ads_lo -6.4
NUM eff_ads_hi 5.2
NUM eff_trend 4.7
NUM eff_trend_lo 2.2
NUM eff_trend_hi 7.3
NUM noise_orders 21
NUM n_train_d 731
NUM r2_ols 0.76
figure: ch05-regression-effects.png
```

![Effects estimated by the regression (blue points, with their 95% interval) and built-in values (red diamonds).](figures/ch05-regression-effects.png)

A **promotion day** increases orders by **21.7%** (interval 14.8% to 29.0%). The **built-in truth** is +18%: it falls inside the interval, and the analysis has recovered the order of magnitude. The **trend** is estimated at 4.7% a year (interval 2.2% to 7.3%) for a built-in 6%: same finding. For **advertising**, the estimate is -0.8% per thousand dollars spent over seven days, with an interval of -6.4% to 5.2%: **zero is well inside the interval**. The built-in truth is an effect of +1.5%, which does exist; the analysis cannot tell it apart from chance with two years of daily data, because an effect of 1.5% is drowned in the variations of the number of orders from one day to the next (about ±21%). This is not proof that advertising is ineffective: it is a lack of **power** (section 2.5), and only a deliberate experiment (testing advertising in some weeks only) could settle the matter.

The regression can also be used to **forecast**, provided the variables are known in advance: the calendar is known, the promotion program is decided, the advertising is planned. Let us forecast the orders of 2025 with the model fitted on 2023-2024, then convert them into revenue with the **average order value** of the training period.

```python
pred = np.exp(mod.predict(te5)) * np.exp(mod.mse_resid / 2)      # correction for undoing the logarithm
actual = te5.set_index("date")["order_count"]
by_month = pd.DataFrame({"actual": actual, "forecast": pred.values}).resample("MS").sum()
bias = (by_month["forecast"].sum() / by_month["actual"].sum() - 1) * 100
print("monthly MAPE on orders:", round(O.mape(by_month["actual"], by_month["forecast"]), 1), "% | bias:", round(bias, 1), "%")
```
<!--output-->
```text
monthly MAPE on orders: 4.4 % | bias: -2.9 %
```

```python hide
mape_ord = O.mape(by_month["actual"], by_month["forecast"])
aov = tr5["revenue"].sum() / tr5["order_count"].sum(); aov25 = te5["revenue"].sum() / te5["order_count"].sum()
rev_fc = by_month["forecast"] * aov; rev_act = te5.set_index("date")["revenue"].resample("MS").sum()
NUM("mape_ord", fmt(mape_ord)); NUM("bias_ord", fmt(bias)); NUM("aov_tr", fmt(aov, 1)); NUM("aov_25", fmt(aov25, 1))
NUM("mape_rev_reg", fmt(O.mape(rev_act, rev_fc))); NUM("bias_rev_reg", fmt((rev_fc.sum() / rev_act.sum() - 1) * 100))
NUM("mae_ord_d", fmt(O.mae(te5["order_count"], pred), 1)); NUM("mean_ord_d", fmt(te5["order_count"].mean(), 1))
```
<!--output-->
```text
NUM mape_ord 4.4
NUM bias_ord -2.9
NUM aov_tr 99.3
NUM aov_25 102.3
NUM mape_rev_reg 6.6
NUM bias_rev_reg -5.8
NUM mae_ord_d 4.3
NUM mean_ord_d 35.5
```

On **orders**, the monthly error is 4.4% (bias of -2.9%), better than that of all the simple methods of 5.2 on revenue. The two are not quite comparable: here the regression benefits from **knowing the promotion calendar and the advertising spend of 2025**, and it is not affected by the price effect. If we convert to dollars with the average order value of 2023-2024 (\$99.3, while it is \$102.3 in 2025), the error on revenue is 6.6% (bias of -5.8%): the price rise of 2025, which the model has not seen, brings the error back to the level of the simple methods of 5.2 (7.0% for the best).

> 💡 **Intuition.** The regression does not predict better **because it is smarter**, but because it knows one more thing: the calendar. Its advantage disappears when what we think we know in advance is wrong or incomplete, as it is here for prices.

### 5.3.2 The seasonal ARIMA model, in one page

**ARIMA** models are the classical family of statistical forecasting. Their name describes their ingredients: an **autoregressive** part (AR: today's value depends on those of yesterday and the day before), an **integration** part (I: we work on the **changes** rather than on the levels, to remove the trend), and a **moving average** part (MA: we correct with the help of recent errors). The **seasonal** version applies the same ideas to the pattern that repeats (here, every 7 days). We write $(p,d,q)\times(P,D,Q)_s$ for the orders of each part and the period $s$; the model $(1,1,1)\times(0,1,1)_7$ is a classic for daily series.

In practice, `statsmodels` takes care of it: we supply the series (in logarithms, so that the season is multiplicative) and the orders, and we get forecasts with their intervals.

```python
import statsmodels.api as sm
recent = np.log(y[:"2025-09-30"].iloc[-180:])                     # the last 180 days known
fitted = sm.tsa.SARIMAX(recent, order=(1, 1, 1), seasonal_order=(0, 1, 1, 7)).fit(disp=False, maxiter=50)
fc = np.exp(fitted.forecast(28))                                  # the 28 days after September 30, 2025
print("October 1 to 28, 2025: forecast", round(fc.sum()), "dollars; actual", round(y["2025-10-01":"2025-10-28"].sum()), "dollars")
```
<!--output-->
```text
October 1 to 28, 2025: forecast 107991 dollars; actual 108802 dollars
```

```python hide
NUM("sar_fc", fmt(fc.sum(), 0)); NUM("sar_act", fmt(y["2025-10-01":"2025-10-28"].sum(), 0))
cmp_s = O.compare_sarima_hw(y)
NUM("sar_n", len(cmp_s)); NUM("sar_mae", fmt(cmp_s["SARIMA"].mean(), 0)); NUM("hw_mae", fmt(cmp_s["Holt-Winters"].mean(), 0))
NUM("sar_tot", fmt(cmp_s["SARIMA total"].mean())); NUM("hw_tot", fmt(cmp_s["Holt-Winters total"].mean()))
```
<!--output-->
```text
NUM sar_fc 107,991
NUM sar_act 108,802
NUM sar_n 24
NUM sar_mae 718
NUM hw_mae 690
NUM sar_tot 12.4
NUM hw_tot 10.0
```

For October 2025 (28 days), this model forecasts \$107,991 against \$108,802 achieved. One isolated fit proves nothing. So let us compare this model with Holt-Winters, as in 5.2.4, at 24 origins (one every two weeks in 2025), with a horizon of 28 days: the daily MAE is \$718 for the seasonal ARIMA model and \$690 for Holt-Winters; the error on the 28-day total is 12.4% against 10.0%. (Holt-Winters scored \$718 in 5.2.4: there it was fitted on 120 days instead of 180, and judged on 48 origins.) **The more learned model does no better**: at this time step and on this series, it finds the weekly structure that Holt-Winters already captures.

> ⚠️ **Caution with ARIMA.** These models require you to **choose orders** and to check that the series is stationary after differencing, and their parameters can become unstable when data are scarce: when we added explanatory variables to them on a series of 24 months, we obtained autoregressive coefficients stuck at 1 and very biased forecasts. ARIMA is worth its price when you have **many series to forecast** and the time to watch over them. For a shop, exponential smoothing and regression with a calendar are almost always enough.

### 5.3.3 Forecasting the total or forecasting by channel?

The owner wants one number for the whole, but the channels do not move alike: from 2024 to 2025, the Shop grows by 0.5%, Social by 13.4%, and the Website by 22.9%. Two strategies: forecast **the total directly**, or forecast **each channel** and add up (the "bottom-up" approach). A third one splits the forecast of the total according to the observed **shares** of each channel ("top-down").

```python
cc = O.revenue_by_channel()                                           # monthly revenue by channel
bu = sum(O.trend_index_forecast(cc[c], "2024-12-01") for c in cc)     # bottom-up: sum of the channel forecasts
direct = O.trend_index_forecast(cc.sum(axis=1), "2024-12-01")         # direct forecast of the total
actual = cc.sum(axis=1)["2025-01-01":]
print("MAPE of the total: direct", round(O.mape(actual, direct), 1), "% | bottom-up", round(O.mape(actual, bu), 1), "%")
```
<!--output-->
```text
MAPE of the total: direct 7.0 % | bottom-up 6.9 %
```

```python hide
NUM("hier_direct", fmt(O.mape(actual, direct), 2)); NUM("hier_bu", fmt(O.mape(actual, bu), 2))
share = cc[:"2024-12-01"].sum() / cc[:"2024-12-01"].sum().sum()
for c in cc:
    pc = O.trend_index_forecast(cc[c], "2024-12-01"); td = direct * share[c]; rc = cc[c]["2025-01-01":]
    NUM(f"hier_{c}_bu", fmt(O.mape(rc, pc))); NUM(f"hier_{c}_td", fmt(O.mape(rc, td)))
```
<!--output-->
```text
NUM hier_direct 6.99
NUM hier_bu 6.92
NUM hier_Shop_bu 9.3
NUM hier_Shop_td 10.2
NUM hier_Social_bu 14.4
NUM hier_Social_td 12.2
NUM hier_Website_bu 10.5
NUM hier_Website_td 19.5
```

For the **total**, the two approaches are equivalent (6.99% for the direct forecast, 6.92% for the sum of the channels). The point of forecasting by channel lies elsewhere: it gives a forecast **for each channel**, useful for planning the website's stock and the shop's staff. And for that, starting from the total can be **bad**: splitting the total according to the shares of 2023-2024 gives an error of 19.5% for the Website, against 10.5% when the channel is forecast directly, because the Website's share is growing (and a fixed split does not know it). For the Shop, the two approaches are comparable (10.2% and 9.3%). For Social, the small channel, it is the other way around: splitting the total does a little better (12.2% against 14.4%), because its share hardly moves and its own series is very noisy.

> 🧭 **In practice.** Forecast at the level where you **decide**: the total for the budget, the channel for logistics, the category for purchasing. The further down you go, the more chance weighs (5.2.6): below a certain level of detail, an individual forecast is less reliable than a split of the total.

### 5.3.4 The effect of the horizon

Does a longer horizon give a worse forecast? For **levels**, yes; for **sums**, not necessarily. Let us compare two methods on the total of $h$ days, for $h$ from 7 to 84, at all the weekly origins from January to early October 2025: the first extends the **recent level** (the mean of the last 28 days), the second takes the **same day last year**, adjusted by the recent level. (Here that level is measured over the last 56 days instead of the 28 of 5.2.4, and there are fewer origins: the error at 28 days is therefore not exactly the same.)

```python
tab_h = O.error_by_horizon(y)                  # relative error (%) on the total of h days
print(tab_h.round(1).to_string())
```
<!--output-->
```text
    recent level (flat)  last year × recent level
7                  12.9                      12.5
14                 11.2                       8.8
28                 10.5                       6.5
56                 11.9                       4.6
84                 12.9                       4.5
```

```python hide
tab_h = O.error_by_horizon(y)
for h in tab_h.index:
    NUM(f"h_flat_{h}", fmt(tab_h.loc[h, "recent level (flat)"])); NUM(f"h_ly_{h}", fmt(tab_h.loc[h, "last year × recent level"]))
FG.horizon(tab_h)
```
<!--output-->
```text
NUM h_flat_7 12.9
NUM h_ly_7 12.5
NUM h_flat_14 11.2
NUM h_ly_14 8.8
NUM h_flat_28 10.5
NUM h_ly_28 6.5
NUM h_flat_56 11.9
NUM h_ly_56 4.6
NUM h_flat_84 12.9
NUM h_ly_84 4.5
figure: ch05-horizon.png
```

![Relative error on the total of the next h days, by horizon, for a flat forecast and for a seasonal forecast.](figures/ch05-horizon.png)

The **seasonal** method improves with the horizon: the error goes from 12.5% for one week to 6.5% for 28 days and 4.5% for 84 days, because day-to-day chance **evens out** when we add up, while the season is known. The **flat** forecast does not benefit from this effect: it does not improve (12.9% at one week, 12.9% at 84 days) because it ignores the fact that the season **changes** the level. Two practical consequences: forecast **sums** rather than isolated days, and give a long-term forecast its season.

> ⚠️ **Pitfall.** A **relative** error that falls with the horizon does not mean that the long term is easy. It falls because we add up; but the **bias in level** (the change of regime of 2025) does not fade away, and it weighs more on horizons that cannot be corrected along the way.

### 5.3.5 Scenarios rather than one number

The owner asks "how much next December?". An honest answer is a **central number** accompanied by **scenarios** that say what would make it vary. December 2025 brought in \$183,845. For December 2026, the question is **growth**, and we have known since 5.2 that it is the main unknown. Three scenarios:

- **cautious**: the growth of 2024 (+4.4%), that is, without any price effect;
- **central**: the **underlying trend** estimated in 5.1.6 (+6.5% a year), without a new price rise;
- **with a price rise**: the underlying trend, plus a price increase of 3% as in 2025.

```python
dec25 = m["2025-12-01"]
scen = {"cautious": dec25 * (1 + 0.044), "central": dec25 * (1 + 0.065), "price rise": dec25 * 1.065 * 1.03}
print({k: round(v) for k, v in scen.items()})
```
<!--output-->
```text
{'cautious': 191934, 'central': 195795, 'price rise': 201669}
```

```python hide
for k, c in (("cautious", "sc_low"), ("central", "sc_mid"), ("price rise", "sc_high")):
    NUM(c, fmt(scen[k], 0))
NUM("dec25", fmt(dec25, 0))
f36 = O.trend_index_forecast(m, "2025-12-01", 12)
NUM("mod_dec26", fmt(f36["2026-12-01"], 0))
hist = {yr: m[str(yr)].values for yr in (2023, 2024, 2025)}
FG.scenarios(m, hist, scen)
```
<!--output-->
```text
NUM sc_low 191,934
NUM sc_mid 195,795
NUM sc_high 201,669
NUM dec25 183,845
NUM mod_dec26 190,904
figure: ch05-scenarios.png
```

![Monthly revenue of the last three years and three scenarios for December 2026.](figures/ch05-scenarios.png)

The three scenarios give \$191,934, \$195,795, and \$201,669 for December 2026. By comparison, the "trend × indices" method fitted on all 36 months forecasts \$190,904, **just below the cautious scenario**: the straight line fitted on three years is a little more cautious than the central scenario, but it tells the same story. The gap between the cautious scenario and the one with a price rise is about **5%**, and it comes from our **assumptions** (growth, and above all the price), not from the model. It is not the whole uncertainty: even if one of the assumptions turned out to be exactly right, the chance of the month (5.2.6) would add a few percent one way or the other.

Scenarios also help to **weigh a decision**. For November, the regression of 5.3.1 gives the effect of a promotion: +21.7% orders on promotion days. "Black Friday" covers nine days of November; without it, the month's orders would fall by about **6.1%**, once the effect of the nine days is removed (assuming that these are genuinely extra purchases, not purchases brought forward or delayed by a few days).

```python hide
NUM("gap_sc", fmt((scen["price rise"] / scen["cautious"] - 1) * 100, 0))
mult = np.exp(mod.params["promo_active"])
NUM("without_bf", fmt((1 - 30 / (21 + 9 * mult)) * 100, 1))
```
<!--output-->
```text
NUM gap_sc 5
NUM without_bf 6.1
```

> 🧭 **In practice.** Present three numbers and one sentence: "Between X and Z, with Y as the central number; the gap comes mostly from the pricing policy". This is better than one falsely precise number, and it tells the owner **what they can act on**.

### 5.3.6 From the forecast to decisions: stock and staff

A forecast is worth only the decisions it informs. Here are two worked examples for December 2026.

**Staff.** The central scenario forecasts \$195,795 of revenue in December. With an average order value of about \$100, this makes about 1,958 orders, or 63 a day on average. Days are not equal: Saturday weighs 1.390 times an average day (5.1.7), which makes about 88 orders on a December Saturday. If one employee prepares about **20 orders a day** (an illustrative assumption: checking, packing, shipping; to keep things simple, we count all orders, including those of the physical shop), 5 people are needed on peak Saturdays, against 4 on an average day: sizing the team on the average would leave it overwhelmed every Saturday. To cover the uncertainty, we check the result with 3% more orders (about 90 on a Saturday): the number of people does not change. Be careful: the "price rise" scenario does not bring these extra orders; it raises the amount of each order, not their number.

**Stock.** For a popular product, safety stock protects against the gap between forecast demand and actual demand during the replenishment lead time. A classic formula is

$$\text{safety stock}=z\times\sigma_d\times\sqrt{L},$$

where $\sigma_d$ is the standard deviation of **daily** demand, $L$ the lead time in days, and $z$ a coefficient tied to the target service level ($z=1.65$ for 95%, that is, 95 chances in 100 of not running out during this lead time, if demand roughly follows a normal distribution).

```python hide
top = lines.merge(orders[["order_id", "order_date"]], on="order_id"); top = top[top["order_date"] >= "2025-11-01"]
p1 = top.groupby("product_id")["quantity"].sum().idxmax()
dem = top[top["product_id"] == p1].groupby("order_date")["quantity"].sum().reindex(pd.date_range("2025-11-01", "2025-12-31").strftime("%Y-%m-%d"), fill_value=0)
mu_d, sd_d = dem.mean(), dem.std()
L = 14; ss = 1.65 * sd_d * np.sqrt(L); need = mu_d * L + ss
NUM("prod_top", int(p1)); NUM("mu_d", fmt(mu_d, 2)); NUM("sd_d", fmt(sd_d, 2)); NUM("ss", fmt(ss, 0)); NUM("stock_need", fmt(need, 0)); NUM("dem_lead", fmt(mu_d * L, 0))
ord_dec = scen["central"] / 100
NUM("ord_dec", fmt(ord_dec, 0)); NUM("ord_day", fmt(ord_dec / 31, 0))
ord_sat = ord_dec / 31 * di[5]; NUM("ord_sat", fmt(ord_sat, 0)); NUM("staff_sat", int(np.ceil(ord_sat / 20))); NUM("staff_avg", int(np.ceil(ord_dec / 31 / 20)))
```
<!--output-->
```text
NUM prod_top 41
NUM mu_d 3.69
NUM sd_d 2.61
NUM ss 16
NUM stock_need 68
NUM dem_lead 52
NUM ord_dec 1,958
NUM ord_day 63
NUM ord_sat 88
NUM staff_sat 5
NUM staff_avg 4
```

For the best-selling product of November and December 2025, demand is 3.69 units a day on average, with a standard deviation of 2.61. For a replenishment lead time of 14 days and a service level of 95%, the safety stock is about **16 units**; the stock needed at the moment of ordering is 52 units to cover the expected demand during the lead time, plus this safety stock, that is, **68 units**. A more demanding service level (99%; $z=2.33$) increases the safety stock by about 40%: **every point of service has a cost**, and the choice belongs to the owner.

### 5.3.7 When a simple model is enough

Let us sum up this chapter on the question that matters: **which tool for which situation?**

| Situation | Recommended tool | Why |
|------------------------------|------------------------------|------------------------------|
| Little history (less than three years), decision to within ±10% | Seasonal naive × growth | No further off than the others, explained in one sentence |
| Promotion or advertising calendar known in advance | Regression with indicator variables | Uses what we know of the future, gives effects in numbers |
| Short-term daily forecast | Holt-Winters (7-day season) | Almost reaches the floor set by chance |
| Forecast by channel or category | A simple method applied to each series, then a comparison with the total | Shares change; a fixed split can go badly wrong |
| Many series to follow, long data | Seasonal ARIMA or automatic methods | Only if you have the time to watch over them |
| Likely change of regime (price, new channel) | Scenarios | No model knows about it: we say what we assume |

> ✅ **Key takeaways.**
> - **Regression with indicator variables** (month, weekday, promotion, advertising, trend) forecasts well when the **known** part of the future is used; it gives effects in %, with their interval: the promotion is detected, an advertising effect of +1.5% stays in the noise.
> - An **ARIMA** model is not better by nature: on this series, it does no better than exponential smoothing, while asking for more care.
> - Forecast **at the level where you decide**; sums are easier to forecast than isolated days; the season helps all the more as the horizon is long.
> - A forecast made for planning is presented as **scenarios**, and translated into decisions (peak staff, safety stock) with a **chosen** service level.

> 📒 **Practice.** Workbook, chapter 5: applications 5.8 and 5.9 and exercises 5.11 and 5.12.
