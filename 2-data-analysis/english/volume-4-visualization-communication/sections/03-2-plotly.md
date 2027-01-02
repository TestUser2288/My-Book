## 3.2 plotly and interactive charts

An **interactive** chart reacts to the mouse: a tooltip appears on hover, you can zoom, you can hide a series by clicking on its legend entry. For the owner who wanted to "click to see the details", it is the natural answer, and **plotly** is one of the most widely used free libraries for it. Its figures are web pages: they open in a browser, fit into a dashboard (section 3.3), and can be sent as an attachment. In this printed book, you cannot click: the figures in this section are therefore **real screenshots** (headless browser) of **real** plotly pages, with the simulated gesture (hover, click) given in the caption.

### 3.2.1 Two levels: plotly express and graph_objects

plotly is used at two levels. **plotly express** (`px`) makes a complete figure in one line from a table, a little like seaborn. **graph_objects** (`go`) builds the figure piece by piece, like matplotlib, and lets you adjust everything. We start with `px`, and go down to `go` when we need a precise customization.

```python
import os
import plotly.express as px
import plotly.graph_objects as go
rev = x[x["year"] == 2025].groupby("channel", as_index=False)["amount"].sum().sort_values("amount", ascending=False)
f1 = px.bar(rev, x="channel", y="amount", color="channel", color_discrete_map=O.COLORS)
f2 = go.Figure(go.Bar(x=rev["channel"], y=rev["amount"], marker_color=[O.COLORS[c] for c in rev["channel"]]))
print(type(f1).__name__, "|", len(f1.data), "series for px,", len(f2.data), "for go |", sorted(f2.to_dict()))
print("same heights:", sorted(float(v) for s in f1.data for v in s.y) == sorted(float(v) for v in f2.data[0].y))
```
<!--output-->
```text
Figure | 3 series for px, 1 for go | ['data', 'layout']
same heights: True
```

A plotly figure is a plain **data structure**: series (`data`, which plotly calls *traces*) and a layout (`layout`), which you can display, modify, or convert to JSON text. This is what allows the web page to redraw it at every gesture. Note that `px` creates **one series per value of the color column** (here three series of one bar), while our `go` figure has a single series of three bars: the visible result is the same, the internal structure is not.

### 3.2.2 Hover, zoom, legend: interactivity in three gestures

Here is the chart of sales by channel, made interactive and dressed in a **plain template** (`simple_white`). The important point is the text of the tooltip (`hovertemplate`): it says **exactly** what we want to read, with its unit, instead of the technical default text.

```python
folder = O.temp_folder()
fig = px.bar(rev, x="channel", y="amount", color="channel", color_discrete_map=O.COLORS, template="simple_white")
fig.update_traces(hovertemplate="<b>%{x}</b><br>$%{y:,.0f} in 2025<extra></extra>")
fig.update_layout(showlegend=False, xaxis_title=None, yaxis_title="$", title="2025 revenue by channel: hover over a bar")
bars_page = os.path.join(folder, "bars.html")
fig.write_html(bars_page, include_plotlyjs=True)
print("standalone HTML page:", round(os.path.getsize(bars_page) / 1e6, 1), "MB")
O.capture_html(bars_page, os.path.join(O.FIG, "ch03-plotly-bars.png"), 900, 460, hover=".bars .point >> nth=1")
```
<!--output-->
```text
standalone HTML page: 4.8 MB
existing screenshot: ch03-plotly-bars.png
```

