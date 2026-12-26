## 9.1 Spatial data and maps

Before measuring anything, we need to understand what changes when data have a **position**: what such data look like, how to locate a point on Earth, how to measure a distance without getting it wrong, and how to draw an honest map. This section sets up the vocabulary and the tools for the next three.

> 💡 **Intuition.** In an ordinary table, the order of the rows does not matter at all: you can shuffle them without changing the mean, the regression or the test. In spatial data, **where** each row sits is part of the information. Two customers who live near each other are more alike than two customers who live far apart, and that is precisely what breaks the assumption of **independence** on which almost all the tools of volume I, and of chapters 1 and 2 of this volume, rely.

### 9.1.1 Why space changes everything

Here is a small example to get a feel for the problem. The owner has measured the delivery time of four deliveries: two in City A (points $P_1$ and $P_2$, a few streets apart) and two in City C ($P_3$ and $P_4$). The times are 6, 7, 3 and 4 days.

The mean is $(6+7+3+4)/4=5$ days, and the standard deviation is about 1.83 days. If the four deliveries were **independent**, the standard deviation of the mean would be $s/\sqrt n\approx 0.91$ days: this is the formula from volume I (section 2.4). But $P_1$ and $P_2$ suffered from the same congested road, and $P_3$ and $P_4$ enjoyed the same clear road. In reality we do not have **four** independent pieces of information, but closer to **two** (one per city). Our mean is much less precise than the formula says.

> ⚠️ **The practical danger.** When observations are correlated in space, the "usual" standard errors are **too small**, the confidence intervals too narrow and the p-values too optimistic. We think we have 200 observations when, in terms of information, we have far fewer. This is why spatial dependence must be **measured** before we trust our results, and that is what this whole chapter is about.

> 🧪 **Tobler's law in one sentence.** "Everything is related to everything else, but near things are more related than distant things." It is not a theorem but an observation, one that holds for house prices, temperature, delivery times, contagious diseases… and it justifies all the tools that follow: they measure *how fast* resemblance fades with distance.

### 9.1.2 Three types of spatial data

Depending on what is random and what is fixed, we distinguish three main families. Knowing which family you are in is the **first** question to ask, because it determines the tools.

| Type | What we observe | What is fixed / random | Example at the shop | Tools (section) |
|---|---|---|---|---|
| **Geostatistical data** | a value at **points** of a phenomenon defined *everywhere* | the locations are chosen (fixed), the value is random | the delivery time, measured at 200 addresses, which exists at every point of the area | variogram, kriging (9.3) |
| **Areal data** (*lattice*) | one value per **zone** of a partition | the partition is fixed, the value is random | sales per capita in each zone | weight matrix, Moran, Geary, LISA (9.2) |
| **Point patterns** | the **positions** themselves | the locations are **random** | the addresses of the customers around the shop | quadrats, nearest neighbor, Ripley's K (9.4) |

The boundary is not watertight: the same sales can be seen by zone (areal) or, if we know the addresses, as a point pattern with a "mark" (the amount). But the **choice of model** always follows from this question: *what is random here?*

> 💡 **A practical test.** Imagine repeating the experiment. If the **values** change but not the locations (the same partition into zones, different sales), the data are geostatistical or areal. If it is the **locations** that would change (different customer addresses), it is a point pattern.

### 9.1.3 Locating a point: coordinates and distances

A point on Earth is located by its **latitude** $\varphi$ (from −90° at the South Pole to +90° at the North Pole) and its **longitude** $\lambda$ (from −180° to +180°, starting from the Greenwich meridian). Throughout this chapter, the shop delivers in a **fictional region**: ten imaginary cities, whose coordinates are given below (they do not refer to any real place; the formula, on the other hand, works with any coordinates).

