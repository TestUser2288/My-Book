# Chapter 3: Visualization with Python

> "A chart you cannot redo is only a picture; a chart you can redo is an analysis."

The owner writes to you one Monday morning: "*Can you make me the chart of sales by channel for Thursday's meeting? In readable colors, with the numbers on the bars. And if you can, let me click on it to see the details.*" Three requests in one breath: a chart that is **right**, a chart that is **readable**, a chart that is **interactive**. Chapters 1 and 2 laid down the principles (which type of chart, which layout, which dashboard); this one teaches you to **build them with code**.

Why code rather than a point-and-click tool? For a reason we have already met throughout the series: **reproducibility**. A chart built with the mouse is rebuilt with the mouse, with the same slips; a chart built by a script is rebuilt with one command, the following month, on the new data, and you can **test** that it really shows the numbers it claims to show. This is also why, in this chapter, **the code is the subject**: the blocks stay short, but you will see almost all of them.

## The path through this chapter

- **3.1 matplotlib and seaborn**: the anatomy of a figure, the basic charts (bars, lines, scatter plots, histograms), direct labels, small multiples, the book's own theme, then seaborn for statistical charts; the same figure in R with ggplot2 to compare the syntaxes.
- **3.2 plotly and interactive charts**: hover, zoom, filtering through the legend; real screenshots of interactive figures; when interactivity helps, and when it gets in the way.
- ➕ **3.3 Dashboards with Dash, Streamlit, and Shiny**: the same mini-dashboard written in three free tools, tested, photographed.
- ➕ **3.4 Maps and geospatial visualization**: proportional circles and polygons on a **fictional** plane, normalizing per inhabitant, knowing when a map is useless.

## The chapter's data

The same shop data as in the previous volumes (sales by order line, customers, daily activity, web sessions, deliveries), plus a file of **fictional cities** with coordinates on an imaginary plane (`cities.csv`): no map of the real world is used. All the data are **simulated**.

> 🧭 **In practice.** The figures in this chapter are produced by the code you read. The screenshots of interactive tools (plotly, Dash, Streamlit, Shiny) are **real screenshots** of these **free** tools, run on the machine that wrote the book; no interface of any commercial software is reproduced.

```python
import sys
sys.path.insert(0, "build")
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import seaborn as sns
import style, tools_ch03 as O
style.setup()                       # the book's own theme (see 3.1.6)
x = O.sales()                       # one row per order line: amount, date, channel, customer, category
print(len(x), "order lines |", x["order_date"].min().date(), "->", x["order_date"].max().date())
```
<!--output-->
```text
83905 order lines | 2023-01-01 -> 2025-12-31
```
