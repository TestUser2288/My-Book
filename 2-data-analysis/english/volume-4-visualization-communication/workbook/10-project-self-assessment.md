# Volume project and self-assessment — exercises and applications

> 🧭 This chapter of the workbook closes Volume IV. It contains **the volume project**: starting from a vague request, design **a one-page dashboard** and **a short presentation** for a precise decision (what should we do about the carriers before December?); then the **self-assessment** (forty questions). It needs no new ideas: each step relies on a chapter of the book. All the charts are produced by the code; no dashboard or presentation software is run (the mock-ups are drawn with matplotlib).

## Volume project

### P.1 The request, and its translation into a question

The logistics manager writes to you: "*Customers are complaining about late deliveries, especially at the end of the year. Can you make me a dashboard? And the owner would like us to talk about it on Monday.*" This is a **vague** request: "dashboard" is a solution, not a need. You hold a short interview (book, 5.3) and turn it into a **scoping sheet**:

| Item | Answer |
|---|---|
| Who decides, and what? | The owner, with the logistics manager: should we **reduce the share of the carrier that is late most often, before next December**? |
| Which testable question? | If we move Carrier C's parcels to Carrier A, by **how much** does the share of late deliveries fall, and at what **cost**? |
| Who will read the dashboard, and when? | The logistics manager, **every Monday**, in less than **five seconds** to know whether the situation is normal. |
| Main metric | Share of deliveries **on time** (total delivery time no longer than the promised 6 days). |
| What we do not know | Whether Carrier A can absorb C's parcels (one parcel in five, which adds nearly half of A's own volume) **without getting worse**; the real cost per parcel. |

> ✅ **Key takeaways.** A deliverable is commissioned by a **decision**, not by a tool. Writing the question and the scoping sheet **before** you draw anything is what keeps you from producing a beautiful dashboard that nobody uses.

The rest follows eight steps, each relying on a chapter of the book:

| Step | Question | Chapter of the book |
|---|---|---|
| P.2 The numbers | Which metrics, calculated only once? | Volume III, 6 |
| P.3 Choosing the charts | Which chart for which question? | 1.1 |
| P.4 The dashboard | How do we organize it on one page? | 1.2, 2.3 |
| P.5 The checks | Is it readable, accessible, honest? | 1.3, 1.4 |
| P.6 The scenario | What happens if we move the parcels? | Volume III, 13 |
| P.7 The story | Which sequence, in five slides? | 4.1, 4.3 |
| P.8 The text | The five-line message and the expected questions | 4.2, 5.2 |
| P.9 The critique | What does this not say? | 5.2 |

> 📦 **The data.** `data/deliveries.csv` (19,420 delivered orders from the Website and Social channels, 2023–2025: carrier, dates, delays, damaged parcels). They are **simulated**; the costs used below are **assumptions**, labeled as such.

### P.2 Step 1: the numbers, calculated only once

We calculate all the metrics **once**, so that the dashboard, the text, and the presentation give the same numbers (Volume III, 6.1).

```python
import sys
sys.path.insert(0, "build")
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from style import setup, BLUE, ORANGE, AQUA, VIOLET, RED, MUTED, INK, INK2
setup()

dlv = pd.read_csv("data/deliveries.csv", parse_dates=["order_date", "delivery_date"])
dlv["year"], dlv["month"] = dlv["order_date"].dt.year, dlv["order_date"].dt.month
dlv["week"] = dlv["order_date"].dt.to_period("W-SUN").dt.start_time        # weeks run Monday to Sunday
dlv["days"] = (dlv["delivery_date"] - dlv["order_date"]).dt.days
d25 = dlv[dlv["year"] == 2025]

def wilson(k, n, z=1.96):                                                  # 95% interval of a proportion
    p = k / n
    c = (p + z ** 2 / (2 * n)) / (1 + z ** 2 / n)
    h = z * np.sqrt(p * (1 - p) / n + z ** 2 / (4 * n ** 2)) / (1 + z ** 2 / n)
    return c - h, c + h

by_carrier = d25.groupby("carrier").agg(parcels=("late", "size"), late=("late", "sum"),
                                        damaged=("damaged", "sum"))
by_carrier["late_rate"] = by_carrier["late"] / by_carrier["parcels"]
by_carrier[["low", "high"]] = [wilson(k, n)
                                 for k, n in zip(by_carrier["late"], by_carrier["parcels"])]
print(by_carrier.round(3))
print(f"on time in 2025: {1 - d25['late'].mean():.1%}",
      f"| in December: {1 - d25[d25['month'] == 12]['late'].mean():.1%}")
```
<!--output-->
```text
           parcels  late  damaged  late_rate    low   high
carrier                                                   
Carrier A     3363   516       32      0.153  0.142  0.166
Carrier B     2663   704       41      0.264  0.248  0.281
Carrier C     1478   771       62      0.522  0.496  0.547
on time in 2025: 73.5% | in December: 46.0%
```