| City | A | B | C | D | E | F | G | H | I | J |
|------------------|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|
| **Latitude** (°N) | 47.30 | 46.90 | 46.40 | 45.80 | 45.30 | 44.70 | 47.00 | 46.00 | 45.20 | 44.30 |
| **Longitude** (°E) | 3.20 | 4.60 | 3.60 | 4.90 | 3.40 | 5.30 | 6.40 | 6.70 | 6.60 | 3.70 |

```python hide
import numpy as np
import pandas as pd

cities = pd.DataFrame({
    "city": ["City A", "City B", "City C", "City D", "City E", "City F", "City G", "City H", "City I", "City J"],
    "lat":  [47.30, 46.90, 46.40, 45.80, 45.30, 44.70, 47.00, 46.00, 45.20, 44.30],
    "lon":  [ 3.20,  4.60,  3.60,  4.90,  3.40,  5.30,  6.40,  6.70,  6.60,  3.70],
})
```

**Pitfall no. 1: a degree is not a fixed distance.** One degree of latitude is always worth about 111 km (the Earth is almost a sphere of radius $R\approx 6371$ km, and $1^\circ=\pi/180$ radians, so $R\pi/180\approx 111.2$ km). But the meridians **draw closer together** as you move toward the pole: one degree of longitude is worth $111.2\times\cos\varphi$ km. At the latitude of Cities A and B (about 47°), $\cos 47^\circ\approx0.68$: one degree of longitude is worth only **76 km**.

Let us do the calculation by hand for City A $(47.30,\ 3.20)$ and City B $(46.90,\ 4.60)$, using their mean latitude $47.1^\circ$ (with $\cos 47.1^\circ\approx0.681$):

- difference in latitude: $0.40^\circ\times111.2\approx44.5$ km to the south;
- difference in longitude: $1.40^\circ\times111.2\times0.681\approx106.0$ km to the east;
- distance ≈ $\sqrt{44.5^2+106.0^2}\approx114.9$ km.

If we had forgotten the $\cos\varphi$ and treated degrees as equal units, we would have found $111.2\times\sqrt{0.40^2+1.40^2}\approx161.9$ km: a **41% error**, because this trip is mostly east-west. The closer a trip is to the east-west direction, the larger the error (we measure it below).

> 📐 **The haversine formula (distance on the sphere).** The shortest path between two points on a sphere of radius $R$ is an arc of a **great circle**. For two points $(\varphi_1,\lambda_1)$ and $(\varphi_2,\lambda_2)$ (in radians):
>
> $$a=\sin^2\!\Big(\frac{\varphi_2-\varphi_1}{2}\Big)+\cos\varphi_1\cos\varphi_2\,\sin^2\!\Big(\frac{\lambda_2-\lambda_1}{2}\Big),\qquad d=2R\,\arcsin\sqrt a .$$
>
> **Sanity check.** If $\lambda_1=\lambda_2$ (same meridian), then $a=\sin^2\big((\varphi_2-\varphi_1)/2\big)$ and $d=2R\arcsin\big|\sin((\varphi_2-\varphi_1)/2)\big|=R\,|\varphi_2-\varphi_1|$: this is indeed the length of an arc of a circle of radius $R$ and angle $|\Delta\varphi|$. For a difference of one degree, we recover $R\pi/180\approx111.2$ km. The term $\cos\varphi_1\cos\varphi_2$ is exactly the factor by which the meridians draw together.

This is one of the few places in this chapter where code is the shortest route to the formula: a few lines are enough, and NumPy computes the distances of all pairs of cities at once if we give it columns and rows (broadcasting, from volume I, section 4.4).

