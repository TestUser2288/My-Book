## 3.4 ➕ Going further: maps and geospatial visualization

The owner asks: "*can you show me where our sales come from? A map would speak to people.*" A map is the right chart when **position matters** (where the customers are, where the warehouses are) and the wrong one when the question is about a **ranking** or a **change over time**. This section builds two types of maps, **without any real geographic data**: the shop's 20 cities are points on a **fictional plane** (in kilometers), which is enough to meet all the classic pitfalls without downloading a base map or depending on a third-party service.

### 3.4.1 The data: cities on a fictional plane

The file `cities.csv` gives, for each city, two coordinates (`x_km`, `y_km`) in a rectangle of 120 by 90 kilometers, a fictional **region**, and a fictional **population**. We add each city's 2025 revenue (customers have a city; orders have a customer).

```python
v = O.city_sales(x)
cols = ["region", "population", "revenue", "per_inhabitant"]
print(v.sort_values("revenue", ascending=False)[cols].head(5).round({"revenue": 0, "per_inhabitant": 1}))
print(f"total revenue of the 20 cities: ${v['revenue'].sum():,.0f} | inhabitants: {v['population'].sum():,}")
```
<!--output-->
```text
          region  population   revenue  per_inhabitant
city                                                  
City A  Region 1       43700  184324.0             4.2
City B  Region 1      170000  164880.0             1.0
City C  Region 3       11300  121696.0            10.8
City D  Region 3       17000  116870.0             6.9
City E  Region 3       47800  102757.0             2.1
total revenue of the 20 cities: $1,324,764 | inhabitants: 1,307,700
```

**Revenue** and **revenue per inhabitant** do not tell the same story: a large city can sell a lot without its population buying much. We will see it in two ways.

### 3.4.2 Proportional circles

When you have a **number per place**, the most faithful map is often the one with **proportional circles**: one circle per city, centered on its position, whose **area** is proportional to the value. We make the **area** proportional, not the radius: doubling the value must double the area; if we doubled the radius, the area would be multiplied by four and the eye would overestimate the gap (the `s` argument of `scatter` is indeed an area).

```python
fig, ax = plt.subplots(figsize=(6.4, 4.6))
ax.scatter(v["x_km"], v["y_km"], s=v["revenue"] / v["revenue"].max() * 1500,
           color=style.BLUE, alpha=0.55, edgecolor="white")
for city, r in v.nlargest(5, "revenue").iterrows():
    ax.annotate(f"{city}\n${r['revenue'] / 1000:.0f}k", (r["x_km"], r["y_km"]),
                ha="center", va="center", fontsize=8, color=style.INK)
ax.set(xlabel="km (fictional plane; circle area = 2025 revenue)", ylabel="km", aspect="equal",
       xlim=(-5, 125), ylim=(-5, 95))
ax.grid(False)
share5 = v.nlargest(5, "revenue")["revenue"].sum() / v["revenue"].sum() * 100
ax.set_title(f"Five cities out of 20 bring in {share5:.0f}% of 2025 revenue", loc="left", fontweight="bold", fontsize=10)
O.save(fig, "ch03-map-circles.png")
print(f"the top 5 cities account for {share5:.0f}% of revenue")
```
<!--output-->
```text
figure: ch03-map-circles.png
the top 5 cities account for 52% of revenue
```

![Proportional-circle map on a fictional plane: the top 5 cities are annotated.](figures/ch03-map-circles.png)

The map shows **where** the business is concentrated: in the south of the plane, not evenly over the territory. We kept a scale in kilometers and the same scale on both axes (`aspect="equal"`): without it, distances would be distorted. It does not, however, let you **read** the values of the unlabeled cities: for that, you need a table or bars.

### 3.4.3 A colored (choropleth) map on fictional territories

A **choropleth** map colors **zones** according to a value. With no administrative boundaries, we cut the plane into **zones of influence**: each city gets its **Voronoi polygon**, the set of points of the plane that are closer to it than to any other city. The calculation takes a few lines (the function `voronoi_polygons` in `tools_ch03.py` cuts a rectangle along the perpendicular bisector of each pair of cities). We then color with a **sequential** scale (from light to dark), never with a rainbow.