**Reading the result.** In 2025, 73.5% of deliveries arrive on time, but only 46.0% in December. Carrier C is late in 52% of cases (interval from 49.6% to 54.7%), B in 26%, and A in 15%: the intervals do not overlap, and the ranking is clear.

### P.3 Step 2: choosing the charts

You start from **the question**, not from the chart (book, 1.1): each question calls for a form.

| The manager's question | Form chosen | Why |
|---|---|---|
| Is this week normal? | **Key number** next to its baseline | Read in one second |
| Is the situation getting worse? | Weekly **line** with control limits | Change over time; the noise is shown |
| Which carrier is the problem? | Sorted **bars** with confidence intervals | Comparison of categories; the uncertainty is visible |
| Is it worse in December, for everyone? | **Small multiples** (carriers × months) | Comparison on a common scale |

A pie chart (each carrier's share of parcels) or a 3D heatmap would have answered **none** of these questions.

### P.4 Step 3: the one-page dashboard

We put the visuals together on **one page**, with the most important at the top left, a title that states the conclusion, direct labels, and the book's palette (book, 2.3).

```python hide
def dashboard_figure(d25, d24, by_carrier):
    import matplotlib.dates as mdates
    fig = plt.figure(figsize=(11, 7.6))
    gs = fig.add_gridspec(3, 6, height_ratios=[0.75, 1.6, 1.6], hspace=0.48, wspace=1.0, left=0.045, right=0.985, top=0.93, bottom=0.095)
    fig.suptitle("Deliveries in 2025: one parcel in four arrives late, and things get worse in December", x=0.01, y=0.985, ha="left", fontsize=13, weight="bold", color=INK)
    wk = d25.groupby("week")["late"].agg(["mean", "size"])
    ref = wk["mean"].iloc[:44].mean(); sd = np.sqrt(ref * (1 - ref) / wk["size"].iloc[:44].mean())
    on_time = lambda t: f"{(1 - t['late'].mean()) * 100:.0f}%"
    damaged = lambda t: f"{t['damaged'].mean() * 100:.1f}%"
    dec25, dec24 = d25[d25["month"] == 12], d24[d24["month"] == 12]
    # key numbers: each one with its baseline
    keys = [("On time, week of Dec. 22", on_time(d25[d25["week"] == "2025-12-22"]), f"usual: {(1 - ref) * 100:.0f}%", RED),
            ("On time, December", on_time(dec25), f"December 2024: {on_time(dec24)}", RED),
            ("On time, full year", on_time(d25), f"2024: {on_time(d24)}", INK),
            ("Median delivery time", f"{d25['days'].median():.0f} days", "promised: 6 days", INK),
            ("Damaged parcels", damaged(d25), f"2024: {damaged(d24)}", INK)]
    top = gs[0, :].subgridspec(1, 5)
    for i, (lab, val, comp, col) in enumerate(keys):
        ax = fig.add_subplot(top[0, i]); ax.axis("off"); ax.set_xlim(0, 1); ax.set_ylim(0, 1)
        ax.text(0, 0.92, lab, fontsize=9, color=INK2); ax.text(0, 0.38, val, fontsize=23, weight="bold", color=col); ax.text(0, 0.08, comp, fontsize=9, color=INK2)
    # weekly line with limits
    ax = fig.add_subplot(gs[1, :3])
    ax.axhspan((ref - 3 * sd) * 100, (ref + 3 * sd) * 100, color=MUTED, alpha=0.15, lw=0); ax.axhline(ref * 100, color=MUTED, lw=0.8)
    ax.plot(wk.index, wk["mean"] * 100, color=BLUE, lw=1.6); ax.set_ylim(0, 70)
    ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[1, 4, 7, 10])); ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    ax.set_title("Share of late deliveries, by week (%)", loc="left", fontsize=10)
    ax.text(wk.index[-6], 57, "December", color=INK, fontsize=9, ha="right"); ax.text(wk.index[0], (ref + 3 * sd) * 100 + 1.5, "ordinary variation", color=INK2, fontsize=8.5)
    # bars with intervals
    ax = fig.add_subplot(gs[1, 3:])
    pt = by_carrier.sort_values("late_rate"); y = np.arange(len(pt))
    ax.barh(y, pt["late_rate"] * 100, color=[MUTED, MUTED, RED], xerr=[(pt["late_rate"] - pt["low"]) * 100, (pt["high"] - pt["late_rate"]) * 100], error_kw={"lw": 1})
    ax.set_yticks(y); ax.set_yticklabels([t.replace("Carrier ", "") for t in pt.index]); ax.set_title("Late deliveries by carrier, 2025 (%, with 95% interval)", loc="left", fontsize=10)
    for yy, v, h in zip(y, pt["late_rate"] * 100, pt["high"] * 100):
        ax.text(h + 1.5, yy, f"{v:.0f}%", va="center", fontsize=9, color=INK)
    ax.set_xlim(0, 65); ax.grid(axis="y", visible=False)
    # small multiples
    for i, t in enumerate(sorted(d25["carrier"].unique())):
        ax = fig.add_subplot(gs[2, 2 * i:2 * i + 2])
        m = d25[d25["carrier"] == t].groupby("month")["late"].mean() * 100
        ax.bar(m.index, m.values, color=[RED if k == 12 else MUTED for k in m.index]); ax.set_ylim(0, 100); ax.set_title(f"{t}: late deliveries by month (%)", loc="left", fontsize=9)
        ax.text(12.4, m[12] + 2, f"{m[12]:.0f}%", ha="right", fontsize=9, color=INK)
        ax.set_xticks([1, 6, 12]); ax.set_xticklabels(["Jan.", "June", "Dec."]); ax.grid(axis="x", visible=False)
    fig.text(0.01, 0.01, "Source: 2025 deliveries (simulated data). Late: total delivery time over 6 days. Gray band: ordinary variation (±3 standard deviations).", fontsize=8, color=INK2)
    return fig
```

The function that draws the page (about forty lines of matplotlib: five key numbers with their baselines, a line, bars with intervals, three small multiples) is in the workbook's code; calling it produces the figure.

```python hide
fig = dashboard_figure(d25, dlv[dlv["year"] == 2024], by_carrier)
fig.savefig("figures/ch10-dashboard.png", dpi=200, bbox_inches="tight"); plt.close(fig)
```

![A one-page dashboard: key numbers with their baselines, weekly line of late deliveries, late deliveries by carrier with intervals, and small multiples by month.](figures/ch10-dashboard.png)

### P.5 Step 4: checking it

Before sending it, we put it through its paces (book, 1.3 and 1.4; five-second test): can the message be read in five seconds? Can a color-blind reader tell the colors apart? Does the text have enough contrast? A **calculation** is better than an impression.

```python
def luminance(hexa):
    r, g, b = [int(hexa[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    f = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)

def contrast(a, b):
    la, lb = sorted([luminance(a), luminance(b)], reverse=True)
    return (la + 0.05) / (lb + 0.05)

for name, c in [("red (December)", RED), ("gray (other carriers)", MUTED), ("blue (line)", BLUE),
                ("ink (text)", INK2)]:
    print(f"{name:22s} contrast with a white background: {contrast(c, '#ffffff'):.1f}")
print(f"{'red against gray':22s} contrast with each other:         {contrast(RED, MUTED):.1f}")
```
<!--output-->
```text
red (December)         contrast with a white background: 4.0
gray (other carriers)  contrast with a white background: 3.6
blue (line)            contrast with a white background: 4.4
ink (text)             contrast with a white background: 7.9
red against gray       contrast with each other:         1.1
```

The usual threshold for text is 4.5; graphical elements and very large numbers need 3: the bars, the line, and the two red numbers pass, and the small text is written in ink. But the last row is a warning: the red and the gray have almost the **same lightness** (1.1). Printed in black and white, or seen by some color-blind readers, they blend together. The page stays readable because **no information rests on color alone**: December is **labeled** on the line and carries its number on the bars, and Carrier C is named, with its rate.

### P.6 Step 5: the scenario

The decision needs a **number**: by how much would the share of late deliveries fall if we moved Carrier C's parcels to A? We calculate it from the rates observed in December 2025 and from each carrier's share, with the **assumption** that A absorbs the extra parcels without getting worse (Volume III, 13.3). The uncertainty comes from the estimated rates: we propagate it by simulation.

```python
dec = d25[d25["month"] == 12].groupby("carrier")["late"].agg(["sum", "size"])
rng = np.random.default_rng(7)
def overall_rate(rates, p): return float((rates * p).sum())
current_dec = overall_rate(dec["sum"] / dec["size"], dec["size"] / dec["size"].sum())
new = dec["size"].copy(); new["Carrier A"] += new["Carrier C"]; new["Carrier C"] = 0
draws = []
for _ in range(4000):
    t = pd.Series({k: rng.beta(1 + dec.loc[k, "sum"], 1 + dec.loc[k, "size"] - dec.loc[k, "sum"])
                   for k in dec.index})
    draws.append(overall_rate(t, new / new.sum()))
low, mid, high = np.percentile(draws, [5, 50, 95])
print(f"share of late deliveries in December: current {current_dec:.1%}",
      f"| after the transfer (median) {mid:.1%} | 90% interval: {low:.1%} to {high:.1%}")
```
<!--output-->
```text
share of late deliveries in December: current 54.0% | after the transfer (median) 44.3% | 90% interval: 41.6% to 47.1%
```

**Reading the result.** In December, 54.0% of deliveries are late. If Carrier C's 233 parcels went through A (at its December rate), the share would fall to about 44% (90% interval: 42% to 47%): a gain of around ten points, not an end to the problem, because A itself is late 38% of the time in December.

The costs are **assumptions** to be confirmed with logistics: a parcel sent with Carrier A costs \$0.60 more than with C, and a late delivery costs \$4 (customer support, partial refunds). Does the transfer pay for itself?

```python
n_dec = len(d25[d25["month"] == 12]); n_c = int(dec.loc["Carrier C", "size"])
extra_cost = n_c * 0.60
late_avoided = (current_dec - np.median(draws)) * n_dec
print("parcels moved in December:", n_c,
      "| extra parcels for A:", f"{n_c / dec.loc['Carrier A', 'size']:.0%}")
print(f"extra cost: ${extra_cost:.0f} | late deliveries avoided: {late_avoided:.0f}",
      f"| gain at $4 per late delivery: ${late_avoided * 4:.0f}")
print(f"threshold: the transfer pays if a late delivery costs more than ${extra_cost / late_avoided:.2f}")
```
<!--output-->
```text
parcels moved in December: 233 | extra parcels for A: 46%
extra cost: $140 | late deliveries avoided: 109 | gain at $4 per late delivery: $435
threshold: the transfer pays if a late delivery costs more than $1.28
```

**Reading the result.** Under these assumptions, the transfer avoids about 109 late deliveries for \$140 of extra cost: it pays as soon as a late delivery costs more than \$1.28, which is likely (a single partial refund gets there). So the number to discuss is **the real cost of a late delivery**.

### P.7 Step 6: the story in five slides

The story follows the structure of the book (4.1 and 4.3): **the answer first**, the evidence, a recommendation, the decision requested. We turn it into a **storyboard**: the five headline titles and one figure per slide, drawn with matplotlib (no presentation software is run).

```python
slides = [("1. Our request", "Decide before December: reduce Carrier C's share"),
          ("2. The finding", "One parcel in four arrives late in 2025, more than half in December"),
          ("3. The cause", "Carrier C is late one time in two, A one time in seven"),
          ("4. The scenario", "Moving C's parcels to A would cut December's late share from 54% to about 44%"),
          ("5. The decision", "Approve a transfer trial in November, measured every week")]
for title, sentence in slides:
    print(f"{title:16s} {sentence}")
```
<!--output-->
```text
1. Our request   Decide before December: reduce Carrier C's share
2. The finding   One parcel in four arrives late in 2025, more than half in December
3. The cause     Carrier C is late one time in two, A one time in seven
4. The scenario  Moving C's parcels to A would cut December's late share from 54% to about 44%
5. The decision  Approve a transfer trial in November, measured every week
```

```python hide
fig, axes = plt.subplots(1, 5, figsize=(12, 2.8))
for ax, (title, sentence) in zip(axes, slides):
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values(): s.set_visible(True); s.set_color(MUTED)
    ax.text(0.06, 0.88, title, fontsize=8, weight="bold", color=BLUE, va="top")
    import textwrap
    ax.text(0.06, 0.70, "\n".join(textwrap.wrap(sentence, 24)), fontsize=8, va="top", color=INK)
    ax.add_patch(plt.Rectangle((0.06, 0.08), 0.88, 0.28, color=MUTED, alpha=0.18)); ax.text(0.5, 0.22, "figure", ha="center", fontsize=8, color=INK2)
fig.tight_layout()
fig.savefig("figures/ch10-storyboard.png", dpi=200, bbox_inches="tight"); plt.close(fig)
```

![Storyboard of the five-slide presentation: one headline title and one figure per slide. Mock-up drawn with matplotlib, not a screenshot of presentation software.](figures/ch10-storyboard.png)

### P.8 Step 7: the message and the expected questions

We write the five-line message **from the calculations**, so that the text and the figure say the same thing.

```python
late_c, late_a = by_carrier.loc["Carrier C", "late_rate"], by_carrier.loc["Carrier A", "late_rate"]
late_dec = d25[d25["month"] == 12]["late"].mean()
print(f"1) In 2025, {d25['late'].mean():.0%} of deliveries arrived late, and {late_dec:.0%} in December.")
print(f"2) Carrier C is late {late_c:.0%} of the time, against {late_a:.0%} for A.")
print(f"3) Moving its parcels to A would cut December's late share from {current_dec:.0%}"
      f" to about {mid:.0%} (90% interval: {low:.0%} to {high:.0%}).")
print(f"4) The estimated extra cost is ${extra_cost:.0f} for December; it is covered"
      f" if a late delivery costs more than ${extra_cost / late_avoided:.2f}.")
print("5) Decision requested: authorize a trial in November, with weekly tracking"
      " of the share of on-time deliveries.")
```
<!--output-->
```text
1) In 2025, 27% of deliveries arrived late, and 54% in December.
2) Carrier C is late 52% of the time, against 15% for A.
3) Moving its parcels to A would cut December's late share from 54% to about 44% (90% interval: 42% to 47%).
4) The estimated extra cost is $140 for December; it is covered if a late delivery costs more than $1.28.
5) Decision requested: authorize a trial in November, with weekly tracking of the share of on-time deliveries.
```

**The questions to expect** (book, 5.2) and the answers to prepare:

| Likely question | Prepared answer |
|---|---|
| "What if Carrier A cannot keep up?" | This is the scenario's weak assumption: we test it with a **gradual trial** (20%, then 50% of C's volume), using the weekly line as the alarm. |
| "Why not simply switch to another carrier?" | Carrier B is late one time in four as well; switching does not tell you which carrier is **better**: the data do. |
| "How much does it cost?" | An estimated extra cost of \$140 for December (233 parcels × \$0.60), under **assumptions** to be confirmed with logistics; the transfer pays for itself as soon as a late delivery costs more than \$1.28. |
| "Are you sure?" | Of the **direction**, yes (a very clear gap, intervals that do not overlap); of the **size**, less so: hence the interval and the trial. |