![Real screenshot of a plotly figure: hovering over the Shop's bar displays a tooltip; the toolbar (camera, zoom, pan, selection, reset) is at the top right.](figures/ch03-plotly-bars.png)

The HTML file weighs several megabytes because it **embeds the library** (`include_plotlyjs=True`): it works **offline**, which is what you want for something sent by email; with `include_plotlyjs="cdn"`, it weighs only about ten kilobytes but needs a connection to load the library. For a time series, two settings change everything: the **unified hover mode** (`hovermode="x unified"`), which shows all the series of the same month in a single tooltip, and the **range slider** (`rangeslider`), which lets you zoom in on a period.

```python
by_month = x.groupby([x["month"].dt.to_timestamp().rename("month"), "channel"], as_index=False)["amount"].sum()
fig = px.line(by_month, x="month", y="amount", color="channel", color_discrete_map=O.COLORS, template="simple_white")
fig.update_traces(hovertemplate="$%{y:,.0f}")
fig.update_xaxes(rangeslider_visible=True, tickformat="%b %Y")
fig.update_layout(hovermode="x unified", yaxis_title="$ per month", xaxis_title=None, legend_title=None,
                  title="Monthly revenue by channel")
series_page = os.path.join(folder, "series.html")
fig.write_html(series_page, include_plotlyjs=True)
O.capture_html(series_page, os.path.join(O.FIG, "ch03-plotly-hover.png"), 1000, 520, hover=(0.78, 0.3))
print("series:", [t.name for t in fig.data])
```
<!--output-->
```text
existing screenshot: ch03-plotly-hover.png
series: ['Shop', 'Social', 'Website']
```

![Real screenshot: unified hover over one month (all three channels in one tooltip) and range slider under the chart.](figures/ch03-plotly-hover.png)

The other two gestures are simulated in the same way: a **click on a name in the legend** hides that series (here we take out the Website to look closely at the Shop and Social), and a **drag** across the chart selects an area to enlarge.

```python
O.capture_html(series_page, os.path.join(O.FIG, "ch03-plotly-zoom.png"), 1000, 520,
               click=['.legend .traces:has-text("Website")'], drag=[(0.62, 0.5, 0.9, 0.5)])
print("screenshots of this section:", sorted(f for f in os.listdir(O.FIG) if f.startswith("ch03-plotly")))
```
<!--output-->
```text
existing screenshot: ch03-plotly-zoom.png
screenshots of this section: ['ch03-plotly-bars.png', 'ch03-plotly-hover.png', 'ch03-plotly-zoom.png']
```

![Real screenshot: legend entry clicked (series hidden) and area enlarged by dragging.](figures/ch03-plotly-zoom.png)

### 3.2.3 When interactivity helps, and when it gets in the way

Interactivity **helps** when the reader has to **explore**: many points or series, details on demand (the exact amount of a month), filters they choose themselves. It serves a dashboard consulted every week well (chapter 2). It **gets in the way** in four cases.

1. **The medium is static.** A printed report, a PDF, a slide: hovering does not exist. A figure meant for these media must **stand on its own**: direct labels, the key fact annotated, a title that states the message, as in 3.1.
2. **The message must not have to be found.** If the important fact appears only on hover, most readers will never see it. The essential information is **visible without any gesture**; interactivity adds only the **detail**.
3. **Accessibility.** By default, a tooltip cannot be reached from the keyboard or with a screen reader, and on a phone, which has no mouse, it takes a precise tap. Back up the interactivity with a **table** or an **alternative text** that gives the message.
4. **Reproducibility.** An interactive page is hard to archive and to cite; **keep an image** of what was shown at the meeting.

> ⚠️ **Pitfall.** An interactive figure **charms**: it gives the impression of an in-depth analysis. But adding hover and zoom improves neither the question nor the accuracy of the number. A good static chart beats a bad interactive one.

### 3.2.4 plotly or matplotlib?

The choice is not about quality but about **use**. The table sums up what we have seen.

| | matplotlib / seaborn | plotly |
|----------------------|----------------------|----------------------|
| Main output | static image (PNG, SVG, PDF) | interactive web page (HTML) |
| Printed report, PDF, slide | **yes** | no (you need a static export) |
| Exploration, dashboard | possible, not comfortable | **yes** |
| Control of details | **very fine** | good, through `update_layout` |
| File size | a few dozen KB | several MB (embedded library) |
| Keyboard and screen reader accessibility | image + alternative text | needs care (accompanying table) |
| Keeping a record of a meeting | **very good** (one image) | more fragile (a page to archive) |

A common practice: **explore** with plotly, **deliver** a matplotlib image or a screenshot. In both cases, the discipline is the same: a title that states the message, units, color with a purpose, a single annotation.

> ✅ **Key takeaways.** plotly produces interactive web pages (hover, zoom, filtering through the legend) from a data structure; use it to **explore** and for **dashboards**, never as the only carrier of a message: the essential information must stay visible **without any gesture**, and an image must remain as a record.

> 📒 **Practice.** Workbook, chapter 3: application 3.6, exercises 3.10 to 3.12.