```python
from matplotlib.patches import Polygon
pts = v[["x_km", "y_km"]].to_numpy()
zones = O.voronoi_polygons(pts, bounds=(0, 120, 0, 90))
fig, axes = plt.subplots(1, 2, figsize=(9, 3.8))
titles = ("revenue ($ thousand)", "revenue per inhabitant ($)")
for ax, col, title in zip(axes, ("revenue", "per_inhabitant"), titles):
    val = v[col] / (1000 if col == "revenue" else 1)
    norm = plt.Normalize(val.min(), val.max())
    for city, poly, value in zip(v.index, zones, val):
        ax.add_patch(Polygon(poly, facecolor=style.SEQ(norm(value)), edgecolor="white", linewidth=1))
        if city in ("City A", "City B", "City C", "City D"):
            px_, py_ = v.loc[city, ["x_km", "y_km"]]
            ax.text(px_, py_ + 3, city[-1], ha="center", fontweight="bold",
                    color="white" if norm(value) > 0.3 else style.INK)
    ax.scatter(pts[:, 0], pts[:, 1], s=6, color=style.INK)
    ax.set(xlim=(0, 120), ylim=(0, 90), aspect="equal", xticks=[], yticks=[]); ax.grid(False)
    ax.set_title(title, loc="left", fontsize=10)
    fig.colorbar(plt.cm.ScalarMappable(norm, style.SEQ), ax=ax, shrink=0.7)
O.save(fig, "ch03-map-choropleth.png")
print("zones:", len(zones), "| darkest city, per inhabitant:", v["per_inhabitant"].idxmax(),
      "| by revenue:", v["revenue"].idxmax())
print("correlation between revenue and population:", round(v["revenue"].corr(v["population"]), 2))
```
<!--output-->
```text
figure: ch03-map-choropleth.png
zones: 20 | darkest city, per inhabitant: City C | by revenue: City A
correlation between revenue and population: 0.06
```

![Two colored maps of the same fictional plane, with Cities A to D marked: on the left, revenue; on the right, revenue per inhabitant.](figures/ch03-map-choropleth.png)

The two maps agree in places (Cities C and D are dark on both sides) and part ways in others. **City B**, second in revenue, is pale on the right-hand map: 170,000 inhabitants who bring in about \$1 each. Conversely, **City C**, with 11,300 inhabitants, brings in nearly \$11 per inhabitant. A reader of the left-hand map sees a major market in City B; a reader of the right-hand map, a market barely tapped. **Neither is wrong**: they answer two different questions ("where is the revenue?" and "where do we sell the most for a given population?"). The golden rule: **on a real map, an absolute value mostly reflects population** (more inhabitants, more customers); to measure an intensity, **normalize** (per inhabitant, per customer, per store). Our simulated cities are an exception: here revenue and population are almost unrelated (correlation 0.06), so do not expect this on your own data. Mapmakers sum the rule up this way: circles for totals, colored zones for rates.

### 3.4.4 The large-area bias

There is a second pitfall, a **visual** one: the eye judges how important a zone is by its **area**, not by its value. Yet the area of a territory says almost nothing about how many people live there: in many countries, the big cities are dots on the map while thinly populated regions cover most of it. Let us measure it on our plane.

```python
def area(p):
    return 0.5 * abs(np.dot(p[:, 0], np.roll(p[:, 1], -1)) - np.dot(p[:, 1], np.roll(p[:, 0], -1)))
v["zone_area"] = [area(p) for p in zones]
big = v.nlargest(5, "population")
print("correlation between zone area and population:", round(v["zone_area"].corr(v["population"]), 2))
print(f"the 5 most populated cities: {big['population'].sum() / v['population'].sum() * 100:.0f}% of inhabitants,",
      f"{big['zone_area'].sum() / v['zone_area'].sum() * 100:.0f}% of the map")
```
<!--output-->
```text
correlation between zone area and population: 0.17
the 5 most populated cities: 54% of inhabitants, 24% of the map
```

The correlation is weak: the size of the zones does not follow the population. The five most populated cities hold more than half of the inhabitants but take up only a quarter of the map, no more than any five zones out of twenty would: a colored map **visually under-represents** the places where most people live, and gives weight to thinly populated territories. The remedies are well known: **proportional circles** (3.4.2), which give each place a size tied to its value; **tile maps** (one cell of the same size per entity); and above all **adding a table or bars** to any map that is used to compare.

### 3.4.5 A map, or a table?

If the question is "which are the top five cities?", a map is the **wrong** tool: nobody ranks areas by eye. A sorted horizontal bar chart answers better, and its axis gives the values too.

