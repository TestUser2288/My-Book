## 4.4 ➕ Going further: funnel, retention, and cohort tables

> 🧭 **Supplementary section.** Two tables found in almost every customer report: the **funnel**, which says *where you lose* a site's visitors before they buy, and the **cohort matrix**, which says *how many come back*. The section teaches you to read them on the shop's data, then to **present** them to someone who has no time to decipher them.

```python hide
import sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np, pandas as pd
import tools_ch04 as O
T = O.load()
customers, orders, lines, sessions = T["customers"], T["orders"], T["lines"], T["sessions"]
```

### 4.4.1 The website's conversion funnel

A **funnel** describes a series of steps people go through to buy, with, at each step, the share of those who move on to the next. For the shop's website, the 2025 data (`web_sessions`) record four steps: the **session** (a visit), **adding to the cart**, **starting the checkout**, and the **order**. Each row of the file is a session; the three step columns are 1 if the session reached the step.

```python
e = O.funnel(sessions)
print(e[["sessions", "add_to_cart", "checkout_started", "ordered"]].to_string(index=False))
step_rates = e[["cart_rate", "checkout_rate", "order_rate", "conversion"]] * 100
print(step_rates.round(1).to_string(index=False))
```
<!--output-->
```text
 sessions  add_to_cart  checkout_started  ordered
   127022        18116             10358     6078
 cart_rate  checkout_rate  order_rate  conversion
      14.3           57.2        58.7         4.8
```

You read the funnel in two stages. First the **counts**: out of 127,022 sessions, 18,116 add an item to the cart, 10,358 start the checkout, and 6,078 order. Then the **rates of passage between two consecutive steps**: 14.3% of sessions add to the cart, 57.2% of carts reach the checkout, and 58.7% of the checkouts started are completed. The **overall conversion** is the product of the three: 4.8% of sessions end in an order ($0.143\times0.572\times0.587\approx0.048$).

Where is the "bottleneck"? Two readings give two answers, and you need to tell them apart.

- In **proportion**, the biggest loss is at the first step: 85.7% of sessions add nothing to the cart. But many of these visitors did not mean to buy (they were browsing, comparing, looking up opening hours): losing a visitor who did not want to buy is not a loss.
- On the side of the **motivated customers**, you look at the steps where the **intention to buy has been shown**: 7,758 carts do not reach the checkout, and 4,280 checkouts started are not completed. These are customers who wanted to buy and gave up: **cart and checkout abandonment**. Recovering them often pays more than persuading a casual visitor to fill a cart.

> ⚠️ **A funnel counts sessions, not people.** Someone who fills a cart on their phone and pays the next day on their computer shows up as one abandoned session and one converted session without a cart. The step rates are therefore **approximate**, and should only be read **in comparison** (between sources, between devices, between weeks), never as absolute truths. Likewise, the funnel assumes an order that customers do not always follow (you can pay without seeing the cart if you use a direct link).

### 4.4.2 The funnel by source

The real power of a funnel appears when you **break it down**. Do the rates differ by source of the visit (direct, search engine, paid advertising, email, social media, referring site)?

```python hide-code
src = O.funnel(sessions, "source").sort_values("conversion", ascending=False)
shown = src[["sessions", "ordered"]].copy()
for c, n in [("cart_rate", "cart %"), ("checkout_rate", "checkout %"), ("order_rate", "order %"), ("conversion", "conversion %")]:
    shown[n] = (src[c] * 100).round(1)
print(shown.to_string())
assert [int(x) for x in src["sessions"]] == [8892, 35566, 43187, 6351, 17783, 15243] and [round(x * 100, 1) for x in src["conversion"]] == [8.7, 6.9, 4.0, 3.8, 3.0, 2.2]
```
<!--output-->
```text
          sessions  ordered  cart %  checkout %  order %  conversion %
source                                                                
email         8892      772    17.8        68.6     71.0           8.7
direct       35566     2467    16.5        62.5     67.0           6.9
organic      43187     1736    13.4        55.0     54.4           4.0
referral      6351      239    12.6        56.1     53.2           3.8
paid         17783      535    12.6        49.8     48.0           3.0
social       15243      329    11.9        46.3     39.3           2.2
```

```python hide
O.fig_funnel(src)
```
<!--output-->
```text
figure: ch04-funnel.png
```

![Rate of passage at each step of the funnel, by source of the session; the overall conversion is shown next to the name of the source.](figures/ch04-funnel.png)

The contrast is sharp: a session that comes from an **email** turns into an order in **8.7%** of cases, a session that comes from **social media** in **2.2%**, four times less. These conversions carry an uncertainty: for social media, 329 orders out of 15,243 sessions give a confidence interval from 1.9% to 2.4%; for email, from 8.1% to 9.3%: the two intervals are very far apart, so the difference is not noise.

More interesting than the overall gap is the **profile**: visitors from social media stand out less at the first step (11.9% add to the cart, against 17.8% for email) than at the last two: **only 39%** of those who start the checkout complete it (against 71% for email). It is not the same problem: email reaches people who know the shop, while social media bring curious visitors who stop when it is time to take out their card. A conclusion of this kind triggers a **hypothesis** (shipping costs discovered late? a checkout poorly suited to mobile?) to be tested, not a certainty.

