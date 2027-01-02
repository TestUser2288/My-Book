# Introduction: A Finding That Nobody Understands Has No Value

> "A correct analysis that nobody understands is a wasted analysis."

## One correct result, three presentations

The three previous volumes taught you to **find** answers: reading data, preparing them, analyzing them. One step is left, the one that many people forget and that decides everything: **making people understand**. A result has no effect until the person who has to decide has understood it, remembers it, and believes it.

One Friday, the owner writes to you:

> "*On Monday I decide whether we run the January promotion again exactly as it is. What do I need to know? I will only have ten minutes.*"

You did the analysis in Volume III: on the 153 promotion days of these three years, the promotion raised orders but lowered the margin. What is left is to **show** this result. Here are the four numbers you have in hand.

```python hide
import os, sys
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
sys.path.insert(0, "build")

days = pd.read_csv("data/daily_activity.csv", parse_dates=["date"])
orders = pd.read_csv("data/orders.csv")
lines = pd.read_csv("data/order_lines.csv")
products = pd.read_csv("data/products.csv")
x = lines.merge(orders[["order_id", "order_date"]], on="order_id").merge(products[["product_id", "purchase_cost"]], on="product_id")
x["margin"] = x["amount"] / 1.2 - x["quantity"] * x["purchase_cost"]          # gross margin before tax (example sales tax of 20%)
margin_d = x.groupby("order_date")["margin"].sum().rename("margin").reset_index().rename(columns={"order_date": "date"})
margin_d["date"] = pd.to_datetime(margin_d["date"])
days = days.merge(margin_d, on="date")
days["month"], days["t"] = days["date"].dt.month, np.arange(len(days)) / 365.25
days["rain"] = (days["rain_mm"] > 1).astype(int)
days["ads7"] = days["ad_spend"].rolling(7, min_periods=1).sum() / 1000
promo, normal = days[days["promo_active"] == 1], days[days["promo_active"] == 0]
model = smf.ols("np.log(order_count) ~ promo_active + C(month) + C(weekday) + t + rain + ads7", data=days).fit(cov_type="HAC", cov_kwds={"maxlags": 7})
effect_orders = np.exp(model.params["promo_active"]) - 1
order_margin = {"normal": normal["margin"].sum() / normal["order_count"].sum(), "promo": promo["margin"].sum() / promo["order_count"].sum()}
margin_without = promo["order_count"].sum() / (1 + effect_orders) * order_margin["normal"]       # margin we would have made without the promotion (counterfactual)
effect_order_margin = order_margin["promo"] / order_margin["normal"] - 1
effect_total_margin = promo["margin"].sum() / margin_without - 1
```

```python
cols = ["order_count", "revenue", "margin"]
table = pd.DataFrame({"ordinary days": normal[cols].mean(),
                      "promotion days": promo[cols].mean()}).round(1)
table.loc["margin per order"] = [round(order_margin["normal"], 1), round(order_margin["promo"], 1)]
print(table)
```
<!--output-->
```text
                  ordinary days  promotion days
order_count                32.8            35.4
revenue                  3338.5          3300.1
margin                   1053.9           836.4
margin per order           32.1            23.6
```

These four lines say everything, but they **say nothing to someone who has ten minutes**. The reader has to compare them in their head, guess which ones matter, and guess that the gap in orders (32.8 against 35.4) is **underestimated** by the raw comparison (promotions run in slow seasons: see Volume III, chapter 3). This is the **first presentation**: the raw table. The result is exact, and it helps nobody.

Second presentation: you make a chart, quickly, in the first format that comes along.

Third presentation: you start from the **decision** ("run it again or not?") and from what the owner needs to remember ("more orders, but less margin"), and you build the chart and the sentence for that purpose.