### P.9 Step 8: the critique, and the limits

Reread the work as if you were the owner: what does it not say? (book, 5.2).

- **Capacity assumption.** The scenario assumes that, in December, A handles 46% more parcels with the same quality; if A is already saturated in December, the gain disappears.
- **Assumed costs.** The \$0.60 and the \$4 are orders of magnitude; the break-even threshold (the cost of a late delivery above which the transfer pays) is the number to discuss.
- **Causation.** The carriers did not receive the same parcels (destinations, sizes): part of the gap may come from the mix of parcels, not from the carrier. Volume III (11.1) ruled this out for the delivery mode and for December, not for the destination or the size.
- **Satisfaction and returns not measured.** We assume that fewer late deliveries are good for customers; the link with returns or loyalty is not demonstrated here.
- **Simulated data.** The truth (a slower carrier, a December effect) is built in; reality is noisier.

> ✅ **Key takeaways.** A visualization and communication deliverable is judged by what it **allows people to decide**: the right chart, the right text, and the right level of confidence, **together**.

### P.10 Variant: the same thing for the promotions

The same path (question, metric, chart, scenario, story) applies to the decision on the promotions of Volume III. Here are the numbers for the **decision chart**: promotion days bring more orders and less margin, and your chart should show **both**. The raw gaps below still have to be corrected for the season, and given an interval (chapter 4, section 4.1).

