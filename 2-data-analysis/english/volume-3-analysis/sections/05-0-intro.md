# Chapter 5: Time Series and Trend Analysis

> "A rising curve is good news only if you know how much it would have risen without the season."

The owner comes in with two questions that look alike and have nothing in common. The first: "**Are my sales really growing, beyond the season?**" Every year, December is the best month and February the worst, so comparing the current month with the previous one teaches almost nothing. The second: "**How much are we going to sell next December?**" The owner has to order products, plan staff, and negotiate storage space: for all that, a number is needed, and above all an idea of **how far off that number can be**.

Both questions belong to the analysis of **time series**, that is, measurements repeated at regular intervals: the revenue of each day, each week, each month. What makes them special is that **order matters**: we cannot shuffle the rows as we would with customers, because neighboring values look alike (a Monday looks like the previous Monday, a December like the December before) and because the future resembles the past only in certain ways.

## The path through this chapter

- **5.1 Trends and seasonality**: we learn to **decompose** a series into a trend (where are we going?), a season (what repeats), and a residual (what is left), to compare honestly with the same period last year, to compute seasonal indices by hand, to take the calendar into account, and to spot breaks and incidents before they distort the analysis.
- **5.2 Moving averages and simple forecasts**: we smooth a series, build baseline forecasts (naive, seasonal, exponential smoothing), and above all learn to **evaluate them honestly**, on data the model has not seen, with error measures whose flaws we know.
- **5.3 ➕ Seasonality and forecasting for planning**: regression with indicator variables, the seasonal ARIMA model (in one page), forecasting by channel and for the total, the effect of the horizon, "with or without a promotion" scenarios, and turning a forecast into decisions about stock and staff.
- **Chapter summary**: what we answer the owner, with the numbers.

> 🧭 **Core path.** Sections 5.1 and 5.2 are enough to answer the first question and to produce a forecast you can defend. Section 5.3 (optional) deals with planning.

## The chapter's data

> 📦 **The data.** The chapter's series is `daily_activity.csv`: **1,096 days** (from January 1, 2023 to December 31, 2025) with the number of orders and the shop's **revenue with tax** (prices include sales tax, as everywhere in this series; the Shop, Website, and Social channels are added together), the temperature, the rain, a promotion indicator, and the day's advertising spend. A variant, `daily_incidents.csv`, contains the same days with **injected incidents** (a website outage, an entry error, a duplicated day…): we use it in 5.1.8. The data are **simulated** and the **built-in truth** is known: demand grows by 6% a year, the season follows a fixed monthly profile, Saturday sells more than Sunday, a promotion increases orders by 18%, and prices went up by 3% on January 1, 2025. We will reveal it as the chapter goes along, to measure what the analysis recovers and what it misses.

```python hide
import sys, os, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np, pandas as pd
import statsmodels.api as sm, statsmodels.formula.api as smf
import tools_ch05 as O
import fig_ch05 as FG

def fmt(x, nd=1):
    """number with a comma for thousands and a decimal point"""
    return f"{x:,.{nd}f}"

def NUM(key, value):
    print("NUM", key, value)

j, m = O.load()
a = j["revenue"].groupby(j.index.year).sum()
NUM("n_days", len(j)); NUM("rev2023", fmt(a[2023], 0)); NUM("rev2024", fmt(a[2024], 0)); NUM("rev2025", fmt(a[2025], 0))
NUM("chg24", fmt((a[2024] / a[2023] - 1) * 100)); NUM("chg25", fmt((a[2025] / a[2024] - 1) * 100))
NUM("n_months", len(m)); NUM("mom_dec", fmt((m["2024-12-01"] / m["2024-11-01"] - 1) * 100))
FG.years(m)
```
<!--output-->
```text
NUM n_days 1096
NUM rev2023 1,138,932
NUM rev2024 1,189,461
NUM rev2025 1,324,764
NUM chg24 4.4
NUM chg25 11.4
NUM n_months 36
NUM mom_dec 19.4
figure: ch05-years.png
```

Before any calculation, **let us look at the series**. The three years of monthly revenue, overlaid, already tell most of the story.

![Monthly revenue of the three years, overlaid: the season repeats from one year to the next, and each year stands, overall, higher than the one before.](figures/ch05-years.png)

Annual revenue goes from \$1,138,932 in 2023 to \$1,189,461 in 2024 (**+4.4%**), then to \$1,324,764 in 2025 (**+11.4%**). But the year is made of twelve very unequal months, and the growth visible to the eye in the figure mixes three things: an underlying **trend**, a **season** that comes back every year, and **noise**. Untangling these three components is the whole purpose of the next section.

> ⚠️ **A pitfall to start with.** Two numbers look like an answer: "+11.4% in 2025" and "December: +19.4% compared with November" (in 2024). The first compares periods **of the same kind** (two full years); the second compares two months that the season alone is enough to set apart. Knowing which one is information and which one is an artifact of the calendar is the central skill of this chapter.