```python hide
import matplotlib.pyplot as plt
from style import setup, BLUE, ORANGE, MUTED, INK, INK2
setup()
fig, axes = plt.subplots(1, 2, figsize=(10.4, 3.9), gridspec_kw={"width_ratios": [1, 1.25]})
ax = axes[0]
ax.bar(["ordinary", "promotion"], [normal["order_count"].mean(), promo["order_count"].mean()], color=["#2ca02c", "#d62728"])
ax.set_ylim(32, 36); ax.grid(False)
ax.set_title("Version 2: truncated axis", loc="left", fontsize=10); ax.set_ylabel("orders per day")
ax.spines["left"].set_visible(True)
ax = axes[1]
vals = [effect_orders * 100, effect_order_margin * 100, effect_total_margin * 100]
names = ["orders", "margin per order", "total margin"]
cols = [BLUE if v > 0 else ORANGE for v in vals]
ax.barh(names[::-1], vals[::-1], color=cols[::-1], height=0.55)
for yi, v in enumerate(vals[::-1]):
    ax.text(v + (1.2 if v > 0 else -1.2), yi, f"{v:+.0f}%".replace("-", "−"), va="center", ha="left" if v > 0 else "right", fontsize=10, color=INK)
ax.axvline(0, color=INK2, lw=0.9)
ax.set_xlim(-45, 35); ax.set_xlabel("gap on promotion days, like with like (%)"); ax.grid(axis="y", visible=False)
ax.set_title("Version 3: the promotion brings in 19% more orders\nbut takes away 12% of the margin", loc="left", fontsize=10.5, color=INK)
fig.tight_layout()
fig.savefig("figures/ch00-three-versions.png", dpi=200, bbox_inches="tight"); plt.close(fig)
r = lambda v, nd=0: f"{v:.{nd}f}"
print("effects:", r(effect_orders * 100, 1), r(effect_order_margin * 100, 1), r(effect_total_margin * 100, 1))
print("relative bar heights in version 2:", r((promo["order_count"].mean() - 32) / (normal["order_count"].mean() - 32), 1), "| real gap:", r((promo["order_count"].mean() / normal["order_count"].mean() - 1) * 100, 1) + "%")
assert round((promo["order_count"].mean() - 32) / (normal["order_count"].mean() - 32), 1) == 4.0 and round((promo["order_count"].mean() / normal["order_count"].mean() - 1) * 100, 1) == 7.8
assert abs(effect_orders * 100 - 19.2) < 0.1 and abs(effect_order_margin * 100 + 26.4) < 0.1 and abs(effect_total_margin * 100 + 12.3) < 0.1
assert len(promo) == 153 and len(days) == 1096
```
<!--output-->
```text
effects: 19.2 -26.4 -12.3
relative bar heights in version 2: 4.0 | real gap: 7.8%
```

![Two presentations of the same result. On the left, bars whose axis starts at 32 orders: the promotion seems to quadruple sales. On the right, the same analysis presented from the decision, with a title that states the conclusion.](figures/ch00-three-versions.png)

Look at what each presentation leads the owner to do.

| Presentation | What she takes away | What she decides |
|---|---|---|
| **1. The raw table** | nothing precise: "the numbers are close" | run it again like every year, for lack of a signal |
| **2. The chart with a truncated axis** | the promotion bar is **4 times as tall** as the other one, although the real gap is only 7.8% | extend the promotion: it "quadruples sales" |
| **3. The chart built for deciding** | "more orders, but less margin" | run the promotion again **with smaller discounts**, or test it |

The result is the **same** in all three cases; the decision is not. The chart on the left is not just clumsy: an axis that starts at 32 instead of 0 **manufactures** an impression (a promotion that quadruples sales) that the data do not support. The chart on the right uses no tricks: a zero in the middle, bars that start from that zero, colors that give the sign of the gap, a title that states the conclusion, values written out. The only thing missing is the uncertainty (the effect on orders is estimated at between 14% and 25%): chapter 4 adds it. This is the whole point of this volume: **a visualization is an argument, and an argument is built for a reader**.

## Exploring or explaining

We make charts for two very different reasons, and the same chart almost never serves both.

| | **Explore** | **Explain** |
|---|---|---|
| **For whom?** | you | someone else |
| **Question** | "What is in these data?" | "What should I remember, and what should I decide?" |
| **Quantity** | dozens of charts, made quickly | one or two, polished at length |
| **Care** | none: default settings, automatic axes | headline title, chosen colors, annotations |
| **Lifetime** | a few minutes | a report, a meeting, a dashboard |

The previous volumes (above all Volume III, chapter 1) taught **exploration**. This volume teaches **explanation**: choosing, **simplifying**, **laying out**, then **telling the story**. The most important move in explaining is to **remove**: remove the charts that do not serve the decision, the elements that clutter, the numbers that nobody will read.

## The reader and the decision first

Before drawing anything, you answer three questions, in this order.

1. **Who is reading?** The owner does not have the same time, the same statistical background, or the same worries as the logistics manager or an accountant.
2. **Which decision should this inform?** "Run the promotion again?", "change carriers?", "hire someone?". A chart with no decision in sight is decoration.
3. **What is the one thing to remember?** If it does not fit in one sentence, you have **two** charts, or none.

The answers to these three questions settle almost everything else: the type of chart (chapter 1), the tool, static or interactive (chapters 2 and 3), the structure of the story (chapter 4), and the way you present it (chapter 5).

> 💡 **Intuition.** A good chart is a sentence you can see. If you cannot say the sentence, you do not know yet what the chart should show.

## From analysis to decision: five links

An analyst's work is a chain. One weak link is enough to lose the result.