> 🧪 **A result that is not there.** You might think that **mobile** converts worse than desktop: it is a common assumption. Here, the three devices convert almost equally: 4.8% on mobile, 4.7% on desktop, 4.8% on tablet (with almost identical step rates). Finding no gap is a result: in these data, **conversion does not vary with the device**; it varies with the source.

```python hide
dev = O.funnel(sessions, "device")
assert [round(x * 100, 1) for x in dev.loc[["mobile", "desktop", "tablet"], "conversion"]] == [4.8, 4.7, 4.8]
lo, hi = O.proportion_ci(329, 15243); lo2, hi2 = O.proportion_ci(772, 8892)
assert (round(lo * 100, 1), round(hi * 100, 1), round(lo2 * 100, 1), round(hi2 * 100, 1)) == (1.9, 2.4, 8.1, 9.3)
assert (18116 - 10358, 10358 - 6078, 127022 - 18116) == (7758, 4280, 108906) and round((1 - 18116 / 127022) * 100, 1) == 85.7
```

> 🧪 **The built-in truth.** The data were made with conversions of 9% for email, 7% for direct, 4% for organic search, 3.5% for referring sites, 3% for paid advertising, and 2% for social media: the funnel recovers them to within a few tenths of a point (referring sites: 3.8% observed for 3.5% built in, an ordinary gap with 6,351 sessions). Only the overall conversion was set by source: sessions without an order behave the same way everywhere, and the gaps between steps follow mechanically. The checkout hypothesis suggested by the profile would therefore be a false trail here: one more reason to test. One limit to keep in mind: the visitors who come through email are almost all **already customers** (15% new visitors, against 55% for the other sources): in a real shop, their good conversion would partly reflect **who they are**, not only the channel.

### 4.4.3 Presenting a cohort table

The matrix of section 4.2 is a working tool; to **present** the result, you have to rework it. A few simple rules make it readable in ten seconds.

1. **A rectangle rather than a triangle.** Show only the cohorts and ages **observed for all**: here, eight cohorts (from 2023 to 2024) over five quarters, since the most recent one, that of the last quarter of 2024, has not lived through more. This removes the empty cells, and the right-hand columns that rest on one or two cohorts.
2. **A single color scale, starting at a reasonable value**, and **numbers in the cells**: the color gives the overall impression, the number lets the reader check.
3. **The size next to each cohort**: readers must be able to judge whether a cell rests on 40 customers or on 400.
4. **A row of averages**, which sums up what the matrix has to say.
5. **The sign-up column set apart**: the entry quarter is partial, so say so.
6. **A title that says what is measured** ("customers who ordered, in % of the cohort"), not "retention matrix".

```python hide
sizes, rates, revenue_per_customer = O.cohort_matrix(customers, orders, freq="Q")
sub = rates.iloc[:8, :5] * 100
O.fig_cohorts_presentable(rates, sizes)
assert [round(x, 1) for x in sub.mean().values] == [27.2, 35.4, 36.3, 37.8, 36.6] and not sub.isna().any().any()
```
<!--output-->
```text
figure: ch04-cohorts-presentable.png
```

![Presentable version of the retention matrix: eight cohorts signed up from 2023 to 2024, five quarters each, with the sizes and the average by quarter.](figures/ch04-cohorts-presentable.png)

### 4.4.4 What to write under the table

A table alone is a riddle; **the few sentences that go with it** are the analysis. They say what you see, what it means, and what it does not let you say. For the matrix above:

> *Over eight cohorts of 2023 and 2024 (149 to 188 customers each), the share of customers who order each quarter settles between 35 and 38% from the quarter after sign-up, and does not fall over the three quarters that follow. The sign-up quarter (27%) is partial. The gaps between cells, of the order of ten points, stay within the statistical noise expected for cohorts of 150 to 190 customers, and the fourth-quarter peak comes from the holiday season, not from an age effect. This table does not say why customers stay so active: it cannot separate the quality of the offer from the kind of customers recruited.*

These sentences follow a grammar you can reuse: **the fact** (with its numbers and sizes), **the reading** (what it means, once the known artifacts are set aside: partial quarter, season), **the limit** (what cannot be concluded). Note that the limit is the most important part: it is what keeps people from taking an observed correlation for an explanation.

Three presentation mistakes come up often: showing the **full triangle** without warning that the right-hand cells rest on few cohorts; presenting an **average of cohorts of different ages** as an overall retention rate; and concluding that there is a **trend** from cohorts of 40 people.

> ✅ **Key takeaways.** A **funnel** is read through counts, step rates, and **comparisons** (source, device, period): the losses that matter are those of customers who wanted to buy. A **cohort matrix** is presented as an observed rectangle, with sizes, averages, and three parts of text (the fact, the reading, the limit). In both cases, show the **uncertainty** and say what the table does not prove.

> 📒 **Practice.** Workbook, chapter 4: application 4.8, exercises 4.11 and 4.12.
