# Chapter 3: Introduction to Predictive Analytics

> "Predicting is not guessing: it is saying what you expect to see, and how wrong you could be."


One Monday in December, the owner looks in at your office door with two questions, asked the way people ask simple questions:

> "*How many orders will we have in January? I have teams to schedule. And also… which customers will probably never come back? I would like to write to them before it is too late.*"

These two questions look alike in their grammar ("will we have", "will come back") and in nothing else. The first asks for **a number**: how many orders, with what margin of error. The second asks for **a probability per person**: for each customer, what is the chance of coming back. In both cases, we are not describing the past, nor explaining why it happened: we are **announcing** something that has not happened yet. That is the subject of this chapter.

The previous volumes taught you to describe (Volumes I and II), then to explain and to estimate an effect (Volume III). You already know everything you need to **build** a predictive model: a regression, a time series, a logistic regression. What changes is **how you judge it** and **what you use it for**. A model that explains the past well may predict the future badly; a model that predicts well may be of no use for any decision; and it is very easy to fool yourself without knowing it, by letting the model see a little of the future it claims to predict.

> 💡 **Intuition.** A forecast is not an oracle, it is a **promise in numbers** that can be checked. You make it **before**, you compare it with reality **after**, and you keep the model only if it does better than a commonsense rule (the "naive baseline"). The whole chapter follows from this.

You are writing here as an **analyst**, not as a machine learning specialist. That means few models, well chosen, **well evaluated**, explained to the owner, and tied to a **decision**. Sophisticated algorithms (forests, boosting, neural networks) are the business of data science; Series 1 of this collection (independent of this one: you do not need to have read it) is devoted to them. Section 3.3 teaches you precisely how to **recognize the moment** when you should hand over to data science, and how to prepare the handover well.

## The path through this chapter

The chapter follows the owner's two questions, then the question "what do we do with a model?".

- **3.1 What predictive analytics brings.** Four kinds of questions (describe, diagnose, predict, prescribe), the difference between **predicting, explaining, and deciding**, the **value of a forecast** (it is the decision it changes, computed in dollars), the horizon, the level of detail, the freshness of the data, and the **naive baseline** that every model must beat.
- **3.2 Simple predictive models.** Two complete cases on the shop. **Case A**, how many orders in January: seasonal baselines, count regression, evaluation by **rolling origin**, a forecast with its range. **Case B**, which customers buy again within 90 days: building the target, looking only at the past, splitting **by time**, logistic regression and decision tree, AUC, calibration, gain curve, **data leakage**, and choosing whom to contact **according to the costs**.
- **3.3 When to hand over to data science.** The signs that a simple model is no longer enough, an **honest test** (simple model against boosting), the **handover file**, the life of a model once it is in service (**drift**, recalibration), model risk, and ethics.
- **3.4 ➕ AutoML and no-code tools.** What these tools automate, a **mini-AutoML** written in a few lines, and the **leaderboard trap**: the winner of an internal competition is often flattered.

## The chapter's data

> 📦 **The data.** The shop's files from the previous volumes, **simulated** and clean: `orders.csv`, `order_lines.csv`, `products.csv`, `returns.csv`, `customers.csv`, and `daily_activity.csv` (1,096 days from 2023 to 2025). No new file: the tables of this chapter (the monthly series of orders, and a "snapshot" of each customer on a given date) are **computed** by `build/tools_ch03.py`, and the figures by `build/figs_ch03.py`. As everywhere in this book, we know the **built-in truth**: the code that makes the data, `build/shop_data_a1.py`, makes orders depend on the season, the day of the week, a trend of +6% a year, and promotions, and gives each customer a personal "propensity" to buy. At the end of a study, we can therefore say what a model could have achieved at best.

A word on what the chapter does not do: it runs **no commercial** machine learning or AutoML **product**. Those of section 3.4 are described, never reproduced on screen; what they do is rebuilt in a few lines with scikit-learn, to understand the principle.


## 3.1 What predictive analytics brings

Before building anything, you need to know **what a forecast is for**. This section sets out the vocabulary (four kinds of questions), separates three verbs that are constantly confused (predict, explain, decide), shows in dollars **what a good forecast is worth**, then lays down the rules of the game: the horizon, the freshness of the data, and the **naive baseline** to beat.


### 3.1.1 Four kinds of questions

Over a year, one and the same shop asks questions of four kinds. Here they are, from the simplest to the most demanding.

| Kind | The question | An example at the shop | What it takes |
|---|---|---|---|
| **Descriptive** | What happened? | "963 orders in January 2025." | clean data, a calculation (Volumes I and II) |
| **Diagnostic** | Why? | "Promotions add about 19% to orders." | a like-for-like comparison, a regression (Volume III) |
| **Predictive** | What will happen? | "About 1,000 orders in January 2026." | a model **judged on data it has not seen** |
| **Prescriptive** | What should we do? | "Write to these customers, not to those." | a model **and** a cost, **and** the effect of the action |

![The four questions: describe, explain, predict, prescribe. The predictive model answers the third; the fourth also requires knowing the effect of the action.](figures/ch03-four-questions.png)

Each step up adds **assumptions** and **possible value**, but also **risk**. Describing January 2025 is a matter of checkable fact; predicting January 2026 assumes that the future will resemble the past in the way the model has captured; prescribing assumes, on top of that, that the action will have the effect we believe. The chapter lives on the third step, but never loses sight of the fourth: nobody builds a forecast for pleasure, we build it in order to **act**.

> ⚠️ **Pitfall.** A "predictive" indicator is not a dashboard that looks modern. "Sales fell by 3% this week" is descriptive; "sales will fall by 3% next week" is predictive, and can be **checked** the following week. If you cannot say on what date and how you will know whether the forecast was right, it is not a forecast: it is a comment.

### 3.1.2 Predict, explain, decide

Volume III separated two uses of a regression (section 3.1.8): **explaining** (estimating the effect of a variable, all else being equal) and **predicting** (producing an accurate number for new data). A third verb joins them here: **deciding**. The same model can serve all three, and each use is judged differently.

Take the count model that will be used in section 3.2: the number of orders in a day depends on the month, the day of the week, a trend, and the promotion.

```python
import statsmodels.api as sm
import statsmodels.formula.api as smf

j = d["j"]                           # one row per day: orders, month, day of the week, promotion, t
mod = smf.glm("order_count ~ C(month) + C(dow) + promo_active + t", j,
              family=sm.families.Poisson()).fit()
print(f"effect of the promotion: {(np.exp(mod.params['promo_active']) - 1) * 100:+.1f}% orders")
print(f"trend: {(np.exp(mod.params['t']) - 1) * 100:+.1f}% a year")
```
<!--output-->
```text
effect of the promotion: +18.9% orders
trend: +6.5% a year
```


- To **explain**, we read the promotion coefficient: about +19% orders on promotion days, for the same month, day of the week, and trend. We judge this number by its **interval** and by the assumptions (Volume III, chapter 3).
- To **predict**, we read no coefficient at all: we add up the days of a month to come and judge the **total** by its distance from reality, month after month.
- To **decide** "should we run the January sales again?", neither is enough: we also need the **margin** (which, as we saw in Volume III, falls in spite of the extra orders) and what we would gain or lose under each scenario.

> 💡 **Intuition.** Predicting means **extending** the regularities of the past well; explaining means **separating** causes; deciding means **comparing** actions. A very accurate predictive model can be completely silent about causes: the temperature predicts sales of garden products very well, although it works through the season (Volume III, chapter 2). For predicting, that does no harm; for acting on the temperature, it would be absurd.

This changes the way you present a result. To the owner, a forecast is presented with **a number, a range, and the date when we will know whether it was right**; an explanation is presented with an effect and its uncertainty; a decision is presented with options in numbers. Mixing the three ("the model shows that the sales *make* us sell 19% more, so there will be 19% more orders next year") is the source of half the misunderstandings in an analytics team.

### 3.1.3 The value of a forecast is the decision it changes