```python hide
fig, ax = plt.subplots(figsize=(10.4, 2.4))
ax.set_xlim(0, 100); ax.set_ylim(0, 24); ax.axis("off")
links = [("Analysis", "what the\ndata say", MUTED), ("Chart", "what you show,\nat a glance", BLUE), ("Story", "why it\nmatters", BLUE),
         ("Presentation", "to whom, in\nhow much time", BLUE), ("Decision", "what changes\non Monday", ORANGE)]
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
for i, (t, s, c) in enumerate(links):
    x0 = 1 + i * 20
    ax.add_patch(FancyBboxPatch((x0, 6), 16, 14, boxstyle="round,pad=0.4,rounding_size=1.2", fc="white", ec=c, lw=1.8))
    ax.text(x0 + 8, 16, t, ha="center", va="center", fontsize=11, color=INK, weight="bold")
    ax.text(x0 + 8, 10.5, s, ha="center", va="center", fontsize=8.5, color=INK2)
    if i < 4:
        ax.add_patch(FancyArrowPatch((x0 + 16.8, 13), (x0 + 19.4, 13), arrowstyle="-|>", mutation_scale=12, color=INK2))
ax.text(1, 1.2, "Volumes I to III", fontsize=8.5, color=MUTED); ax.text(21, 1.2, "chapters 1 to 3", fontsize=8.5, color=MUTED); ax.text(41, 1.2, "chapter 4", fontsize=8.5, color=MUTED); ax.text(61, 1.2, "chapter 5", fontsize=8.5, color=MUTED)
fig.savefig("figures/ch00-chain.png", dpi=200, bbox_inches="tight"); plt.close(fig)
print("figure written")
```
<!--output-->
```text
figure written
```

![The chain from analysis to decision: analysis, chart, story, presentation, decision. The previous volumes cover the first link; this volume covers the next four.](figures/ch00-chain.png)

You prepare the first three links alone, in front of a screen. The fourth one, the **presentation**, involves other people: that is where you find out that the question asked was not quite the one you thought. Hence the importance, upstream, of **gathering requirements** (chapter 5, section ➕ 5.3): many analyses fail not because of a calculation error, but because they answer a question that nobody asked.

## Do not mislead

Visualization has a special power: **people believe a chart**. A table of numbers invites reading; a chart gives an impression before anyone has read it. This power calls for three rules, which this volume applies to every figure.

1. **Show what the data say, not what you would like them to say.** A truncated axis, a scale chosen to make a line climb, a title that claims more than the figure shows: these are **choices**, and choices that mislead (chapter 1, section ➕ 1.4).
2. **Show the uncertainty.** A number with no interval and no context suggests a precision that does not exist; Volume III said so again and again, and now you have to **draw** it (error bars, bands, ranges).
3. **Say what you do not know.** A note such as "outside promotion periods" or "incomplete data before March" is more useful than a beautiful line with nothing written on it.

These rules are not only moral: they are **practical**. A decision maker who has been misled once no longer trusts the analyst, and trust is the capital of this profession.

## How to read this volume

The volume has five chapters, all built around the same idea: **start from the reader and the decision**.

| Chapter | Underlying question | What you will be able to do |
|---|---|---|
| **1. Visualization Principles** | "Which chart, and how do I make it readable?" | choose a type of chart, simplify, lay out; ➕ color and accessibility, misleading charts |
| **2. Dashboards** | "How do I follow the business without drowning?" | design a dashboard for its users; know where Power BI, Tableau, and their equivalents fit |
| **3. Visualization with Python** | "How do I produce these figures in a reproducible way?" | matplotlib, seaborn, plotly; ➕ Dash, Streamlit, and Shiny dashboards; ➕ maps |
| **4. Storytelling and Report Writing** | "How do I tell the story of an analysis?" | structure a story, write a report; ➕ one-pagers, automated reports |
| **5. Presenting to Nontechnical Audiences** | "How do I get a recommendation adopted?" | know your audience, present; ➕ gathering requirements, cross-cutting skills |

The chapters are read in order; the ➕ sections are optional. Each chapter opens with a situation the owner faces and closes with a summary; the exercises and the volume project (a **dashboard** and a **short presentation** for a decision maker) are in the **workbook**.

> 🧭 **A note on tools.** This volume does not ask you to master every tool it mentions. The principles (chapters 1, 4, and 5) hold for any of them; the tools of chapter 3 are the ones the book runs. Commercial dashboard tools are **described, not run** (see "The Volume's Map, Data, and Environment").

> ✅ **Key takeaways.** An analysis has value only if it is **understood** and **used**. You start from the **reader** and the **decision**, you build **one** message, you choose the form that carries it, and you never mislead: not with the scale, not with the title, not by staying silent about the uncertainty.
