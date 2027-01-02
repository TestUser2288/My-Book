## 3.1 What predictive analytics brings

Before building anything, you need to know **what a forecast is for**. This section sets out the vocabulary (four kinds of questions), separates three verbs that are constantly confused (predict, explain, decide), shows in dollars **what a good forecast is worth**, then lays down the rules of the game: the horizon, the freshness of the data, and the **naive baseline** to beat.

```python hide
import os, sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import tools_ch03 as O
import figs_ch03 as F
F.fig_four_questions()
```
<!--output-->
```text
figure: ch03-four-questions.png
```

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

```python hide
assert round((np.exp(mod.params["promo_active"]) - 1) * 100, 1) == 18.9 and round((np.exp(mod.params["t"]) - 1) * 100, 1) == 6.5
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

```python hide
R = O.rolling_origins(d)
r = R[R["h"] == 1]
```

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

```python hide
ct = {k: cost(r[k], r["actual"]).sum() for k in ["naive (previous month)", "seasonal × growth", "Poisson regression"]}
cm = cost(r["Poisson regression"] * 1.03, r["actual"]).sum()
assert [round(v) for v in ct.values()] == [20872, 5732, 4004] and round(cm) == 1650
errs = (r["actual"] / r["Poisson regression"] - 1)
assert round(errs.quantile(0.75) * 100, 1) == 3.2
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

```python hide
assert round(t["err. naive"].mean(), 1) == 212.8 and round(t["err. season"].mean(), 1) == 110.3
gain_ref = 1 - t["err. season"].mean() / t["err. naive"].mean()
assert round(gain_ref * 100) == 48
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