A forecast has value only if **someone does something different** because of it. The question "how many orders in January?" is used to schedule packing teams: with too few people, parcels leave late; with too many, you pay for useless hours. Let us take two costs, kept simple on purpose and **set by assumption** (replace them with the shop's own):

- one order of **unused** capacity costs \$4 (hours paid for nothing);
- one order **without capacity** costs \$12 (rush handling, refunded fees, an unhappy customer).

The cost of a month is then the sum of the two, and the cost of a year is the sum of the twelve months. Let us compute, for **each month of 2025**, what it would have cost to set capacity from forecasts made **one month ahead** (how they are built is the subject of section 3.2).


```python
def cost(capacity, actual, idle=4, short=12):          # dollars per unused / missing order
    return idle * np.maximum(capacity - actual, 0) + short * np.maximum(actual - capacity, 0)

for name in ["naive (previous month)", "seasonal × growth", "Poisson regression"]:
    total = f"${cost(r[name], r['actual']).sum():,.0f}"
    print(f"{name:25s} {total:>8s}")
total = f"${cost(r['Poisson regression'] * 1.03, r['actual']).sum():,.0f}"
print(f"{'regression + 3% margin':25s} {total:>8s}")
```
<!--output-->
```text
naive (previous month)     $20,872
seasonal × growth           $5,732
Poisson regression          $4,004
regression + 3% margin      $1,650
```


Three lessons can be read in these four lines.

1. **The quality of a forecast is paid for, or saved, in dollars**, not in "percentage points": forecasting "the same as last month" costs more than \$20,000 over the year, the regression barely more than \$4,000. The difference, nearly \$17,000, is the **value of the better forecast** for this particular decision.
2. **Errors do not all have the same price.** Because a shortage costs three times as much as a surplus, the right capacity is not the forecast itself but **a little more**: with a 3% safety margin, the cost falls to about \$1,650. The right safety margin is the **quantile** of the forecast error given by the ratio 12 / (12 + 4) = 75%; past relative errors put that quantile at 3.2%. (This margin is read off the same twelve months it is tested on, so the saving is a little flattering; in real life, you set it from earlier errors.) **A forecast helps you decide together with its range**, not on its own.
3. **If the decision does not change, the forecast is worth nothing.** If the shop cannot adjust its teams from one month to the next, the best model in the world will not earn it a dollar. Before modeling, always ask: *who will do what differently depending on the number?*

> 🧭 **In practice.** Write down the decision and its two costs **before** you choose the model. They settle the useful horizon (how far ahead do we need to know?), the useful precision (does a 5% error change anything?), and the metric that will count (the mean absolute error, or an error that penalizes shortages more).

### 3.1.4 Horizon, level of detail, freshness

Three settings define a forecast, and each one affects how difficult it is.

- **The horizon** is the distance between the moment you make the forecast and the moment you are forecasting. Forecasting January on December 31 (a one-month horizon) is easier than forecasting it on September 30 (a four-month horizon). We therefore always measure the error **by horizon**: the error at one month is not the error at three.
- **The level of detail** (the grain) is the day, the week, or the month; the total, the channel, or the product. The finer the detail, the more chance weighs: a total of about a thousand orders a month can be forecast to within a few percent, the sales of one particular vase can hardly be forecast at all. Forecast **at the level where the decision is made**, no finer.
- **Freshness** is the age of the latest usable data. If December's orders are only consolidated on January 5, a forecast "made on December 31" cannot rely on December. A forecast must be described with **what was known on the date it was made**.

Freshness leads to a rule that will come back throughout the chapter: **a model may only use what is known on the date of the forecast**. Some information is known in advance (the calendar, the day of the week, **planned** promotions, public holidays); some is not (next week's weather, a website outage, a competitor's move). A forecast that used the rain that actually fell during the month to be forecast would be, without anyone noticing, a forecast **that knows the future**: its results would be too good to be true.

> ⚠️ **Pitfall.** A promotion calendar is known in advance only **if it is decided in advance**. If the owner launches a sale at the last minute, the promotion becomes one of the unknowns of the forecast, and you must forecast **two scenarios** (with and without). That is what section 3.2 will do.

### 3.1.5 The naive baseline: the model to beat

A model is worth nothing by itself: it is worth something **compared with a dumb rule**. Two naive baselines are almost always enough for a seasonal series:

- **the simple naive baseline**: "next month will be like this month";
- **the seasonal naive baseline**: "next month will be like the same month last year".

Let us compute their errors by hand over six months of 2025. Both forecasts of each month are made with data from **before** that month.

```python
m = d["M"]                                          # orders per month, 36 months
targets = pd.period_range("2025-07", "2025-12", freq="M")
t = pd.DataFrame({"actual": m.loc[targets].values, "naive": m.shift(1).loc[targets].values,
                  "season": m.shift(12).loc[targets].values}, index=targets.strftime("%Y-%m"))
t["err. naive"] = (t["naive"] - t["actual"]).abs()
t["err. season"] = (t["season"] - t["actual"]).abs()
print(t.astype(int))
print("mean absolute error:", round(t["err. naive"].mean(), 1), "(naive) and",
      round(t["err. season"].mean(), 1), "(seasonal)")
```
<!--output-->
```text
         actual  naive  season  err. naive  err. season
2025-07     963   1000     878          37           85
2025-08     788    963     722         175           66
2025-09    1097    788     985         309          112
2025-10    1150   1097    1012          53          138
2025-11    1509   1150    1410         359           99
2025-12    1853   1509    1691         344          162
mean absolute error: 212.8 (naive) and 110.3 (seasonal)
```


The average error is about 213 orders for the "previous month" baseline and 110 for the seasonal baseline: the second nearly halves the error, just by taking the calendar into account. It is this one, not the first, that every model must beat: there is no merit in being better than an absurd rule.

We sum up the comparison with a **relative gain**: 1 − (error of the model ÷ error of the baseline). Here the seasonal baseline gains 48% over the simple one. A more elaborate model is justified if it gains **clearly** over the seasonal baseline (section 3.2 will show that a regression that knows the promotion calendar cuts the error by more than half again compared with the seasonal baseline). If the gain is 2%, the model is not worth its complexity, its maintenance, or its risk.

> ✅ **Key takeaways.** A forecast is judged **against a baseline** and **in dollars**: the relative gain over the seasonal baseline tells you whether the model is useful, and the cost of the errors tells you how much it is worth.

### 3.1.6 Five questions before you model

Before opening a notebook, write down the answers to five questions. They fit on half a page and save weeks of work.

1. **Which decision changes with the number?** And who makes it? (Section 3.1.3.)
2. **What exactly are we predicting?** A quantity (the month's orders) or an event (the customer buys again within 90 days); for which population, and over what period. Vagueness here ruins everything else (section 3.2.6).
3. **When is the forecast used, and what do we know at that moment?** Horizon, freshness, variables known in advance. (Section 3.1.4.)
4. **Which baseline must be beaten, and by what measure?** Seasonal naive baseline, mean absolute error, AUC, cost of an error. (Section 3.1.5.)
5. **How will we know, six months from now, that the model still works?** Who looks at what, and how often. (Section 3.3.4.)

> 🧭 **A word about people.** As soon as a model ranks **people** (customers today, perhaps job applicants or coworkers tomorrow), a sixth question joins the five: *are we allowed to decide this way, and is it fair?* Section 3.3.5 comes back to it. For now, remember that "predicting who will leave" gives no right to monitor individuals, nor to use data for which they have not given their consent (Volume III, chapter 12).

> ✅ **Key takeaways from section 3.1.** There are four kinds of questions: predictive is the third. **Predicting**, **explaining**, and **deciding** are three separate uses, judged differently. The value of a forecast is measured **in dollars** by the decision it changes, and the decision is made with its **range**. A model uses only what is known **on the date of the forecast**, and is judged against a **seasonal naive baseline**.

> 📒 **Practice.** Workbook, chapter 3: application 3.1, exercises 3.1 to 3.3.


## 3.2 Simple predictive models

This section builds **two complete models** on the shop's data, with the same discipline: ask the question precisely, separate **by time** what is used to build from what is used to judge, compare with a naive baseline, and put a number on the uncertainty. **Case A** (this part) answers "how many orders in January?"; **case B** (sections 3.2.6 to 3.2.13) answers "which customers will buy again within 90 days?".


### 3.2.1 Case A: how many orders in January?

The series to forecast is the shop's **monthly series of orders**: thirty-six values, from January 2023 to December 2025. Here are the three Januaries.

```python
m = d["M"]
print({str(k): int(v) for k, v in m[m.index.month == 1].items()})
g24, g25 = m["2024-01"] / m["2023-01"] - 1, m["2025-01"] / m["2024-01"] - 1
print(f"growth: {g24:.1%}, then {g25:.1%}")
```
<!--output-->
```text
{'2023-01': 785, '2024-01': 882, '2025-01': 963}
growth: 12.4%, then 9.2%
```


January is a slow month (the figure in section 3.2.5 shows the December peak, then the fall), and it grows from one year to the next. The model we build must therefore know **at least three things**: the season, the trend, and the winter sales (which take up a good part of January, from the 8th to the 28th, every year).

It remains to decide **how we will judge** the model. We cannot, as in an ordinary analysis, fit it on the thirty-six months and then measure its error on those same thirty-six months: it would have "seen" the answers. We proceed by **rolling origin**. At the end of each month of a test period (here, December 2024 to November 2025), we act **as if** it were that day: we use only the data already known, we forecast the next month (and, separately, the third month ahead), then we compare with what actually happened. This gives twelve forecasts at one month and ten at three months, each made **without knowing the answer**.

> 💡 **Intuition.** The rolling origin replays the past like a movie: at each frame, the model sees only what came before. It is the only honest way to judge a forecast, because it is exactly the situation in which it will be used.

### 3.2.2 Four baselines, from the crudest to the finest

Never start with the complicated model. First line up simple methods, each finer than the one before, and see what each refinement brings.

1. **Naive**: next month will be like this month. (No season.)
2. **Seasonal**: next month will be like the same month last year. (The season, not the growth.)
3. **Seasonal × growth**: the same month last year, multiplied by the growth of the last twelve months over the twelve before. (The season and the trend.)
4. **Holt-Winters** (exponential smoothing): three quantities updated month after month, a **level**, a **trend**, and a **seasonal index**, each smoothed by giving more weight to recent observations. It is the "all in one" method of time series forecasting; it takes one line of statsmodels.

Let us work out the third by hand for **January 2025**, as of December 31, 2024: the growth of 2024 over 2023, then January 2024 multiplied by that growth.

```python
total23, total24 = m["2023"].sum(), m["2024"].sum()
g = total24 / total23
print(f"growth of 2024 over 2023: {g - 1:.1%}")
print("January 2025 forecast:", round(m["2024-01"] * g), "| actual:", int(m["2025-01"]))
```
<!--output-->
```text
growth of 2024 over 2023: 5.4%
January 2025 forecast: 929 | actual: 963
```


The "seasonal × growth" forecast is 929 orders, the reality 963: a gap of 34, or 3.5%. The season already does almost all the work; growth brought the forecast closer to the truth (the plain "same month last year" gave 882, which is 81 too few).

### 3.2.3 A count model that knows the calendar

The four methods above know only **one number per month**. But we know much more: how many Saturdays (a strong day) and Sundays (a weak day) the month has, how many days of sales it contains, and what those days are worth. A **count model** at the level of the **day** uses all of this; we then add up the days of the month.

The number of orders in a day is a **count**: a whole number, zero or more, whose effects are **multiplicative** (the sales add a percentage, not a fixed number; Volume III, section 3.1.5). **Poisson** regression with a log link is made for this:

$$\log E[\text{orders of the day}] = \text{month effect} + \text{weekday effect} + b \times \text{promotion} + c \times \text{trend}.$$

The coefficient $b$ reads as a percentage (section 3.1.2); the forecast for a month is the **sum** of the expected values of its days. Only variables **known in advance** appear: the month, the day of the week, the sales calendar (set for the same dates every year), and the trend. Neither rain nor advertising is included: the first is not known in advance, the second depends on a budget that has not been set for January.

Here is the forecast of January 2025 made on December 31, 2024: we fit on the **earlier** days, predict the 31 days to come, and add them up.

```python
j = d["j"]
jan25 = pd.Period("2025-01")
past, future = j[j["per"] < jan25], j[j["per"] == jan25]     # known on 2024-12-31, then to forecast
mod = smf.glm("order_count ~ C(month) + C(dow) + promo_active + t", past,
              family=sm.families.Poisson()).fit()
print("January 2025 forecast:", round(mod.predict(future).sum()), "| actual:", int(m["2025-01"]))
```
<!--output-->
```text
January 2025 forecast: 911 | actual: 963
```


Forecast 911, actual 963: 52 too few, or 5.4%. **This time, the finer method is further off than the previous one** (929). One month proves nothing: that is precisely why we judge on twelve origins, not on one.

> ⚠️ **Pitfall.** Choosing a model because it forecast **one** month well is choosing at random. Even a very good model is off by 5% in some months; even a bad one has a month where it is spot on. Judge on all the origins together, with an average measure of error.

### 3.2.4 Judging by rolling origin

Three measures sum up the errors of a series of forecasts $\hat y_i$ against the actual values $y_i$:

> 📐 **The three measures.**
> - **MAE** (mean absolute error): $\frac1n\sum|\hat y_i-y_i|$, in the unit of the series (here, orders).
> - **MAPE** (mean absolute percentage error): $\frac1n\sum\frac{|\hat y_i-y_i|}{y_i}\times100$: comparable between series of different sizes, but unstable if the series gets close to zero.
> - **Bias**: $\frac1n\sum(\hat y_i-y_i)$: the average error **with its sign**. A negative bias means that we forecast too low on average.
>
> Two models with the same MAE can have opposite biases, and bias is the easiest thing to correct: so always look at it.

Let us compute them for the five methods, first at a one-month horizon, then at three months. The function `rolling_origins` replays the twelve (then ten) origins; its code is hidden because it only repeats, for each origin, what we have just done by hand once.


```python
print("One-month horizon (12 forecasts)")
print(O.metrics(R[R["h"] == 1]).drop(columns="n").round(1))
```
<!--output-->
```text
One-month horizon (12 forecasts)
                                   MAE  MAPE (%)  bias
naive (previous month)           210.7      19.9 -13.5
seasonal (same month last year)   80.8       7.3 -76.2
seasonal × growth                 46.9       4.5 -25.5
Holt-Winters                      40.3       4.1 -32.0
Poisson regression                34.7       3.4 -14.0
```

```python
print("Three-month horizon (10 forecasts)")
print(O.metrics(R[R["h"] == 3]).drop(columns="n").round(1))
```
<!--output-->
```text
Three-month horizon (10 forecasts)
                                   MAE  MAPE (%)   bias
naive (previous month)           320.1      27.3 -111.7
seasonal (same month last year)   86.0       7.5  -80.6
seasonal × growth                 57.7       5.3  -32.7
Holt-Winters                      58.2       5.3  -50.9
Poisson regression                35.3       3.4  -12.7
```

![The twelve one-month forecasts for 2025. The naive forecast copies the previous month and misses every turn; the regression that knows the calendar follows the actual curve closely.](figures/ch03-baselines.png)


Several things can be read in these tables.

- **Each refinement brings something, and less each time.** Moving from naive (MAE 211) to seasonal (81) cuts the error by more than half; adding growth (47) reduces it by about another 40%; the Poisson regression (35) saves one more quarter. The regression has an average error of 3.4%, against 19.9% for the naive method and 7.3% for the seasonal one.
- **The horizon penalizes the methods that extend the latest value and spares those that know the calendar.** At three months, the naive method goes up to a 27% error and Holt-Winters from 4.1% to 5.3%; the regression stays at 3.4%, because its information (the calendar) does not age.
- **The bias is negative everywhere** (from −14 to −76 orders a month at a one-month horizon): all the methods forecast too low, because the shop is **growing** and a method that looks backward does not follow quite fast enough. The regression's bias is small (−14 orders a month, a little over 1%).

But be careful: twelve origins is not many. Let us count the months in which the regression beats Holt-Winters:

```python
one = R[R["h"] == 1]
a = (one["Poisson regression"] - one["actual"]).abs()
b = (one["Holt-Winters"] - one["actual"]).abs()
print("the regression beats Holt-Winters in", int((a < b).sum()), "months out of", len(a))
```
<!--output-->
```text
the regression beats Holt-Winters in 7 months out of 12
```


Seven months out of twelve: barely better than a coin toss, and far from **proving** that the two methods differ (seven out of twelve, or better, would happen more than one time in three if they were equivalent). To decide between two models this close, you would need more origins, or another reason: simplicity, ease of explanation, the ability to set up a scenario ("without the sales"). Here the regression has one, and it is decisive: it knows what a promotion is, and Holt-Winters does not.

> 🧪 **What the built-in truth said.** The recipe behind the data is indeed: monthly season × day of the week × a trend of 6% a year × a promotion of +18% × weather. The Poisson regression therefore has **the right form**, an advantage you do not always have in real life: on real data, the gap with a seasonal baseline is often smaller. The right reflex does not change: **compare with the baseline and keep only what wins**.

### 3.2.5 One forecast, one range, two scenarios

We can now answer the owner. The model is fitted on the thirty-six months, the calendar of January 2026 is known (the sales are planned from January 8 to 28, as in the three previous years), and we add up the thirty-one days. We also compute the **scenario without the sales**, since the decision to keep them belongs to the owner.

```python
f_with, final_model = O.forecast_month(d, "2026-01")
f_without, _ = O.forecast_month(d, "2026-01", promo_scenario=False)
err = R["actual"] / R["Poisson regression"] - 1           # past relative errors (22 forecasts)
low, high = f_with * (1 + err.quantile(0.10)), f_with * (1 + err.quantile(0.90))
print(f"with the sales: {f_with:,.0f} (range {low:,.0f} to {high:,.0f})"
      f" | without the sales: {f_without:,.0f}")
```
<!--output-->
```text
with the sales: 1,014 (range 979 to 1,059) | without the sales: 901
```


The **range** comes from the past errors of the same model: we apply to the forecast the 10th and 90th percentiles of the relative errors observed over the 22 forecasts of the rolling origin (12 at one month, 10 at three months). If the future behaves like the past, it therefore contains about eight outcomes out of ten. It is an **honest but modest** range: it rests on only 22 errors, and it ignores any event that did not occur during the period (a website outage lasting several days, for example; Volume III, chapter 1).

![Forecast for January 2026: about a thousand orders with the winter sales, about a hundred fewer without. The vertical bar is the range estimated from past errors.](figures/ch03-january-2026.png)

The note that goes to the owner is a few lines long, numbers and conditions included:

> *January 2026: about 1,010 orders, probably between 980 and 1,060, **if** the winter sales run from January 8 to 28 as they do every year. Without the sales: about 900. For the teams, plan capacity for about 1,045 orders (the forecast plus 3%, because a shortage costs more than a surplus). We will know in early February whether the forecast was right; I will write to you with the gap.*

This note contains **everything a forecast should contain**: a number, a range, the assumptions it depends on, a decision rule, and the date when the error will be measured. The last line matters: it turns a statement into a **commitment that can be checked**, and that is what builds trust over time.

> ✅ **Key takeaways from case A.** Judge a forecast by **rolling origin** (MAE, MAPE, and bias, at several horizons), against finer and finer **baselines**. A model that knows the **calendar** (days, months, planned promotions) wins clearly here over the seasonal baselines; state it with **a range drawn from its past errors** and the **assumptions** it depends on. One month does not judge a model, and neither do twelve origins when the gap is small.

> 📒 **Practice.** Workbook, chapter 3: applications 3.2 and 3.3, exercises 3.4 and 3.5.


### 3.2.6 Case B: who will buy again within 90 days?

The owner's second question is: "which customers will probably never come back?". Before modeling, we must **make it precise**, and that is already half the work. A model predicts a **dated event**, never an intention. "Will never come back" has no date and cannot be observed: we will never know that a customer will *never* return. So we ask a question that can be checked:

> **Among the customers who have already ordered, which ones will place at least one order in the 90 days after the cutoff date?**

The population is all the customers who ordered at least once **up to the cutoff date**; the target `y` is 1 if they order in the next 90 days, 0 otherwise. The owner wants the opposite (those who do not come back): it is the same thing, 1 − `y`. But let us beware of the meaning the owner gives to "never come back":

```python
orders = d["orders"]
cutoff = pd.Timestamp("2025-06-30")
inst_te = O.snapshot(d, "2025-06-30")                   # a "snapshot" of each customer on that date
no = inst_te.loc[inst_te["y"] == 0, "customer_id"]      # did not order within 90 days
after = orders["order_date"] > cutoff + pd.Timedelta(days=90)     # the data stop on 2025-12-31
later = orders.loc[after, "customer_id"].unique()
days = (orders["order_date"].max() - cutoff).days
print(f"{len(no):,} customers without an order within 90 days;")
print(f"{np.isin(no, later).mean():.0%} of them order between day 91 and day {days} (December 31)")
```
<!--output-->
```text
2,758 customers without an order within 90 days;
40% of them order between day 91 and day 184 (December 31)
```


**Four customers out of ten** who did not order within 90 days come back in the following three months, before the end of our data. "No order within 90 days" is therefore not "lost customer": it is a customer who has **stepped back**, and whom the model will rank by probability of returning. The message to the owner must say exactly this; otherwise the letters will go to customers whom the season would have brought back anyway, or customers who will return will be given up.

We must also choose **when** to stand. A model is built on a past **cutoff date**: the features (the input variables of the model) are computed with what was known on that date, and the target with what happened next. To judge honestly, we use **two cutoffs**: one to **train** the model (June 30, 2024), a more recent one to **test** it (June 30, 2025). Both fall in the same season, which avoids confusing "the model is wrong" with "summer is not winter".

![The cutoff calendar. Each snapshot looks back 12 months for the features and 90 days ahead for the target. At the test cutoff, the 90 days of the training target are in the past: their labels are known and can be used.](figures/ch03-cutoff-calendar.png)


The training snapshot has 3,605 customers, of whom 40.8% buy again within 90 days; the test snapshot has 4,409, of whom 37.4% do. The two 12-month windows follow each other without overlapping (a few features, such as the average order value, look at the customer's whole history), and the target window of the training set falls **inside** the feature window of the test set: this is not a leak, because on the test date, those 90 days are known.

### 3.2.7 Building the features: only the past

Each customer becomes **one row** of ten features, all computed with the orders placed up to the cutoff. Let us see it on one customer, from orders to features.

```python
pick = (inst_te["orders_total"] == 4) & (inst_te["orders_12m"] == 2) & (inst_te["orders_3m"] == 1)
cl = inst_te[pick].iloc[0]
orders_cl = orders[orders["customer_id"] == cl["customer_id"]][["order_date", "channel", "amount"]]
print(orders_cl.round(0).to_string(index=False))
print(cl[["recency", "orders_12m", "orders_3m", "amount_12m", "avg_order", "order_rate",
          "y"]].round(2).to_string())
```
<!--output-->
```text
order_date channel  amount
2023-07-07  Social    54.0
2023-07-27    Shop    56.0
2024-09-06 Website    48.0
2025-04-20 Website    92.0
2025-11-16 Website   190.0
recency        71.00
orders_12m      2.00
orders_3m       1.00
amount_12m    140.20
avg_order      62.42
order_rate      0.17
y               0.00
```


Customer 351 has five orders in the database: **four before the cutoff** of June 30, 2025, the only ones that enter the features (two of them fall in the last twelve months, one in the last three), and a fifth, on November 16, 2025, which lies in the cutoff's future. It comes 139 days later: outside the 90-day window, so `y` is 0. Here is the table of features, with their definitions.

| Feature | Definition (at the cutoff date) | Why |
|-------------------|------------------------------|----------------------|
| `recency` | days since the last order (in logarithm) | a recent customer is more active |
| `orders_12m`, `orders_3m` | orders over the last 12 and the last 3 months (in logarithm) | the recent pace |
| `amount_12m` | amount ordered over 12 months (in logarithm) | the customer's value |
| `avg_order` | average amount of an order | the buying profile |
| `website_share` | share of orders placed on the website | the preferred channel |
| `n_categories` | number of product categories bought | the breadth of the relationship |
| `return_rate` | returns ÷ orders, up to the cutoff | possible dissatisfaction |
| `loyalty_card` | has the loyalty card (0 or 1) | declared commitment |
| `order_rate` | orders per month since the first order | the average pace, independent of the age of the account |

The **logarithm** of the counts and amounts (Volume III, section 3.1.5) prevents a few big customers (up to 74 orders) from pulling the regression. In the code, the features in logarithm carry the prefix `l_`. Notice above all what is **not there**: the total number of orders since signup, and the age of the account. There is a reason for this choice.

> ⚠️ **Pitfall: the feature that ages.** The total number of orders and the age of the account **can only grow** with the cutoff date: a customer's total in 2025 is never lower than in 2024. The model learns them in 2024 on one scale (4.6 orders on average), then finds them shifted in 2025 (6.6). Let us see what this does.

```python
V_aging = O.VARS + O.VARS_CUMULATIVE     # the 10 stable features + total orders and account age
for name, V in [("10 stable features", O.VARS), ("with the 2 that age", V_aging)]:
    p = O.log_model().fit(inst_tr[V], inst_tr["y"]).predict_proba(inst_te[V])[:, 1]
    print(f"{name:20s} AUC {roc_auc_score(inst_te['y'], p):.3f} | mean predicted {p.mean():.3f}"
          f" | observed {inst_te['y'].mean():.3f} | Brier {brier_score_loss(inst_te['y'], p):.4f}")
```
<!--output-->
```text
10 stable features   AUC 0.724 | mean predicted 0.394 | observed 0.374 | Brier 0.1986
with the 2 that age  AUC 0.737 | mean predicted 0.455 | observed 0.374 | Brier 0.2023
```


With the two extra features, the AUC (the quality of the ranking, defined in section 3.2.10) **goes up** (0.737 against 0.724), but the model announces 45.5% of repurchases when 37.4% are observed; with the stable features, it announces 39.4%. The **Brier score** (the mean squared gap between the announced probability and what happened: the lower, the better) sides with the **leaner** model (0.1986 against 0.2023). This is the first practical lesson of the case: **a better ranking does not mean better probabilities**, and a feature that drifts over time makes the model slide without a sound. We therefore keep the ten stable features.

An honest caveat: we have just made a choice while looking at the test cutoff. On another pair of cutoffs (trained at the end of 2023, tested at the end of 2024), the slide is there again (42.0% announced with the two aging features and 36.2% without them, for 37.9% observed), but the Brier scores are almost equal (0.199 and 0.201). The argument for the lean model is the **stability of its probabilities**, not a clear win on every measure.

### 3.2.8 Splitting by time

The golden rule of prediction is **never to judge a model on rows that look too much like those that built it**. The statistician's habit is to draw 70% of the rows at random to build and 30% to test. Here, that would be unwise for two reasons: the same customer appears on several dates (and those rows look alike), and above all **the model will be used in the future**, not on customers drawn at random from the same past. So we split **by date**: the model is built on the 2024 cutoff and judged on the 2025 one.

What do we lose by drawing at random? Here, almost nothing, and it is better to say so:

```python
cv = StratifiedKFold(5, shuffle=True, random_state=0)
auc_random = cross_val_score(O.log_model(), inst_tr[O.VARS], inst_tr["y"], cv=cv,
                             scoring="roc_auc").mean()
print(f"AUC by random cross-validation (2024 cutoff): {auc_random:.3f}")
```
<!--output-->
```text
AUC by random cross-validation (2024 cutoff): 0.720
```


The AUC by random cross-validation (0.720) is even slightly **lower** than that of the test over time (0.724): the shop's world is **stable** from one year to the next. This is not always so; when the business changes (a new offer, a price change, a crisis), the random split is too optimistic and the time split tells the truth. We adopt the second on principle, because it answers the question that matters: *will the model work tomorrow?*

### 3.2.9 Two models: logistic regression and decision tree

Two models are enough for an analyst, because they can be explained.

- **Logistic regression** (Volume III, section 3.3) combines the features into a score and turns it into a probability. It gives readable **coefficients**, handles complicated relationships poorly, and needs almost no tuning. We standardize the features first, so that the coefficients can be compared.
- The **decision tree** asks a sequence of questions about the features ("more than three orders in twelve months?") and ends in **groups** whose repurchase rate we read off. It can be read on one page, but it is unstable (a small change in the data changes the tree), and it smooths nothing: all the customers in a group get the same probability.

```python
mod_log = O.log_model().fit(inst_tr[O.VARS], inst_tr["y"])        # standardized features
mod_tree = O.tree_model(depth=3, leaf=100).fit(inst_tr[O.VARS_RAW], inst_tr["y"])
p_log = mod_log.predict_proba(inst_te[O.VARS])[:, 1]
p_tree = mod_tree.predict_proba(inst_te[O.VARS_RAW])[:, 1]
print(f"AUC on the test cutoff | logistic: {roc_auc_score(inst_te['y'], p_log):.3f}"
      f" | tree: {roc_auc_score(inst_te['y'], p_tree):.3f}")
```
<!--output-->
```text
AUC on the test cutoff | logistic: 0.724 | tree: 0.710
```


![The tree of depth 3, learned on the 2024 cutoff. Each blue box asks a question; the leaves give the share of customers concerned and their repurchase rate. Customers who order at least six times in the year and more than 0.9 times per month since their first order buy again nine times out of ten.](figures/ch03-tree.png)

The tree reads like a **business rule**: a customer who ordered six times or more in the year and whose pace exceeds 0.9 orders per month since the first order (4% of customers) buys again in 90% of cases; a customer with one order or none in twelve months, and purchases in three categories at most (30% of customers), in only 21% of cases. Almost everything is decided by **the number of orders in the year**: it is the criterion at the root and in three more of the tree's seven questions.

The regression has the higher AUC (0.724 against 0.710 for the tree). Here are its coefficients, on standardized features (a coefficient is the effect on the **logarithm of the odds** of repurchase of one standard deviation of the feature).

```python
coef = pd.Series(mod_log[-1].coef_[0], index=O.VARS).sort_values(ascending=False)
print(coef.round(2).to_string())
```
<!--output-->
```text
l_orders_12m     0.78
n_categories     0.25
l_recency        0.19
order_rate       0.17
l_orders_3m      0.11
website_share    0.03
loyalty_card     0.01
avg_order        0.01
return_rate     -0.03
l_amount_12m    -0.23
```


### 3.2.10 Judging the model: AUC, calibration, and gain curve

A probability model is judged from **three angles**. Each answers a question.

**1. Does it rank well? The AUC.** The AUC (area under the ROC curve) is the **probability that a customer who buys again has a higher score than a customer who does not**, when we draw one customer of each kind at random. 0.5: chance; 1: a perfect ranking. Let us compute it by hand, on eight fictional customers:

| Customer | A | B | C | D | E | F | G | H |
|---|---|---|---|---|---|---|---|---|
| Model score | 0.9 | 0.7 | 0.6 | 0.3 | 0.8 | 0.5 | 0.4 | 0.2 |
| Bought again? | yes | yes | yes | yes | no | no | no | no |

There are 4 × 4 = 16 pairs (one buyer, one non-buyer). In how many does the buyer have the higher score? A beats E, F, G, H (4 pairs); B beats F, G, H but not E (3); C beats F, G, H but not E (3); D beats only H (1). That makes 11 pairs out of 16, so **AUC = 11/16 = 0.69**.


On the test cutoff, the model's AUC is **0.724**. To judge whether that is a lot, we compare it with a simple rule: ranking by **recency alone** (the most recent customers first), which gives 0.655. The model therefore brings **seven points of AUC** more than common sense. It is not an oracle, it is a tool.

**2. Does it tell the truth? Calibration.** If the model announces 70% for a hundred customers, about seventy should buy again. We group the customers into **deciles of score** and compare the average announced probability with the observed share.

**3. How much does it bring in? The gain curve.** We sort the customers by decreasing score, contact the top 20%, and look at what **share of all the buyers** we have reached. On the eight customers above: by contacting the first two (25%), we reach A and E, so one buyer out of four (25%); by contacting four (50%), we reach A, E, B, C: three buyers out of four (75%), which is **1.5 times better than chance** (the "lift").

```python
gains = O.gain(inst_te["y"], p_log, (0.1, 0.2, 0.3, 0.5))
print(gains.round(3).to_string(index=False))
same_for_all = np.full(len(inst_te), inst_tr["y"].mean())
print(f"Brier: {brier_score_loss(inst_te['y'], p_log):.4f}"
      " | Brier of the rule \"40.8% for everyone\":",
      f"{brier_score_loss(inst_te['y'], same_for_all):.4f}")
```
<!--output-->
```text
 contacted  buyers reached  lift
       0.1           0.205 2.053
       0.2           0.371 1.856
       0.3           0.493 1.643
       0.5           0.707 1.414
Brier: 0.1986 | Brier of the rule "40.8% for everyone": 0.2354
```


![Left, calibration: for each decile of score, the announced probability and the observed share of repurchases, close to the diagonal. Right, the gain curve: by contacting 20% of customers, the model reaches 37% of those who buy again, against 27% when sorting by recency.](figures/ch03-calibration-gain.png)

By **contacting 20% of customers**, we reach **37% of those who buy again**, almost twice as well as chance (a lift of 1.86); by contacting half of them, we reach 71%. Sorting by recency alone, lower on the chart, is clearly less good. The model is well **calibrated**: the points follow the diagonal (with a slight overestimate in most deciles). The Brier score, which mixes ranking and calibration, is 0.1986 against 0.2354 for the rule "everyone has a 40.8% chance of buying again": the model reduces the squared error by 16%.

> ✅ **Key takeaways.** A probability model is judged from three angles: **AUC** (does it rank?), **calibration** (does it tell the truth?), **gain** (how much does it bring in, for what effort?). The third is the owner's; the second is the one people forget; the first is the one they quote.

### 3.2.11 Data leakage: one feature too many

The most insidious danger in predictive analytics is **data leakage**: a feature of the model contains, without anyone intending it, part of the answer. It gives magnificent results in testing and collapses in service, because in service the answer does not exist yet. Let us create a leak on purpose.

Imagine that we add the customer's "**number of orders**", read from the database table at the time of extraction. It looks harmless: everyone knows this variable. But the extraction is done today, **after** the cutoff: the number includes the orders placed in the very 90 days we are trying to predict.

```python
# leak="extraction" adds `orders_in_db`: the number of orders in the whole database
inst_tr_f = O.snapshot(d, "2024-06-30", leak="extraction")
inst_te_f = O.snapshot(d, "2025-06-30", leak="extraction")
V_f = O.VARS + ["orders_in_db"]
leaky = O.log_model().fit(inst_tr_f[V_f], inst_tr_f["y"])
p_f = leaky.predict_proba(inst_te_f[V_f])[:, 1]
print(f"honest AUC: {roc_auc_score(inst_te['y'], p_log):.3f}"
      f" | AUC with the one feature too many: {roc_auc_score(inst_te_f['y'], p_f):.3f}")
```
<!--output-->
```text
honest AUC: 0.724 | AUC with the one feature too many: 0.795
```


![A feature computed after the cutoff "gains" 7 points of AUC. In service, this gain disappears: the feature does not exist yet.](figures/ch03-leakage.png)

The AUC goes from 0.724 to **0.795**, a jump that no real progress would justify. How do you spot it? With three reflexes.

1. **Distrust results that are too good.** When a spectacular improvement appears without a clear business reason, look for the leak before you celebrate.
2. **Ask, for each feature: "could I compute it on the day of the prediction, with what I know on that day?"** If the answer is "no", or "I am not sure", the feature goes out.
3. **Look at the most influential features.** A surprising feature at the top of the list (a status, an "active" flag, a total) is often a leak in disguise.

Leaks come in many guises: a total computed over the whole database, a status updated after the fact ("unsubscribed customer", "case closed"), an average that includes the period to be predicted, a product return dated after the cutoff (here, we took care to count only earlier returns), a normalization done on all the rows (training and test) before the split. **All of them are caught by the same question.**

> ⚠️ **Pitfall.** A leak is all the more tempting when the feature is "natural": "the number of orders", "the total amount", "the status". A database table is a **photograph of the day of extraction**, not of the day of the cutoff. Rebuilding the state of a table on a past date takes discipline (dates on every row, a history); it is one of the reasons data warehouses exist (chapter 1).

### 3.2.12 From probability to action: whom to contact?

The owner does not want a probability; the real question is **whom to write to**. Going from score to action takes three ingredients that the model does not provide: a **cost** (what does one contact cost?), a **value** (what does a repurchase bring in?), and above all **the effect of the contact**. Let us set them as **assumptions** (to be replaced by the real ones):

- a contact costs \$1.50 (sending and handling);
- an order brings in on average \$30.82 of gross margin before tax (a value computed from the data);
- the effect of the message is to **raise the probability of repurchase by 10%** of its value (from 40% to 44%, for example).

With these assumptions, the expected gain of a contact, in dollars, is $0.10 \times p \times 30.82 - 1.50$. It is positive when

$$p > \frac{1.50}{0.10 \times 30.82} = 0.49.$$

So we contact only the customers whose probability is above 49%.

```python
margin, contact_cost, effect = orders["margin"].mean(), 1.5, 0.10
exp_gain = effect * p_log * margin - contact_cost        # expected gain per customer contacted
yes = exp_gain > 0
consent = inst_te["consent"].values == 1
print(f"probability threshold: {contact_cost / (effect * margin):.2f}"
      f" | customers contacted: {yes.sum():,} ({yes.mean():.0%})"
      f" | expected margin: ${exp_gain[yes].sum():.0f}")
print(f"respecting consent ({consent.mean():.0%} of customers):"
      f" {(yes & consent).sum()} contacts, ${exp_gain[yes & consent].sum():.0f}")
```
<!--output-->
```text
probability threshold: 0.49 | customers contacted: 1,322 (30%) | expected margin: $592
respecting consent (61% of customers): 806 contacts, $355
```


![Cumulative expected margin by share of customers contacted, in order of score. If the effect of the message is +10% of the probability, the maximum is reached with 30% of customers contacted; if the effect is a fixed gain of 3 points for everyone, every contact loses money.](figures/ch03-threshold-cost.png)

The numbers are instructive: **1,322 customers** (30%) are worth contacting, for an expected margin of **\$592**, and only **\$355** if we **respect the customers' consent** (61% have given it: we do not write to the others, whatever their score). That is modest, and it should be: a campaign at \$1.50 per customer does not make a fortune.

Above all, the result depends **entirely** on the assumption about the effect. If the effect were not proportional to the probability but **the same for everyone**, for example +3 points of probability, the gain of a contact would be $0.03 \times 30.82 - 1.50 = -0.58$ dollars: we would lose money on every customer, whatever the score. The model is the same, the decision is the opposite.

> 💡 **Intuition.** The score says **who will buy again**; it does not say **who will buy again because of the message**. The customers most likely to buy again (a probability of 80%) may well do so without hearing from us; those with a probability of 5% may not change their minds. Only an **experiment** (Volume III, section 2.2) answers the question of the effect: send the message to one half drawn at random, not to the other, and compare. The model then helps to **choose whom to include** in the experiment; the experiment says whether the campaign is worth it.

This is the limit of predictive analytics: it stops on the threshold of action. To cross that threshold, you need an experiment (or, failing that, explicit assumptions, like the ones above, presented **as assumptions**).

### 3.2.13 Reading a model without fooling yourself

The coefficients of a regression make you want to tell a story. The owner will ask: "What makes a customer come back?". Here is what we can say, and what we cannot.

- **What we can say**: customers who ordered often in the past year (+0.78 on the log-odds scale, per standard deviation of the logarithm of the number of orders) are clearly more likely to buy again within 90 days. This is an **association** observed on 3,605 customers, and a model built on it still ranked customers well one year later.
- **What we cannot say**: that **getting a customer to order more often** will make them come back. The model was not designed to estimate that; the number of orders mostly reflects **who the customer is** (a regular buyer), not **what was done to them**.
- **What to look at closely**: two coefficients whose sign is surprising. That of `l_amount_12m` is **negative** (−0.23), as if spending more meant buying again less. In fact, `l_orders_12m` and `l_amount_12m` are strongly related (Volume III, section 3.1.7: collinearity): once the number of orders is known, a higher amount mostly means **bigger orders**, not a more active customer. That of `l_recency` is **positive** (+0.19), as if waiting longer meant buying again more; taken alone, recency has the expected sign (−0.40): recent customers do come back more. In the full model, the counts over 3 and 12 months already carry that information. Never read one coefficient alone; read **the model**.

In reporting to the owner, honesty fits in a few sentences: "The model ranks customers by their probability of buying again within 90 days, with moderate quality (an AUC of 0.72, seven points better than sorting by recency). Customers who ordered often during the year are the most likely to come back. The model does not say what makes them come back, nor whether a message will change anything: for that, we need an experiment."

> ✅ **Key takeaways from case B.** Make the event precise (a **dated window**, not "lost"). Build the features from **the past only**, prefer **stable** features, split **by time**, judge from **three angles** (AUC, calibration, gain) against a baseline, hunt down **leakage**. Go from score to action with **costs**, **explicit assumptions** about the effect, and people's **consent**.

> 📒 **Practice.** Workbook, chapter 3: applications 3.4 and 3.5, exercises 3.6 to 3.8.


## 3.3 When to hand over to data science

An analyst's job is not to build every model. It is to **recognize the moment** when the problem goes beyond what simple, well-evaluated models can do, and to **prepare the handover** so that the data science team (or the service provider) starts from solid work rather than from scratch. This section answers three questions: *when* to hand over, *how* (the handover file), and *what becomes* of a model once it is in service.


### 3.3.1 The signs that a simple model is no longer enough

The temptation is to hand over **too early** ("it's AI, it's not my job") or **too late** ("let me add just one more variable"). Six signs help you decide.

| Sign | What it means | Example |
|---|---|---|
| **The expected gain is large** | one point of accuracy is worth a lot of money or avoided risk | a model that touches hundreds of thousands of customers a month |
| **The relationships are complicated** | interactions and thresholds that the regression does not capture | the risk depends on age **and** income **and** history in a nonlinear way |
| **The data are not tables** | text, images, sound, signals | classifying customer reviews, spotting a defect in a photo |
| **The volume or the frequency is high** | millions of rows, real-time decisions | scoring every online payment within a few milliseconds |
| **The control requirements are strong** | a model that is audited, validated by an independent team, documented | a model that decides on a loan or an insurance premium (chapter 4) |
| **The model must live a long time** | monitoring, retraining, versions, a designated person in charge | a forecast used every month by several teams |

And three signs that you should **not** hand over (or not yet): **the potential gain is small** compared with the baseline (section 3.3.2), **the decision cannot change** (section 3.1.3), or **the data are not reliable** (no algorithm repairs a badly defined target or a data leak).

> 💡 **Intuition.** Data science mostly adds **power** and **industrial rigor**. If your problem needs neither, the right model is the one you already have: a regression explained to the owner is worth more than a black box nobody can defend.

### 3.3.2 An honest test: the simple model against boosting

**Boosting** (for example LightGBM, a widely used library) is the family of models that often comes out on top in competitions on tabular data: it builds hundreds of small trees, each correcting the errors of the ones before. It captures thresholds and interactions by itself. The question: on our case B, **does it bring anything?** We compare it with logistic regression **on the same features, with the same split by time**, and we measure the gap with its uncertainty by a *bootstrap* (draws with replacement from the test customers).

```python
inst_tr, inst_te = O.snapshot(d, "2024-06-30"), O.snapshot(d, "2025-06-30")
y = inst_te["y"].values
fit_log = O.log_model().fit(inst_tr[O.VARS], inst_tr["y"])
fit_boo = O.boost_model().fit(inst_tr[O.VARS], inst_tr["y"])
p_log = fit_log.predict_proba(inst_te[O.VARS])[:, 1]
p_boo = fit_boo.predict_proba(inst_te[O.VARS])[:, 1]
rng = np.random.default_rng(0)
draws = (rng.integers(0, len(y), len(y)) for _ in range(500))
gaps = [roc_auc_score(y[i], p_log[i]) - roc_auc_score(y[i], p_boo[i]) for i in draws]
print(f"AUC logistic {roc_auc_score(y, p_log):.3f} | boosting {roc_auc_score(y, p_boo):.3f}")
print(f"gap (log − boost) {np.mean(gaps):+.3f}"
      f" [{np.percentile(gaps, 2.5):+.3f}, {np.percentile(gaps, 97.5):+.3f}]")
```
<!--output-->
```text
AUC logistic 0.724 | boosting 0.716
gap (log − boost) +0.008 [+0.001, +0.016]
```


Boosting does **no better**: 0.716 against 0.724, with a gap of 0.008 in favor of the regression, whose interval only just excludes zero. There is no complex structure to learn here: the built-in truth makes buying depend on a propensity specific to each customer (mostly related to frequency), which ten well-chosen features capture almost entirely. Handing over would have brought nothing but a maintenance cost. **In another context, the result can be reversed.** Here is a simulated example where the relationship is an **interaction**: the risk is high when two variables have the same sign, low when they have opposite signs.

```python
rng = np.random.default_rng(1)
x = rng.normal(size=(8000, 2))
prob = 1 / (1 + np.exp(-2.5 * x[:, 0] * x[:, 1]))      # the effect of x1 depends on the sign of x2
y_sim = (rng.random(8000) < prob).astype(int)
a, b = slice(0, 5000), slice(5000, None)
auc_l = roc_auc_score(y_sim[b], O.log_model().fit(x[a], y_sim[a]).predict_proba(x[b])[:, 1])
auc_b = roc_auc_score(y_sim[b], O.boost_model().fit(x[a], y_sim[a]).predict_proba(x[b])[:, 1])
print(f"AUC logistic regression: {auc_l:.2f} | boosting: {auc_b:.2f}")
```
<!--output-->
```text
AUC logistic regression: 0.51 | boosting: 0.83
```


Logistic regression does no better than chance (it looks for an **additive** effect of each variable, and there is none), while boosting finds the structure. **This is exactly the kind of situation that justifies handing over**: not "the problem is important", but "there is a relationship that the simple model cannot represent, and an honest test shows it".

> 🧭 **In practice.** Before handing over, run this test: **one simple model, one powerful model, same features, same split by time, gap with its interval.** If the powerful one wins by **less than one point of AUC**, do not hand over for that: look instead for better **features** (new information), which almost always do more than better algorithms.

### 3.3.3 The handover file

When you hand over, you deliver a **file**, not a notebook. It allows someone who did not follow the work to take it up, to criticize it, and to avoid repeating the mistakes already avoided. Here is the file for case B, heading by heading.

| Heading | Content for the "repurchase within 90 days" case |
|----------------|--------------------------------------------------|
| **Question and decision** | Which customers should we write to? Decision made once a quarter, by the owner. |
| **Population** | Customers with at least one order up to the cutoff date (3,605 on June 30, 2024; 4,409 on June 30, 2025). |
| **Target and window** | `y` = at least one order in the 90 days after the cutoff. Rate: 40.8% in 2024, 37.4% in 2025. "No repurchase" does not mean "lost customer" (40% come back between day 91 and day 184). |
| **Cutoff and split** | Training June 30, 2024, test June 30, 2025, same season. This test has already been looked at (choice of the ten features, comparison of models): the final verdict must come from another cutoff. |
| **Features** | Ten stable features (recency, orders over 12 and 3 months, amount over 12 months, average order, website share, categories, return rate, loyalty card, order rate). **Excluded on purpose**: total number of orders and age of the account (they age), anything read after the cutoff (leakage). |
| **Baselines and metrics** | Baseline: sorting by recency (AUC 0.655). Model: AUC 0.724; Brier 0.1986; 37% of buyers reached by contacting 20% of customers. |
| **What was tried** | Tree of depth 3 (0.710), boosting (0.716): no better than the regression on these data. |
| **Constraints** | Respect for consent (61% of customers); scores recomputed every quarter; can be explained to the owner. |
| **Success criteria** | AUC ≥ 0.76 on the cutoff of September 30, 2025; average gap between predicted probability and observed repurchases below 2 points; and a positive net margin in a randomized experiment on the campaign. |
| **Risks and limits** | Effect of the message **not measured**; season (the share of repurchases goes from 37% to 49% from one cutoff to another); possible new information (customer reviews, website browsing) not used. |

This file contains what the next team will look for first: the **target**, the **cutoff**, what has **already failed**, and the **criterion** that will say whether the work has succeeded. The success criteria are set **before** the work: otherwise, people adjust them to the result.

> ⚠️ **Pitfall.** A file that does not say what was tried makes people repeat the same attempts. A file that does not say what was **excluded** (and why) lets the leak back in. The "Features" heading is the most useful of the ten.

### 3.3.4 After going into service: drift and recalibration

A model is not an answer, it is a **measuring instrument**, and an instrument has to be checked. The world changes (season, offers, customers); the model stays frozen in the past it was trained on. Let us measure what happens to the model of section 3.2, trained on the June 2024 cutoff, when it is used at the following cutoffs. We compare it with a version that knows the **quarter of the cutoff** (a variable known in advance, trained on the first four quarterly cutoffs).

```python
S = O.panel(d)                          # one snapshot per quarter, end of 2023 to September 2025
frozen = O.log_model().fit(inst_tr[O.VARS], inst_tr["y"])              # trained once, in June 2024
tr4 = pd.concat([S[c] for c in O.CUTOFFS[:4]])                         # cutoffs up to September 2024
season = O.log_model().fit(O.with_season(tr4), tr4["y"].values)        # knows the quarter
for c in ["2024-12-31", "2025-03-31", "2025-06-30", "2025-09-30"]:
    s = S[c]
    pf = frozen.predict_proba(s[O.VARS])[:, 1]
    ps = season.predict_proba(O.with_season(s))[:, 1]
    print(c, f"| observed {s['y'].mean():.3f} | frozen {pf.mean():.3f}"
          f" | with season {ps.mean():.3f} | AUC of frozen {roc_auc_score(s['y'], pf):.3f}")
```
<!--output-->
```text
2024-12-31 | observed 0.379 | frozen 0.399 | with season 0.392 | AUC of frozen 0.727
2025-03-31 | observed 0.408 | frozen 0.396 | with season 0.420 | AUC of frozen 0.735
2025-06-30 | observed 0.374 | frozen 0.394 | with season 0.392 | AUC of frozen 0.724
2025-09-30 | observed 0.486 | frozen 0.392 | with season 0.504 | AUC of frozen 0.747
```


![Share of customers who buy again at each cutoff (observed), average probability announced by the frozen model, and by the model that knows the quarter. The AUC of the frozen model, shown at the bottom, stays stable.](figures/ch03-drift.png)

The frozen model announces about 39% or 40% of repurchases **on every date**, while reality swings between 37% and 49%: it misses the end-of-year rise (October to December), by nearly **ten points**. Yet its **AUC stays stable** (0.72 to 0.75): it still ranks customers just as well, but **it no longer states the right probability**. For a targeting campaign that uses only the order, this does no harm; for a cost calculation (which uses the probability, as in section 3.2.12), it is a direct error. The model that knows the quarter of the cutoff follows reality (50.4% announced for 48.6% observed from October to December).

Two remedies exist, and they can be combined. **Add the missing variable** (the season, here) when it is known in advance. **Recalibrate**: adjust the average level of the probabilities on the latest period whose results are known. But beware: **the results of a 90-day repurchase model are known only 90 days later**, so you can judge the model only with a quarter's delay. Hence a monitoring plan at two speeds.

| What | When | Alert threshold (to be set) | Action |
|---|---|---|---|
| **Distribution of the features** (mean, spread) compared with that of the training set | at each computation of the scores (right away) | a feature shifts by more than one standard deviation | look for the cause (new channel, change in the data) |
| **Average announced probability** against the observed share of repurchases | 90 days after each computation | gap of more than 3 points | recalibrate, or add a variable |
| **AUC** on the latest cutoff | same | drop of more than 0.03 | retrain |
| **Usefulness**: margin of the campaign (experiment) | after each campaign | net margin ≤ 0 | rethink the campaign, not the model |

> 🧭 **In practice.** Every model in service has **an owner** (a named person in charge), **a date of last training**, **a dashboard** of these four indicators, and **a rule** for switching it off. A model without an owner drifts in silence until the day someone notices that it has been making bad decisions for a year.

### 3.3.5 Model risk, ethics, and governance

Any model can **be wrong** and **be misused**: that is its **risk**. Three practices reduce it; they cost little, and they are a must as soon as the model touches important decisions (chapter 4).

1. **Document**: the handover file (section 3.3.3), kept up to date, with the date and version of the data.
2. **Have it validated by another pair of eyes**: someone else recomputes the AUC from the raw data and hunts for leaks. This "four-eyes" validation is the norm in banking and insurance.
3. **Limit its use**: write down what the model is for and what it is **not** for (here: choosing who receives a letter; not: refusing a service to a customer).

As soon as a model ranks **people**, an ethical question is added: *does the model treat some groups differently without a valid reason?* A simple audit, within an analyst's reach, is to compare, **group by group**, the repurchase rate, the announced probability, and the share of customers contacted. Let us do it by age band (a variable the model does **not** use):

```python
inst_te["band"] = pd.cut(inst_te["age"], [0, 34, 54, 120],
                         labels=["under 35", "35 to 54", "55 and over"])
inst_te["p"] = p_log
inst_te["contact"] = (0.10 * p_log * orders["margin"].mean() - 1.5 > 0)
g = inst_te.groupby("band", observed=True).agg(
    customers=("y", "size"), observed=("y", "mean"),
    announced=("p", "mean"), contacted=("contact", "mean"))
print(g.round(3).to_string())
```
<!--output-->
```text
             customers  observed  announced  contacted
band                                                  
under 35          1190     0.366      0.396      0.308
35 to 54          2301     0.383      0.395      0.296
55 and over        918     0.364      0.390      0.298
```


In all three bands, the model announces 39% to 40% of repurchases when 36% to 38% are observed: a slight overestimate, **the same everywhere**; and the share of customers contacted goes from 30% to 31%. We see no gap that would force us to revise the model. This check is **not a proof of fairness**: it looks at only one variable, through a few averages, and on simulated data. But it shows the right habit: **look at the groups before launching**, not after the first complaint. (The subject is treated in more depth in Series 1; chapter 12 of Volume III, on human resources, gives a case where it becomes delicate.)

> ⚠️ **Pitfall.** Removing a sensitive variable from the model is not enough to make it fair: other variables (the city, the buying channel) can carry a trace of it. This is why we **measure** the results by group, instead of assuming that "without the variable, there is no problem".

> ✅ **Key takeaways from section 3.3.** Hand over when the expected gain, the complexity of the relationships, the nature of the data, the volume, or the control requirements call for it, and when **an honest test** (simple model against boosting, with an interval) justifies it. Deliver a **handover file** (target, cutoff, excluded features, attempts, success criteria). A model in service is **monitored** at two speeds (inputs right away, results 90 days later), has **an owner**, and its effects on **groups** are looked at before launch.

> 📒 **Practice.** Workbook, chapter 3: applications 3.6 and 3.7, exercises 3.9 and 3.10.


## 3.4 ➕ Going further: AutoML and no-code ML tools

> 🧭 **Optional section.** Read it after section 3.3; it shows what these tools automate, how to write one in a few lines, and above all **how to read their leaderboard**.

**AutoML** ("automated" machine learning) and **no-code** ML tools promise to turn a table into a model in a few clicks: you point to the column to predict, the tool tries dozens of models and presents a ranking. They are useful, and an analyst will come across them. So you need to know **what they do**, **what they do not do**, and **how to read** what they announce.


### 3.4.1 What these tools automate, and what they leave

The division of labor between the tool and the analyst looks like this.

| They automate | They leave to the analyst |
|---|---|
| basic treatment of the features (missing values, encoding of categories) | **the question** and the definition of the **target** (section 3.2.6) |
| trying many algorithms and settings | the **cutoff date** and the **split by time** (section 3.2.8) |
| cross-validation and the **ranking** of the trials | the hunt for **data leakage** (section 3.2.11), which few tools detect |
| sometimes ensembles of models, a deployment (API) | the **cost of errors** and the **effect of the action** (section 3.2.12) |
| a report (feature importance, curves) | the **explanation** to the person who decides, **consent**, monitoring |

The tool saves **tuning time**; it replaces neither the framing of the problem nor the rigor of the evaluation. A tool that is given a badly defined target or a leaking feature will produce, very fast and very well, an unusable model. **No commercial AutoML or no-code ML product is run in this book**; names, screens, and settings change from one version to the next, and you should turn to the documentation of the tool you choose. What follows is done with scikit-learn, to understand the principle.

### 3.4.2 A mini-AutoML in a few lines

The heart of an AutoML comes down to three ideas: **a search space** (models and settings), **a validation** that scores each trial, **a ranking**. Let us write it for case B, with the good practices of section 3.2: the validation must be **temporal**.

We have **eight quarterly cutoffs** (end of 2023 to September 2025). The first six are used to learn and to choose; the seventh (June 30, 2025) is **set aside** for the final test, to be opened only once. (We already looked at it in section 3.2 when we chose the ten features; since the sixty trials all start from those same features, this does no harm to the comparison between them.) To score a trial without touching the test, we replay the past: we learn on the first three cutoffs and validate on the fourth, then learn on the first four and validate on the fifth, and so on (three folds).

```python
S = O.panel(d)
CUTS = O.CUTOFFS[:6]              # six cutoffs to learn; the seventh (June 2025) stays sealed

def validate(cfg, folds=(3, 4, 5)):
    aucs = []
    for k in folds:               # learn on the first k cutoffs, validate on the next one
        tr, va = pd.concat([S[c] for c in CUTS[:k]]), S[CUTS[k]]
        m = O.build_model(cfg).fit(O.with_season(tr), tr["y"].values)
        aucs.append(roc_auc_score(va["y"], m.predict_proba(O.with_season(va))[:, 1]))
    return np.mean(aucs), np.std(aucs, ddof=1)

cfgs = O.configurations(60)       # 60 random configurations: logistic, tree, boosting, forest
res = pd.DataFrame([{**c, "cv": v[0], "cv_sd": v[1]} for c in cfgs for v in [validate(c)]])
```

Each trial is scored by the **average AUC over the three folds** and by the standard deviation across folds. Here is the top of the leaderboard.

```python
best5 = res.sort_values("cv", ascending=False).head(5)
print(best5[["id", "family", "cv", "cv_sd"]].round(4).to_string(index=False))
```
<!--output-->
```text
 id   family     cv  cv_sd
 43   forest 0.7346 0.0065
 34   forest 0.7344 0.0065
 60   forest 0.7344 0.0064
 12 boosting 0.7343 0.0059
 29   forest 0.7341 0.0063
```

We then open the sealed test **once**, for **all** the configurations (an AutoML tool rarely shows you this). This is what you need to look at to judge whether the ranking is reliable.


```python
print(top.head(5)[["id", "family", "cv", "test"]].round(4).to_string(index=False))
print(res.groupby("family")[["cv", "test"]].max().round(4))
```
<!--output-->
```text
 id   family     cv   test
 43   forest 0.7346 0.7307
 34   forest 0.7344 0.7295
 60   forest 0.7344 0.7313
 12 boosting 0.7343 0.7322
 29   forest 0.7341 0.7301
              cv    test
family                  
boosting  0.7343  0.7322
forest    0.7346  0.7313
logistic  0.7313  0.7279
tree      0.7252  0.7269
```

### 3.4.3 The leaderboard trap

Two phenomena can be read in these outputs. They are the reason not to trust a tool's leaderboard blindly.

**1. The leaders are tied.** The validation scores of the eight best trials fit within 0.0007 of AUC, while the standard deviation **across folds** of a single trial is about 0.006: the gaps between them are nearly **ten times smaller** than the noise. Their order is not information: the winner of the validation comes **sixteenth out of sixty** on the test, and the best on the test was only fourth in the validation. The validation knows how to **separate the good from the bad** (the order of the sixty trials is similar from one evaluation to the other, with a rank correlation of 0.87), but not **the good from one another**. On the test, the best of each family (regression, tree, boosting, forest) are within 0.005 of AUC of each other. The **family** matters little, the **tuning** matters little: what mattered was the features (section 3.3.2).

**2. The more you try, the more the winner is flattered.** Even when nothing really differs, the best of a hundred trials is the one that had **the most luck** on the validation set, and its score there is therefore too good. To measure this effect, let us create 200 logistic regressions that differ only in their subset of features and their regularization, and follow, over 200 random draws of a validation set (for each of two sizes, 500 and 4,000 customers), the gap between the **winner's score on the validation set** and its score **on all the other customers**.

```python
P, y_te = O.logistic_variants(S)          # 200 variants, scores on the test cutoff
opt = O.optimism(P, y_te)                 # the winner's AUC on the validation set minus on the rest
gap = opt.pivot(index="candidates", columns="validation", values="gap").mul(100).round(2)
print(gap.rename(columns=lambda c: f"{c} customers"))
```
<!--output-->
```text
validation  500 customers  4000 customers
candidates                               
1                   -0.01           -0.08
5                    0.56            0.01
20                   0.66            0.01
60                   1.03            0.11
200                  1.17            0.21
```


![Left, the top eight trials of the mini-AutoML: their validation scores are tied (the bar is the standard deviation across folds) and do not reproduce their order on the test. Right, the gap between the winner's score on the validation set and on the rest: it grows with the number of trials and shrinks with the size of the validation set.](figures/ch03-leaderboard.png)

With a validation set of **500 customers**, the winner among 200 trials is flattered by about **1.2 points of AUC**, more than twice the gap between the best of the model families (0.5 points); with 4,000 customers, it is only 0.2 points. This is the **winner's curse**: we select what was lucky, then mistake luck for talent. There are three ways to fight it.

- **Set a test aside, and open it only once**, as here (the seventh cutoff). Every time you consult it in order to choose, it becomes a second validation set.
- **Validate on a lot of data**, preferably over several periods (here, three temporal folds); validation on a small sample is fragile.
- **Choose the simplest model among those within one standard deviation of the best** (the "one-standard-deviation rule"). Here, logistic regression is 0.003 of AUC behind the best, whose standard deviation is 0.0065: we choose it. (The classic, stricter version divides this standard deviation by the square root of the number of folds, which gives 0.004; the regression passes that too.) It loses 0.003 of AUC on the test, but it can be explained, maintained, and monitored.

> ⚠️ **Pitfall.** A leaderboard that shows "best model: 0.7346" to four decimals gives an **illusion of precision**. Without the standard deviation across folds or an interval, you do not know whether the lead over the next one means anything. If the tool does not show them, compute them; if it does not let you compute them, be wary of its rankings.

### 3.4.4 Evaluating a no-code tool

A no-code tool is often the right choice: it avoids writing code that nobody will maintain, and it delivers reasonable models. Evaluate it with the same questions as those of the handover file, adapted to the tool.

1. **How does it split the data?** At random (a risk of optimism as soon as time matters) or by time? Can you **set** the cutoff date?
2. **Can you exclude features?** Does it flag suspicious ones (a feature that "predicts" almost perfectly is a likely leak)?
3. **Which metric does it optimize?** The one of the decision (gain in dollars, recall at 20%) or a generic metric?
4. **Are the probabilities calibrated?** If not, you cannot use them in a cost calculation.
5. **What does it show of the uncertainty?** Standard deviation across folds, an interval, or nothing.
6. **Can the result be reproduced** (seed, versions, export of the model)? A result that changes with every run cannot be documented.
7. **Where do the data go?** A hosted tool receives the company's data: confidentiality, people's consent, location of the data.
8. **How does it monitor the model once it is in service?**

> ✅ **Key takeaways from section 3.4.** An AutoML automates **the tuning**, not the framing of the problem nor the rigor of the evaluation. Its leaderboard is **noisy**: the best are often tied, and **the more you try, the more the winner is flattered**. Keep a **sealed test**, validate **over time** on a lot of data, and choose **the simplest among the best**.

> 📒 **Practice.** Workbook, chapter 3: application 3.8, exercises 3.11 and 3.12.


## Chapter 3 summary

The chapter started from two questions asked by the owner ("how many orders in January?", "which customers will probably never come back?") and built, for each of them, a simple model, judged honestly, and tied to a decision.

| Section | What you should take away |
|----------------|------------------------------------------------------------|
| **3.1 What predictive analytics brings** | There are four kinds of questions (describe, diagnose, **predict**, prescribe). **Predicting, explaining, deciding** are three separate uses. The **value** of a forecast is the decision it changes, **in dollars**; the decision is made with its **range**. Use only what is **known on the date of the forecast**, and beat a **seasonal naive baseline**. |
| **3.2 Simple predictive models** | **Case A**: baselines (naive, seasonal, seasonal × growth, Holt-Winters), then a **Poisson** regression that knows the calendar; evaluation by **rolling origin** (MAE, MAPE, bias, at several horizons); a forecast of January 2026 with a range and two scenarios. **Case B**: a **dated target**, features from **the past** that are **stable**, a split **by time**, logistic regression and decision tree; **AUC, calibration, gain**; **data leakage** (+7 points of AUC for nothing); choosing whom to contact **according to the costs** and **consent**, without confusing "who will buy again" with "who will buy again because of the message". |
| **3.3 When to hand over** | Six signs for handing over, three against; an **honest test** (simple model against boosting, with an interval); the **handover file**; **drift** (the AUC holds, the probabilities come loose with the season); monitoring at two speeds; **model risk**, **four-eyes validation**, the **audit by group**. |
| **3.4 ➕ AutoML and no-code** | AutoML automates the **tuning**, not the framing or the evaluation. A **mini-AutoML** in about ten lines; the leaders of the ranking are **tied**; **the more you try, the more the winner is flattered**; sealed test, temporal validation, one-standard-deviation rule; eight questions to ask of a tool. |

## Five ideas to keep

> 💡 **The five ideas.**
> 1. **The decision first.** A forecast is judged by what it changes, in dollars, with its range.
> 2. **Know only the past.** Features computed at the cutoff date, a split by time, the hunt for leaks: this is the discipline that makes a prediction credible.
> 3. **Always a baseline.** A model is worth only what it gains over a simple rule, with its uncertainty.
> 4. **Predicting is not deciding.** A score says who will buy again, not who will buy again because of a message: only an experiment measures the effect.
> 5. **A model is monitored.** It has an owner, a file, drift indicators; and when it touches people, their consent and a look at the results by group.

## On to chapter 4

Chapter 4 meets these ideas again in two industries that live by predicting risk, **insurance** and **lending**: claims to reserve for, loans to track, alerts to trigger. The same reflexes (dated target, baseline, split by time, calibration, monitoring, four-eyes validation) are **mandatory** there, rather than merely recommended.

> 📒 **Practice.** Workbook, chapter 3: applications 3.1 to 3.8, exercises 3.1 to 3.12.
