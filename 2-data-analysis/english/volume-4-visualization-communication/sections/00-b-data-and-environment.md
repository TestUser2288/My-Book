# The Volume's Map, Data, and Environment

This section opens the volume with five things: the **map of the chapters**, the **catalog of datasets**, the **environment** you need to redo the figures, the **screenshot policy**, and the book's **visual style**. It takes ten minutes to read, and then serves as a reference.

## The volume's map

Each chapter answers a situation the owner faces. The five chapters form the core path and are read in order; the sections marked ➕ are optional.

| Chapter | Starting situation | Contents |
|---|---|---|
| **1. Visualization Principles** | "This chart tells me nothing: do it again." | choosing the right chart, clarity and layout; ➕ color, accessibility, design systems; ➕ common mistakes and misleading charts |
| **2. Dashboards** | "I want to see the essentials of the week on a single page." | Power BI, Tableau (described, not run), design based on what users need; ➕ advanced Power BI; ➕ Looker, Metabase, Superset, Qlik |
| **3. Visualization with Python** | "Every Monday I want the same figures, without redoing them by hand." | matplotlib and seaborn, plotly and interactive charts; ➕ Dash, Streamlit, Shiny; ➕ maps |
| **4. Storytelling and Report Writing** | "Tell me the story of the year in two pages." | structuring a story, writing a report; ➕ executive summaries, presentations; ➕ automated reports |
| **5. Presenting to Nontechnical Audiences** | "You are presenting this to the committee on Thursday." | knowing your audience, presenting results and recommendations; ➕ gathering requirements; ➕ cross-cutting skills |
| **Volume project (workbook)** | "A dashboard and ten minutes to convince" | a dashboard and a short presentation for a decision maker |

## The datasets

