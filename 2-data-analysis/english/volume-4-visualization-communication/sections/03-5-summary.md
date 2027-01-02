## Chapter 3 summary

You can now:

- **describe** a chart by its three layers (data, aesthetics, geometry) and name matplotlib's objects (Figure, Axes, Axis, Artist);
- **turn** a default chart into a chart that carries a message with five touches: order, direct labels, removing the superfluous, color with a purpose, a title that states the message;
- **draw** bars, lines, histograms (linear and log scales), scatter plots, and **small multiples**, with or without a shared scale;
- **store** your settings in a theme, **measure** the contrast of a palette, **choose** the file format;
- **use** seaborn (box plots, heatmaps) and **read** its confidence intervals without mistaking them for a spread;
- **wrap** a chart in a function and **test** the data it draws;
- **write** the same figure in ggplot2 and move from one syntax to the other;
- **build** interactive plotly figures (hover, zoom, legend), know when they help or get in the way, and **photograph** them for a static medium;
- (optionally) **write** the same dashboard with Streamlit, Dash, and Shiny, **test** it without a browser, and **photograph** it;
- (optionally) **draw** maps with proportional circles and colored zones, **normalize** per inhabitant, recognize the large-area bias, and know when to prefer bars.

The thread running through the chapter fits in one sentence: **a chart is a program you can replay, test, and reread**. What we gained with code (reproducibility, tests, a theme) is worth something only if the design choices of chapter 1 are applied: the right type of chart, a clear layout, accessible colors, a title that states the message.

Chapter 4 moves from the chart to the **story**: how to put charts, numbers, and text together to **tell an analysis** and write a report that will be read.

> 📒 **Practice.** Workbook, chapter 3: applications 3.1 to 3.9 (bars, series, theme, seaborn, testing and ggplot2, plotly, Streamlit and Dash, Shiny, maps) and exercises 3.1 to 3.16.

```python hide
O.delete_folder(folder)
O.delete_folder(apps)
```
