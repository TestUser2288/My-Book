# Chapter 1: Visualization Principles

> "A chart is not an illustration of the analysis: it is the analysis, as the other person is going to read it."

```python hide
import os, sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import tools_ch01 as O
F = O.facts()
print("revenue 2023-2025 ($ thousand):", "; ".join(f"{v:,.0f}" for v in F["t"].values), "| email conversion:", round(F["conv"]["email"], 1), "%")
```
<!--output-->
```text
revenue 2023-2025 ($ thousand): 1,139; 1,189; 1,325 | email conversion: 8.7 %
```

One Monday, the owner sends you a one-line message, with a screenshot attached: "**I got your chart, and I don't understand what I'm supposed to conclude from it.**" The chart in question is the one you sent on Friday, with some pride: the website's conversion rate by traffic source, six bars in six colors, a black grid, a legend, a title that says "Chart 1". Every number is correct. And yet an attentive reader, who knows her business better than you do, gets nothing out of it.

This is not a data problem: it is a **translation** problem. Between the table of numbers in front of you and the decision the owner has to make, there is a person, and that person has a few seconds. The chart is what crosses that gap. If it is badly chosen, badly ordered, overloaded, or misleading without meaning to be, all the analysis of the three previous volumes is lost at the last step.

![Before and after: the same table of six conversion rates by source, on the left as the tool produces it with careless settings, on the right after a few simple moves (sorting, one color, direct labels, a title that states the conclusion). Figure built with matplotlib from the website's 2025 sessions (simulated data).](figures/ch01-before-after.png)

```python hide
O.fig_before_after()
conv = F["conv"]
assert round(conv["email"], 1) == 8.7 and round(conv["social"], 1) == 2.2 and round(conv["email"] / conv["social"]) == 4
```
<!--output-->
```text
figure: ch01-before-after.png
```

The figure above is the program of this chapter. On the left, the draft; on the right, the same data after half an hour of work. Nothing was added that is not already in the table: we **sorted**, **removed**, **named**, and **stated**. The message itself does not change: email converts about **four times** as well as social media (8.7% against 2.2%). But on the right, the owner **reads** it in three seconds.

This chapter sets out the principles that make this possible. It does not talk about any tool yet: dashboard tools come in chapter 2, programming charts in chapter 3. The principles hold for all of them.

## The path through this chapter

- **1.1 Choosing the right chart.** We start from the **question** the reader is asking, not from the type of chart we know how to make. A decision tree, the **hierarchy of visual encodings** (position, length, angle, area, color), the same data told in four ways, the catalog (bars, lines, scatter plots, histograms, waterfalls, heatmaps), and what is better avoided (crowded pie charts, dual axes, radar charts, 3D).
- **1.2 Clarity, simplicity, and layout.** Removing what says nothing, ordering, labeling directly, writing a **title that states the conclusion**, taking care of axes and units, comparing with **small multiples**, thinking about the meeting room, and **redrawing** a chart in five moves, before and after.
- **1.3 ➕ Color theory, accessibility, design systems.** Three families of palettes, color that has one meaning and only one, **color blindness** simulated by computation, **contrast** computed with a public formula, and the **design page** that makes all of a company's dashboards consistent.
- **1.4 ➕ Common mistakes and misleading charts.** Ten pitfalls, each with the chart that misleads and its corrected version: truncated axis, areas and 3D, different scales, dual axis, cherry-picked period, percentages without counts, suggested correlation, nine-slice pie chart, Simpson's paradox in pictures, log scale that is not flagged. For each one: **who is misled, by what, with what consequence**.

> 💡 **Intuition.** A chart is an **argument**. Like any argument, it has a thesis (what to conclude), evidence (the data), and a form (what makes it convincing, or misleading). Choosing a chart means choosing the most **honest** form, and the **fastest to read**, for a thesis you can defend.

> ⚠️ **Pitfall.** "That's how my tool made it" is not a justification. The default settings of a piece of software know neither your reader, nor your question, nor the decision that follows: they produce a **possible** chart, not a **good** one.

## The data of the chapter

The examples come from the simulated **shop** of the previous volumes: orders and order lines for 2023–2025 (revenue, sales tax included, of \$1,139, \$1,189, then \$1,325 thousand), daily activity (advertising, promotions, weather), the website's sessions in 2025 (conversion by source), the income statement, returns, **cities** (twenty fictional cities, from "City A" to "City T", on an invented map), and the series "with incidents" (a website outage, an exceptional closure) from Volume III. Everything is **simulated**; the built-in truth acts as the judge here: a chart is "faithful" if it lets the reader see what really happened in the data.

People are referred to **by their role**: the owner, the logistics manager, the lender. The numbers in the prose are computed by executed blocks; the figures are all drawn with matplotlib (the code is stored in `build/tools_ch01.py` so as not to clutter the text). No screenshot of a commercial product appears in this chapter.