```python
R = 6371.0   # mean radius of the Earth, in km

def haversine(lat1, lon1, lat2, lon2):
    """Great-circle distance in km (arguments in degrees; NumPy broadcasts over arrays)."""
    p1, p2 = np.radians(lat1), np.radians(lat2)
    a = np.sin((p2 - p1) / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(np.radians(lon2 - lon1) / 2) ** 2
    return 2 * R * np.arcsin(np.sqrt(a))

print("1 degree of latitude            :", round(float(haversine(46.0, 4.0, 47.0, 4.0)), 1), "km")
print("1 degree of longitude at 45° N  :", round(float(haversine(45.0, 4.0, 45.0, 5.0)), 1), "km  (111.2 x cos 45° = 78.6)")
print("City A - City B                 :", round(float(haversine(47.30, 3.20, 46.90, 4.60)), 1), "km")
```
<!--output-->
```text
1 degree of latitude            : 111.2 km
1 degree of longitude at 45° N  : 78.6 km  (111.2 x cos 45° = 78.6)
City A - City B                 : 114.9 km
```

The hand calculation (114.9 km) and the formula agree. Now let us compute the **distance matrix** between all the cities, a symmetric $10\times10$ table with a zero diagonal. The whole chapter will use distance matrices; here we read off the essentials of this one.

```python hide-code
lat, lon = cities["lat"].to_numpy(), cities["lon"].to_numpy()
D = haversine(lat[:, None], lon[:, None], lat[None, :], lon[None, :])     # (10, 10)
i, j = np.triu_indices(10, 1)
far, near = D[i, j].argmax(), D[i, j].argmin()
print(f"largest distance : {cities.city[i[far]]} - {cities.city[j[far]]} = {D[i, j][far]:.0f} km")
print(f"smallest distance: {cities.city[i[near]]} - {cities.city[j[near]]} = {D[i, j][near]:.0f} km")
print("symmetric matrix:", np.allclose(D, D.T), "| zero diagonal:", np.allclose(np.diag(D), 0))
```
<!--output-->
```text
largest distance : City G - City J = 366 km
smallest distance: City H - City I = 89 km
symmetric matrix: True | zero diagonal: True
```

On a few pairs, let us measure the error made by two tempting shortcuts: (a) treating degrees as equal units ($111.2\times$ the Euclidean distance in degrees), and (b) flattening the map with the **equirectangular projection** centered on the mean latitude $\varphi_0$ of the cities, $x=R(\lambda-\lambda_0)\cos\varphi_0$ and $y=R(\varphi-\varphi_0)$, then taking the Euclidean distance.

```python hide-code
def naive(lat1, lon1, lat2, lon2):
    return 111.19 * np.hypot(lat2 - lat1, lon2 - lon1)

def equirect(lat1, lon1, lat2, lon2, lat0):
    c = np.cos(np.radians(lat0))
    return R * np.radians(1) * np.hypot(lat2 - lat1, (lon2 - lon1) * c)

lat0 = cities["lat"].mean()
pairs = [("City A", "City B"), ("City A", "City J"), ("City A", "City G"), ("City G", "City J"), ("City C", "City H")]
rows = []
for a, b in pairs:
    ra, rb = cities.set_index("city").loc[a], cities.set_index("city").loc[b]
    true = float(haversine(ra.lat, ra.lon, rb.lat, rb.lon))
    n = float(naive(ra.lat, ra.lon, rb.lat, rb.lon))
    e = float(equirect(ra.lat, ra.lon, rb.lat, rb.lon, lat0))
    rows.append({"pair": f"{a[-1]}-{b[-1]}", "haversine_km": true, "raw_degrees_km": n, "error_%": 100 * (n / true - 1),
                 "equirect_km": e, "error_eq_%": 100 * (e / true - 1)})
print(pd.DataFrame(rows).round(1).to_string(index=False))
```
<!--output-->
```text
pair  haversine_km  raw_degrees_km  error_%  equirect_km  error_eq_%
 A-B         114.9           161.9     40.9        117.1         1.9
 A-J         335.8           338.2      0.7        335.8        -0.0
 A-G         244.3           357.4     46.3        249.9         2.3
 G-J         366.3           424.6     15.9        365.8        -0.1
 C-H         242.7           347.5     43.2        244.0         0.6
```