```python
days = pd.read_csv("data/daily_activity.csv", parse_dates=["date"])
orders, lines = pd.read_csv("data/orders.csv"), pd.read_csv("data/order_lines.csv")
products = pd.read_csv("data/products.csv")
x = (lines.merge(orders[["order_id", "order_date"]], on="order_id")
          .merge(products[["product_id", "purchase_cost"]], on="product_id"))
x["margin"] = x["amount"] / 1.2 - x["quantity"] * x["purchase_cost"]
m = x.groupby("order_date")["margin"].sum().reset_index().rename(columns={"order_date": "date"})
m["date"] = pd.to_datetime(m["date"])
days = days.merge(m, on="date")
pr, npr = days[days["promo_active"] == 1], days[days["promo_active"] == 0]
print(f"orders per day: promotion {pr['order_count'].mean():.1f}",
      f"| outside promotions {npr['order_count'].mean():.1f}")
print(f"margin per day: promotion ${pr['margin'].mean():,.0f}",
      f"| outside promotions ${npr['margin'].mean():,.0f}")
```
<!--output-->
```text
orders per day: promotion 35.4 | outside promotions 32.8
margin per day: promotion $836 | outside promotions $1,054
```

## Self-assessment

**How to use it.** Answer aloud or in writing **before** you read the solution, in one or two sentences. The solution names the sections to reread. Thirty-five correct answers out of forty are the sign of a volume well absorbed; the questions on the optional sections (➕ 1.3, 1.4, 2.4, 2.5, 3.3, 3.4, 4.3, 4.4, 5.3, 5.4) count if you have read them.