Everything is **simulated**, with fixed seeds. The volume takes over the datasets of Volume III **unchanged** (`build/analysis_data_a3.py`, itself built on the shop's database of Volumes I and II) and adds a single file, `cities.csv`, produced by `build/visual_data_a4.py`. So the analyses are **already done**: here, we **show** them. The docstring of `analysis_data_a3.py` gives the built-in truth of each dataset.

```python hide
import os
import numpy as np
import pandas as pd

tables = {f[:-4]: pd.read_csv(f"data/{f}") for f in sorted(os.listdir("data")) if f.endswith(".csv")}
```

The last column lists the chapters whose calculations (book or workbook) read the file.

| File | Contents | Rows | Chapters |
|--------------------------------|------------------------------------|------------|----------------------|
| `customers.csv` | customers (signup, birth year, city, acquisition channel, loyalty card) | 6,000 | 1, 2, 3 |
| `products.csv` | catalog (category, price, purchase cost, supplier) | 120 | 1 to 5 |
| `orders.csv` | one row per order (date, customer, channel, delivery, promo code) | 36,395 | 1 to 5 |
| `order_lines.csv` | one row per item in an order | 83,905 | 1 to 5 |
| `returns.csv` | returned lines | 5,002 | 1, 5 |
| `daily_activity.csv` | one row per day: orders, revenue, weather, promotion, advertising | 1,096 | 1 to 5 (time series, promotion) |
| `daily_incidents.csv` | the same series with injected incidents | 1,097 | 1 (annotating an anomaly) |
| `ab_email.csv`, `ab_site.csv` | two A/B tests | 12,000; 38,622 | none |
| `web_sessions.csv` | website sessions in 2025: source, device, funnel | 127,022 | 1, 2, 5 |
| `campaigns.csv` | monthly advertising spend by source | 36 | workbook, how to use it |
| `budget_actual_2025.csv` | budget and actuals by month, category, and channel | 216 | 1, 5 |
| `industry_benchmark.csv` | **fictional** median and quartiles of an industry | 12 | none |
| `monthly_income_statement.csv` | the shop's income statement | 36 | 1 (waterfall) |
| `annual_balance_sheet.csv` | the shop's balance sheet | 3 | none |
| `deliveries.csv` | deliveries of the Website and Social orders | 19,420 | 1 to 5, project |
| `daily_stock.csv` | stock level of 20 products in 2025 | 7,300 | 2 (stockouts) |
| `purchase_orders.csv` | orders placed with suppliers | 1,500 | none |
| `employees.csv`, `employee_years.csv`, `departures.csv` | human resources (small samples) | 64; 245; 20 | none |
| `cities.csv` | **new**: 20 fictional cities, coordinates on a fictional map, fictional region, population | 20 | 1, 2 (regions), 3 (maps) |

The files marked "none" are not used in any calculation of this volume: they are provided so that you can practice showing other analyses from Volume III (an A/B test that is not significant, a balance sheet, small samples).

```python hide
expected = {"customers": 6000, "products": 120, "orders": 36395, "order_lines": 83905, "returns": 5002, "daily_activity": 1096, "daily_incidents": 1097, "ab_email": 12000,
            "ab_site": 38622, "web_sessions": 127022, "campaigns": 36, "budget_actual_2025": 216, "industry_benchmark": 12, "monthly_income_statement": 36, "annual_balance_sheet": 3,
            "deliveries": 19420, "purchase_orders": 1500, "daily_stock": 7300, "employees": 64, "employee_years": 245, "departures": 20, "cities": 20}
for name, n in expected.items():
    assert len(tables[name]) == n, (name, len(tables[name]))
print("all the row counts in the table are exact")
```
<!--output-->
```text
all the row counts in the table are exact
```

### The cities file

`cities.csv` is the only new dataset. It is used for the maps of section ➕ 3.4, **with no real geography at all**: the cities are placed on a **fictional map** 120 km by 90 km (about 75 by 56 miles), measured by two coordinates, `x_km` and `y_km`.

```python
print(tables["cities"].head(4).to_string(index=False))
```
<!--output-->
```text
  city  x_km  y_km   region  population
City A  10.1   4.6 Region 1       43700
City B  32.5  20.3 Region 1      170000
City C  57.9   7.7 Region 3       11300
City D  84.5   7.3 Region 3       17000
```

The populations and the regions are invented; the cities are the same as those in the customers' `city` column. There is **no real-world base map, and no downloaded map tiles**: here, a map is a scatter of points, proportional circles, and calculated polygons (section ➕ 3.4).

## The truth files

The datasets of Volume III carry their built-in truth in the docstring of `analysis_data_a3.py` and, for the incidents, in `truth_incidents.csv`. This volume uses it in a particular way: **a chart can be judged against what it should have shown**. When an example compares a good chart and a bad chart of the same data, the truth tells you which one is faithful.

## Regenerating the data

The data can be regenerated in a few seconds (`python build/visual_data_a4.py`) and come out identical every time (fixed seeds). Run the script from the volume's folder.

```bash noexec
python build/visual_data_a4.py        # rewrites data/*.csv (datasets of Volume III + cities.csv)
```

## The environment

The volume uses the tools of the previous volumes, plus the visualization tools. Here is what each one is for.

| Need | Tool | Chapters |
|---|---|---|
| Handle the data | **pandas** | all |
| Cross-check a number in SQL | SQLite | 2 |
| Estimate an effect with its interval | **statsmodels** | introduction, 4, 5 |
| Static figures | **matplotlib** (the book's style) | all |
| Statistical charts | **seaborn** | 3 |
| Interactive figures | **plotly** (HTML), photographed with a headless browser | 3 |
| Dashboards written in code | **Dash**, **Streamlit** (Python), **Shiny** (R) | 3 |
| Charts in R | **ggplot2** (`r` blocks, when useful) | 3 |
| Automated reports | **nbformat**, **nbclient** (parameterized notebook), headless browser (screenshot of the report) | 4 |
| Commercial BI tools | Power BI, Tableau, Looker, Qlik: **described, not run** | 2 |
| Open-source BI tools | Metabase, Superset: **described, not run** | 2 |

```python
from importlib.metadata import version
print({p: version(p) for p in ["pandas", "matplotlib", "seaborn", "plotly", "dash", "streamlit"]})
```
<!--output-->
```text
{'pandas': '3.0.6', 'matplotlib': '3.11.2', 'seaborn': '0.13.2', 'plotly': '7.1.0', 'dash': '4.4.1', 'streamlit': '1.65.0'}
```

```r
cat(R.version.string, "| ggplot2", as.character(packageVersion("ggplot2")),
    "| shiny", as.character(packageVersion("shiny")), "\n")
```
<!--output-->
```text
R version 4.4.3 (2025-02-28) | ggplot2 3.5.1 | shiny 1.10.0 
```

The exact versions matter little: they are given so that the book's numbers and figures can be reproduced.

## Screenshots: what this book shows, and what it does not show

This book talks about tools, but it **reproduces no commercial product's interface**. Here is the rule we follow, because it matters for how far you can trust the figures.

- **The charts** are produced by the book's code: they are real results, and you can reproduce them.
- **The open-source tools we run here** (Dash, Streamlit, Shiny, plotly) are photographed for real, with a headless browser (a browser without a window, driven by a program): these are **real screenshots** of what they display.
- **The commercial tools** (Power BI, Tableau, Looker, Qlik) are **not installed** on the machine that produces the book, and their screens are protected: we **describe** them, we explain their concepts (data model, visual, filter, publishing) with the label "not run here", and we show **drawn mock-ups** (generic rectangles, with no logo and no product identity) to locate the areas of a dashboard. Their menus change from one version to the next: *check the documentation of your version*.
- **Images from the internet** are used only if their license allows reuse, with credit and source in the caption; this volume uses none in this section.

> 🧭 **Why not simply copy a screenshot?** Because the screens of a commercial product cannot be freely redistributed, and because a screenshot ages fast. An honest mock-up and an explanation of the **concepts** last longer than the look of an interface.

## The book's visual style

All the figures in the book share one style, defined in `build/style.py`. It follows four choices, which are **the principles of chapter 1 put into practice**.

1. **A light, neutral background** and **quiet grid lines**: the content comes before the decoration.
2. **A short palette, in a fixed order** (blue, orange, aqua, violet, red): the same color stands for the same thing from one chart to the next; we **never use more colors than we can name**.
3. **Labels written on the data** rather than a legend to decode, whenever possible.
4. **A sans serif font** (DejaVu Sans), readable at every size.

Contrast can be measured: the **contrast ratio** between a color and its background is calculated (with the relative luminance formula of the web accessibility guidelines), and the guidelines ask for at least **4.5:1** for body text and **3:1** for graphical elements.

```python hide
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from style import setup, BLUE, ORANGE, AQUA, VIOLET, RED, INK, INK2, MUTED, GRID, SURFACE
setup()

def luminance(h):
    r, g, b = [int(h.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    f = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)

def contrast(a, b):
    la, lb = luminance(a), luminance(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)

colors = [("blue", BLUE), ("orange", ORANGE), ("aqua", AQUA), ("violet", VIOLET), ("red", RED), ("ink (text)", INK2), ("gray (secondary)", MUTED)]
ratios = {n: contrast(c, SURFACE) for n, c in colors}
fig, ax = plt.subplots(figsize=(10.4, 2.7))
ax.set_xlim(0, 7); ax.set_ylim(0, 3.2); ax.axis("off")
for i, (n, c) in enumerate(colors):
    ax.add_patch(Rectangle((i + 0.05, 1.35), 0.9, 1.6, fc=c, ec="none"))
    ax.text(i + 0.5, 1.05, n, ha="center", va="top", fontsize=9, color=INK)
    ok = "yes" if ratios[n] >= 3 else "no"
    ax.text(i + 0.5, 0.62, f"{ratios[n]:.1f}:1", ha="center", va="top", fontsize=10, color=INK, weight="bold")
    ax.text(i + 0.5, 0.2, f"reaches 3:1: {ok}", ha="center", va="top", fontsize=8, color=INK2)
fig.savefig("figures/ch00-palette.png", dpi=200, bbox_inches="tight"); plt.close(fig)
print({n: round(v, 1) for n, v in ratios.items()})
assert round(ratios["blue"], 1) == 4.3 and round(ratios["aqua"], 1) == 2.7 and round(ratios["gray (secondary)"], 1) == 3.5 and round(ratios["violet"], 1) == 8.3
```
<!--output-->
```text
{'blue': 4.3, 'orange': 3.1, 'aqua': 2.7, 'violet': 8.3, 'red': 3.9, 'ink (text)': 7.7, 'gray (secondary)': 3.5}
```

![The colors of the book's palette with their contrast ratio, calculated against the background. Only aqua fails to reach the 3:1 threshold recommended for graphical elements.](figures/ch00-palette.png)

The result is **honest**: blue (4.3:1), orange (3.1:1), and red (3.9:1) pass the 3:1 threshold for graphical elements, violet and ink pass it easily, and the **secondary gray** (3.5:1) is fine for elements, **not for body text**. **Aqua** (2.7:1) **does not reach** the threshold: the palette uses it for filled areas and thick lines, **always backed up by a label or a shape**, never alone. The rule that accessibility depends on (chapter 1, section ➕ 1.3) is exactly this one: **never let color alone carry the information**.

## Conventions

- **Currency and names**: amounts are in dollars, the cities are called "City A" to "City T", the regions "Region 1" to "Region 4", and no one is named (we speak of "the owner", "the logistics manager", by their role). Selling prices **include** an example sales tax of 20% (in the United States, sales tax is usually added on top of the displayed price).
- **Dates**: we analyze the year 2025 (and 2023–2024 for trends), with the picture taken on December 31, 2025. In the weekly figures, a week runs from **Monday to Sunday**.
- **Seeds**: every simulation sets its seed, so that the results can be reproduced.
- **Figures**: every figure in the book has a caption that says **what to read in it**; that caption also serves as alternative text, because it states the message.
- **Built-in truth**: when there is one, it is revealed **after** the analysis.

> ✅ **Key takeaways.** The data are fictional, clean, and their truth is known: they are there to teach you to **show** an analysis, not to do one. The book shows only what it runs or what it draws honestly, and it applies to its own figures the principles it teaches.