The "raw degrees" shortcut always **overestimates** (since $\cos\varphi<1$): the error ranges from 1% to 46% depending on the direction of the trip. It is largest for A–G (46%), a trip that runs almost exactly east-west, and smallest for A–J (0.7%), which is mostly north-south. The equirectangular projection, by contrast, stays within 2.5% on all these pairs, which is excellent for a region of this size. This is why, in practice, we **project** the coordinates into a local plane system, measured in meters or kilometers (the UTM system, for example, divides the Earth into zones 6° of longitude wide), and then work with ordinary Euclidean distances. In the rest of this chapter, our study areas are at most 100 km on a side: we will directly use plane coordinates **in kilometers**.

> ⚠️ **As the crow flies is not "by truck".** The distances computed here are **straight-line** distances. Between two cities, the **road** distance is longer (sometimes by 30%), and the travel time depends on the road. For logistics questions, the right "distance" between two points is often a travel time, which is not necessarily symmetric or Euclidean. The tools in this chapter work with any distance… provided its properties are suitable (we will come back to this in sections 9.2 and 9.3).

### 9.1.4 A map without a base map

Without a mapping library, a map is simply a scatter plot of points $(x,y)$ with **a correct aspect ratio** (one kilometer to the east must take up the same length on the screen as one kilometer to the north). For coordinates in degrees, we get this by setting the aspect ratio to $1/\cos\varphi_0$, which amounts to the equirectangular projection. Let us see it with the shop's cities, drawing a **proportional symbol**: the area of the disk is proportional to the number of customers in the city (the volume's `customers.csv` file describes customers in Cities A to E; customers from other cities are grouped under "Another city", without a position).

```python hide
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

customers = pd.read_csv("data/customers.csv")
by_city = customers.groupby("city").agg(customers=("customer_id", "size"), spend=("annual_spend", "mean")).round(1)
print(by_city.to_string())

city_map = cities.merge(by_city, left_on="city", right_index=True, how="left")   # Cities F to J have no customers in this file
BLUE, ORANGE, AQUA = "#2a78d6", "#eb6834", "#1baf7a"

fig, axes = plt.subplots(1, 2, figsize=(10.5, 5.2))
for ax, title, corrected in zip(axes, ["Degrees treated as equal units", "Corrected aspect (1 / cos of the latitude)"], [False, True]):
    ax.scatter(city_map["lon"], city_map["lat"], s=18, color=ORANGE, zorder=3)
    ax.scatter(city_map["lon"], city_map["lat"], s=city_map["customers"].fillna(0) * 1.5, color=BLUE, alpha=0.35, zorder=2)
    for _, r in city_map.iterrows():
        ax.annotate(r["city"][-1], (r["lon"], r["lat"]), xytext=(6, 5), ha="left", textcoords="offset points", fontsize=9)
    ax.set_title(title, fontsize=10)
    ax.set_xlabel("longitude (°E)")
    ax.set_xlim(2.4, 7.6)
    ax.set_ylim(43.8, 47.8)
    ax.set_aspect(1 / np.cos(np.radians(lat0)) if corrected else 1.0)   # 1.0: one degree = one degree, in both directions
axes[0].set_ylabel("latitude (°N)")
plt.tight_layout()
plt.savefig("figures/ch09-city-map.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
              customers  spend
city                          
Another city        301  274.0
City A              208  217.9
City B              252  243.6
City C              282  245.6
City D              337  247.0
City E              620  245.5
figure saved
```

![The ten fictional cities (orange points, labeled by their letter) and, for Cities A to E, the number of customers (blue disks, proportional area). Left: a degree of longitude is drawn as long as a degree of latitude, which stretches the map from east to west. Right: the aspect ratio 1/cos(φ) restores the proportions.](figures/ch09-city-map.png)

Two pieces of reading advice. The disks are proportional **in area**, not in radius: if we doubled the radius to show a doubled value, the eye would see an area four times larger, and the chart would lie. And the map on the left, which treats degrees as equal units (this is what `scatter(lon, lat)` does with `aspect="equal"`), distorts distances: the cities look farther apart from east to west than they really are.