```python
ranked = v.sort_values("revenue")
top5 = list(ranked.index[-5:])
fig, ax = plt.subplots(figsize=(6.2, 4.6))
ax.barh(ranked.index, ranked["revenue"] / 1000,
        color=[style.BLUE if city in top5 else style.MUTED for city in ranked.index])
ax.set(xlabel="2025 revenue ($ thousand)"); ax.grid(axis="y", visible=False); ax.set_axisbelow(True)
ax.set_title(f"The top five cities (in blue) bring in {share5:.0f}% of 2025 revenue", loc="left", fontweight="bold", fontsize=10)
O.save(fig, "ch03-map-or-bars.png")
rank = v["revenue"].rank(ascending=False); rank_p = v["per_inhabitant"].rank(ascending=False)
print("rank correlation (revenue, per inhabitant):", round(rank.corr(rank_p), 2))
print("cities in the top five of both rankings:", sorted(set(rank[rank <= 5].index) & set(rank_p[rank_p <= 5].index)))
```
<!--output-->
```text
figure: ch03-map-or-bars.png
rank correlation (revenue, per inhabitant): 0.62
cities in the top five of both rankings: ['City A', 'City C', 'City D', 'City E']
```

![The cities ranked with sorted horizontal bars.](figures/ch03-map-or-bars.png)

The bars make the ranking immediate, with the top five cities in blue. They do not say **where** the cities are: that is the map's job. The winning combination is therefore **the map for position, the bars for value**: two charts that complete each other rather than one chart that does both badly.

### 3.4.6 Projection: why a map distorts

Representing a curved surface (the Earth) on a flat sheet means **distorting** it: no projection preserves areas, distances, and angles all at once. Our fictional plane is flat, so it is free of this problem; with real coordinates (latitude and longitude, expressed in degrees), you need to know about it. A degree of longitude, for example, does not represent the same distance everywhere.

```python
for lat in (0, 45, 60, 75):
    print(f"latitude {lat:2d}°: 1° of longitude is {111.32 * np.cos(np.radians(lat)):6.1f} km"
          " | 1° of latitude is about 111 km")
```
<!--output-->
```text
latitude  0°: 1° of longitude is  111.3 km | 1° of latitude is about 111 km
latitude 45°: 1° of longitude is   78.7 km | 1° of latitude is about 111 km
latitude 60°: 1° of longitude is   55.7 km | 1° of latitude is about 111 km
latitude 75°: 1° of longitude is   28.8 km | 1° of latitude is about 111 km
```

(For readers who think in miles: 111 km is about 69 miles.) A chart drawn directly in degrees (longitude on the x-axis, latitude on the y-axis) therefore stretches the regions far from the equator from east to west. Mapping tools handle projections for you, but you must know that they exist and **choose** the one that suits the question (areas, distances, or angles).

### 3.4.7 The real tools: described, not run here

With real geographic data, you use specialized libraries: **geopandas** (pandas tables with a column that is a geometry, with spatial joins and projections) and **folium** (interactive maps in the browser, over base maps). Here is what a real choropleth map looks like; this block is **not run** here (no geographic data are used in this book and no network access is made).

```python noexec
# not run: needs geopandas and a file of administrative boundaries (hypothetical)
import geopandas as gpd
zones = gpd.read_file("region_boundaries.geojson")              # one row per region, one "geometry" column
regions_map = zones.merge(sales_by_region, on="region")         # attribute join
regions_map.plot(column="revenue_per_inhabitant", cmap="Blues", legend=True, edgecolor="white")
```

Questions of **rights** come up as soon as you leave the fictional plane. **Tiles** (the base map images that interactive maps download) come from third-party services, with **terms of use**, mandatory **attribution**, and sometimes usage limits or a cost; read them. **Administrative boundaries** and **address databases** also have a license, which may forbid redistribution: check it before you publish a map. Finally, a map of **people** (customers, patients) can reveal personal information: precise points on a map are **addresses**; **aggregate** them (by zone, with thresholds for small counts) before you show them (Volume II, chapter 5).

> ✅ **Key takeaways.** A map is useful when **position** matters; make the **area** proportional (circles), **normalize** absolute values (per inhabitant), beware of the **large-area bias**, and add **bars** to any map that must be used to compare. Projections distort, base maps have licenses, and precise points about people are personal data.

> 📒 **Practice.** Workbook, chapter 3: application 3.9, exercises 3.15 and 3.16.

```python hide
assert [round(v.loc["City B", c], 1) for c in ("per_inhabitant",)] == [1.0] and round(v.loc["City C", "per_inhabitant"]) == 11
assert v.loc["City B", "revenue"] == v["revenue"].nlargest(2).iloc[-1] and v.loc["City B", "population"] == 170000 and v.loc["City C", "population"] == 11300
assert set(v["revenue"].nlargest(5).index) & set(v["per_inhabitant"].nlargest(5).index) == {"City A", "City C", "City D", "City E"}
assert big["population"].sum() / v["population"].sum() > 0.5 and big["zone_area"].sum() / v["zone_area"].sum() < 0.26 and v["zone_area"].corr(v["population"]) < 0.3
assert round(v["revenue"].corr(v["population"]), 2) == 0.06
```