### Visualization principles (chapter 1)

1. Which type of chart suits each of these questions: "how many per channel?", "how is revenue moving?", "are big orders rare?", "does price influence returns?", "where do we lose visitors?"
2. Rank these from the most to the least precise to read: area, position on a common axis, color, the length of a bar, angle.
3. A bar chart with a truncated axis starts at 90 to compare 100 and 108. How much taller does the bar for 108 look? What is the real gap?
4. Rewrite the title "Revenue by month" as a title that states the conclusion (in 2025, December's revenue is 2.1 times January's).
5. A gray text (#767676) on a white background: what is the contrast ratio, and does it reach the usual threshold for text?
6. Why should you never encode information with color alone? What do you do instead?
7. What are the two main flaws of a chart with two vertical axes?
8. A pie chart has nine slices. Which form of chart is a better replacement, and why?
9. How do you show Simpson's paradox in one figure (a group wins in every subgroup but loses overall)?
10. What is the use of a checklist before you publish a chart? Name four points.

### Dashboards (chapter 2)

11. In a star schema for the shop, which table is the fact table, and which tables are dimensions?
12. What is the difference between a calculated column and a measure?
13. What does a measure "revenue for the same period last year" do? How do you reproduce it in pandas?
14. What is the five-second test, and what should it show?
15. What are the three levels of a dashboard, and what does each one contain?
16. What is row-level security, and how do you reproduce it in pandas?

### Visualization with Python (chapter 3)

17. In matplotlib, what is the difference between a `Figure` and an `Axes`?
18. Why write a figure as a function that returns the figure?
19. What does the band around a line represent in a default seaborn chart?
20. For a printed report, is an interactive plotly figure a good choice? Why?
21. Sum up the execution model of Streamlit, Dash, and Shiny in one sentence.
22. On a proportional-circle map, one city sells four times as much as another. In what ratio should you choose the radii?
23. Why does a map colored by city or by region mislead about large areas, and what do you do about it?
24. Why does every flat map distort something?

### Storytelling and reports (chapter 4)

25. What is the Minto pyramid, and how does it differ from a chronological account?
26. Rewrite this title: "Results of the promotion analysis" (the result: more orders, less margin).
27. Weekly orders grow by 71% between October and December 2024, but by 12% from December 2023 to December 2024. What is the danger of presenting the first number?
28. Name the sections of an analysis report, in order.
29. The margin per order goes from \$32.08 to \$23.62. What relative change do you give, and how do you word \$17,884 of lost margin in a summary?
30. What is a five-line executive summary?
31. What is a "text that knows when to keep quiet" in an automated report, and which checks should you run before sending?
32. Why might an automated weekly report that compares with the previous week lead to the wrong conclusion? Which comparison is better?

### Presenting to nontechnical audiences (chapter 5)

33. Which three questions do you ask yourself before you prepare a presentation?
34. Translate "the effect is significant at the 5% level" into one sentence for the owner.
35. A rate goes from 6% to 8%. What is the change in points and in percent? What do you say to a nontechnical audience?
36. Give the structure of a ten-minute presentation.
37. How do you express uncertainty without losing the room? Give an example for an effect estimated at +19% (interval from 14% to 25%).
38. During a meeting, you discover a mistake in one of your numbers. What do you do?
39. What does a scoping sheet contain?
40. Two colleagues quote two different revenue figures. What approach do you follow?

## Solutions to the questions

For the numerical questions, let us **calculate** rather than trust our memory.

```python
import numpy as np

print("Q3  apparent height:", round((108 - 90) / (100 - 90), 2), "times",
      "| real gap:", round(108 / 100, 2), "times")
def luminance(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
la, lb = luminance("#ffffff"), luminance("#767676")
print("Q5  contrast of #767676 on white:", round((la + 0.05) / (lb + 0.05), 2))
print("Q22 ratio of the radii for areas in a ratio of 4:", round(np.sqrt(4), 1))
print("Q29 relative change in the margin per order:", f"{23.62 / 32.08 - 1:.1%}")
print("Q35 change:", 8 - 6, "points,", f"{8 / 6 - 1:.1%}")
```
<!--output-->
```text
Q3  apparent height: 1.8 times | real gap: 1.08 times
Q5  contrast of #767676 on white: 4.54
Q22 ratio of the radii for areas in a ratio of 4: 2.0
Q29 relative change in the margin per order: -26.4%
Q35 change: 2 points, 33.3%
```

**1.** Comparing categories: **bars**; change over time: **line chart**; distribution (order values): **histogram** or box plot; relationship between two numerical variables: **scatter plot** (with a straight line or a smoothed curve); loss of visitors step by step: **funnel** (horizontal bars that get shorter) (1.1.1, 1.1.4).

**2.** From the most to the least precise: **position on a common axis**, **length**, **angle**, **area**, **color** (hue or intensity). This is why bars and dots beat pie charts and bubbles (1.1.2).

**3.** The bar for 108 looks **1.8 times** as tall as the bar for 100, although the real gap is **8%** (code above): an axis that does not start at zero exaggerates the gaps (1.4.1).

**4.** For example: "In 2025, December brought in 2.1 times January's revenue". A good title states the **conclusion** the reader should remember, without claiming more than the data do: naming the cause (the season) would take several years of data (1.2.3).

**5.** The contrast ratio is **4.54** (code above): it just reaches the usual threshold of 4.5 for body text. The threshold for graphical elements is 3 (1.3.4).

**6.** Because some people have trouble telling colors apart (up to about one man in twelve, depending on the population), and because a document may be printed in black and white. Back up the color with **another mark**: a label, a shape, a pattern, a position, or a different lightness (1.3.3, 1.3.2).

**7.** (1) The two scales are **arbitrary**: by stretching them, you can make any two lines cross or stick together; (2) the reader does not know which line belongs to which axis, and the chart suggests a **correlation** where there may be none (1.4.4).

**8.** A **sorted bar chart**. Nine neighboring slices are hard to compare by angle and area, whereas a length on a common axis reads precisely and can be sorted (1.4.8, 1.1.5).

**9.** With a **chart by subgroup** (one color per subgroup, or small multiples) next to the overall average: you see that, within each group, the effect goes one way, and that the mix of group sizes reverses the overall trend (1.4.9).

**10.** It prevents oversights: an axis that starts at zero (or a note saying it does not), units, source, period, headline title, color that does not carry the information alone, counts displayed, log scale announced (1.4.11).

**11.** The **fact** table is the **order lines** table (one row = one measured event: quantity, amount). The **dimensions** are the products, the customers, the dates, and the channels (2.1.2).

**12.** A **calculated column** is evaluated **row by row** when the data are refreshed, and stored; a **measure** is evaluated **on demand**, in the context of the visual (filters, groupings). Total revenue is a measure; the before-tax amount of a line is a calculated column (2.1.3).

**13.** It calculates revenue for the same period shifted by one year, in the current filter context. In pandas: aggregate by month, shift by one year (`shift(12)` on complete months, or a join on the same month of the previous year), then compare (2.4.1).

**14.** You show the dashboard for five seconds to someone who has never seen it, then you hide it and ask what they remember: the **main message** should come through with no explanation (2.3.4).

**15.** **Overview** (the key numbers and their trend, readable in five seconds), **analysis** (compare, break down, find where the gap comes from), **detail** (the rows you need to check or to act) (2.3.2).

**16.** Each user sees only **the rows they are entitled to** (their region, for example). You reproduce it by filtering the table with a rule that depends on the user, before any calculation (2.4.3).

**17.** The `Figure` is the **whole page** (size, resolution, overall title); an `Axes` is **one chart** on that page (axes, lines, labels). A figure can hold several `Axes` (3.1.1).

**18.** For **reproducibility**: the function takes the data as input and returns the figure; you can call it again with other data, test it, and avoid a script's hidden state (3.1.8).

**19.** A **95% confidence interval** of the mean, estimated by resampling; it depends on the number of observations and assumes that they are independent, which is not always true for time series (3.1.7).

**20.** Not on its own: paper reproduces neither hovering nor zooming; the figure must **stand alone** as a still image (title, labels, annotations). Interactivity is for exploring on screen (3.2.3).

**21.** **Streamlit** reruns the whole script at every interaction; **Dash** calls callback functions that link inputs to outputs; **Shiny** builds a reactive graph in which only the parts concerned are recalculated (3.3.2 to 3.3.4).

**22.** The **area** must be proportional to the value, so the radius is proportional to its **square root**: for four times the sales, a radius **twice** as large (code above). A radius proportional to the value would exaggerate the gap (3.4.2).

**23.** Large areas take up a lot of surface and draw the eye whatever their population. Use rates (**per inhabitant**, per customer), add labels, or replace the map with a **table** or bars if geography adds nothing (3.4.4, 3.4.5).

**24.** Because a curved surface cannot be flattened without distorting **distances, areas, angles, or shapes**: you choose the projection that preserves what matters for the question (3.4.6).

**25.** You start with the **answer** (the conclusion and the recommendation), then you give the arguments that support it, from the most to the least important; a chronological account tells what you did, not what the reader should remember (4.1.3).

**26.** For example: "Promotions bring in 19% more orders, but they lose margin". The title is the **conclusion**, not the topic (4.1.4).

**27.** It is a choice of **period** that exaggerates: October to December is the climb into the high season. The **December-to-December** number (+12%) neutralizes the season: presenting the first one would be **cherry-picking**, and it would mislead the reader (4.1.7).

**28.** Summary (conclusion and recommendation), question, data, method, results, limits, recommendations, appendices (4.2.1).

**29.** Relative change: $23.62/32.08-1\approx-26.4\%$ (code above). In a summary, you round: "about \$18,000 of lost margin", with a basis for comparison ("over the 153 promotion days") (4.2.3).

**30.** Five lines, each with a role: the **context**, the **finding** (the answer), the **why** (the number that explains it), the **recommendation**, and the **decision requested**, with its date (4.3.1).

**31.** It is a generated text that **makes no comment** when the data do not support a conclusion (a change within the noise, outdated data). Checks before sending: **freshness** of the data, control **totals**, counts, missing values, consistency with the previous period (4.4.3, 4.4.4).

**32.** Because a comparison with the previous week mixes the **season**, **chance**, and the **underlying trend**: in November, almost everything goes up. Compare with the **same week of the previous year** (remembering that yearly growth adds increases of its own), and flag only what stands out from the noise (4.4.2, 4.4.3).

**33.** **Who decides, and what**; **what the person will do with the answer**; **how much time** you have, and at what level of detail (5.1.2).

**34.** For example: "If the promotions changed nothing, we would see a gap this large less than one time in twenty: so we are fairly sure that there is an effect". Avoid saying "there is a 95% chance that the effect exists" (5.1.4).

**35.** 2 **points** more; in relative terms, $8/6-1\approx33\%$ more (code above). Say "from 6% to 8%, that is 2 points more", and avoid "+33%" without stating the base, which is confusing (5.1.5).

**36.** The answer first, **three pieces of evidence**, the recommendation, the **decision requested**, the next steps; about one minute for the answer, two minutes per piece of evidence, and the questions afterward (5.2.1, 5.2.2).

**37.** By giving the **direction** with confidence and the **size** as a range: "The promotions add orders, around 19%, somewhere between 14% and 25%; we are sure of the direction, less so of the exact size" (5.2.3).

**38.** **Say so right away**, gauge its effect on the conclusion, correct it or offer to come back with the verified number, without improvising; hiding a mistake costs far more than admitting it (5.2.7).

**39.** The **question** you are answering, the **decision** and the person responsible for it, the **scope**, the **success criteria**, the **deadlines**, the **data** available and their limits, and the stakeholders' written approval (5.3.5).

**40.** You do not settle it by authority: compare the **definitions** (scope, period, sales tax included or not, cancellations), explain the **gap step by step** (the reconciliation method of Volume II), then have both people **agree** on a single definition (5.4.4).

## Your self-assessment grid

For each row: **I can explain it** / **I can do it** / **to review**.

| Skill | Where to work on it again |
|---|---|
| Choose a chart according to the question | 1.1 |
| Simplify, annotate, and title a figure | 1.2 |
| Choose accessible colors | 1.3 |
| Spot and avoid misleading charts | 1.4 |
| Build a star schema and measures | 2.1, 2.2 |
| Design a dashboard for a decision maker | 2.3 |
| Know DAX, row-level security, and other tools | 2.4, 2.5 |
| Produce high-quality matplotlib and seaborn figures | 3.1 |
| Use plotly, and know when interactivity helps | 3.2 |
| Write a dashboard application | 3.3 |
| Show data on a map without misleading | 3.4 |
| Structure a data story | 4.1 |
| Write a clear report | 4.2 |
| Write a summary, a one-pager, a presentation | 4.3 |
| Automate a recurring report | 4.4 |
| Adapt your message to your audience | 5.1 |
| Present results and recommendations | 5.2 |
| Scope a request and interview stakeholders | 5.3 |
| Negotiate, collaborate, keep your integrity | 5.4 |
| Deliver a dashboard and a presentation for a decision | Volume project |