The same principle applies to zones: to display one value per zone (areal data), we draw a colored grid (a "choropleth map" in the jargon). Two simulated datasets will run through the rest of the chapter.

| Dataset | File | Contents | Used in |
|---|---|---|---|
| **Zones** (areal) | `data/ch09-zones.csv` | a $12\times12$ grid of 144 fictional zones, each 5 km on a side; sales per capita with a *known* spatial autocorrelation, plus a control variable with no spatial structure at all | 9.2 |
| **Deliveries** (geostatistical) | `data/ch09-deliveries.csv` | 200 addresses in a square 100 km on a side, with the delivery time in days, which varies continuously over space | 9.3 |

```python hide
zones = pd.read_csv("data/ch09-zones.csv")
deliv = pd.read_csv("data/ch09-deliveries.csv")
print("zones:", zones.shape, "| deliveries:", deliv.shape)
print(deliv["delivery_days"].describe().round(2).to_string())

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.6))

# Left: choropleth map of sales per capita, 12 x 12 grid (one cell = 5 km x 5 km)
grid = zones["sales_per_capita"].to_numpy().reshape(12, 12)
im = ax1.imshow(grid, origin="lower", extent=(0, 60, 0, 60), cmap="Blues")
ax1.set_title("Sales per capita ($) by zone")
ax1.set_xlabel("x (km)"); ax1.set_ylabel("y (km)")
fig.colorbar(im, ax=ax1, shrink=0.8, label="$ per capita")

# Right: delivery time at 200 addresses
sc = ax2.scatter(deliv["x"], deliv["y"], c=deliv["delivery_days"], cmap="Oranges", s=46, edgecolor="#555555", linewidth=0.3)
ax2.set_title("Delivery time (days) at 200 addresses")
ax2.set_xlabel("x (km)"); ax2.set_ylabel("y (km)")
ax2.set_aspect("equal")
fig.colorbar(sc, ax=ax2, shrink=0.8, label="days")
plt.tight_layout()
plt.savefig("figures/ch09-chapter-data.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
zones: (144, 8) | deliveries: (200, 4)
count    200.00
mean       4.27
std        1.10
min        1.59
25%        3.62
50%        4.26
75%        5.07
max        7.53
figure saved
```

![Left: sales per capita by zone (12 × 12 grid). Right: delivery times observed at 200 addresses in a square 100 km on a side.](figures/ch09-chapter-data.png)

The map on the left does not look like "salt and pepper": you can clearly see a patch of low sales in the southeast and patches of high sales in the center and the north. The map on the right is much harder to read: points of similar shades sit side by side, but others are mixed, and the eye hesitates between structure and chance. This is exactly why we need to **put a number** on the impression rather than trust it. But first, a word of caution about the drawing itself.

> ⚠️ **Maps lie easily.** Three classic traps: (1) **the palette**: a sequential ramp (light → dark) suits an ordered quantity, whereas a rainbow invents boundaries that do not exist; (2) **the classes**: cutting a continuous value into five "equal" steps or into quantiles changes the picture completely; (3) **the area**: a large, sparsely populated zone attracts the eye as much as a small, densely populated one. We will come back to the effect of zones in the workbook (the *modifiable areal unit problem*, exercise 9.7).

> ✅ **Key takeaways.**
> - Space breaks **independence**: nearby observations resemble each other, and the usual standard errors are too optimistic.
> - Three families: **geostatistical data** (values at points of a continuous field), **areal data** (one value per zone), **point patterns** (the positions are random). First ask yourself: *what is random?*
> - A degree of longitude is not worth a degree of latitude: $111.2\cos\varphi$ km versus 111.2 km. For distances on Earth, use **haversine** (or project into a local plane in kilometers).
> - A map without a base map is still useful: correct aspect ratio, symbols proportional **in area**, sequential palette.

> 📒 **Practice.** Workbook, chapter 9: application 9.1, exercises 9.1 and 9.2.
