# Chapter 9: ➕ Spatial Statistics

> "Everything is related to everything else, but near things are more related than distant things."
> — Waldo Tobler, *the first law of geography* (1970)

> 🧭 **Optional chapter.** This chapter is **entirely optional**: nothing in chapters 1 to 6 or in the volume project depends on it. It is for readers whose data have a **position**: customer addresses, delivery points, geographic zones, sensors. If that is your case, you will see that almost everything we have learned rests on an assumption that space puts under strain: the **independence** of the observations.

The shop now delivers across a whole region. The owner notices things that the tables of the previous chapters cannot express:

- *"Long delivery times come in groups: when a customer in a neighborhood waits a long time, so do the people next door."* One isolated point would not be a problem; a **cluster** of delays points to a problem with a delivery round or a road.
- *"My sales by zone seem to form islands: zones where we sell a lot, surrounded by zones where we sell a lot."* Is this real, or is it the eye seeing shapes in randomness?
- *"I would like to promise a delivery time to a customer before we have ever delivered in their neighborhood."* How do we **predict** a value in a place where nothing has been measured?
- *"Are my local customers really clustered around the shop, or are they scattered at random?"*

Four questions, four tools: **spatial autocorrelation**, the **variogram**, **kriging** and **point processes**. Here they are, in order.

## The path through this chapter

- **9.1 Spatial data and maps**: the three main types of spatial data, how to locate a point on Earth, how to compute a distance **without getting it wrong**, and how to draw an honest map without a base map.
- **9.2 Spatial autocorrelation**: defining "neighbor" with a **weight matrix**, measuring how much neighbors resemble each other with **Moran's I** (derived, computed by hand, then tested by permutations) and **Geary's C**, and finding *where* the islands are with **local** indicators (LISA).
- **9.3 Variogram and kriging**: describing how resemblance **fades with distance**, fitting a model (nugget, sill, range), and **predicting** at an unmeasured point with an **error variance** (kriging, derived with Lagrange multipliers).
- **9.4 Point processes**: when the **positions** themselves are random; complete randomness, clustering or repulsion? The quadrat test, nearest neighbors, Ripley's K function, Monte Carlo envelopes.
- **Chapter summary**, then the **workbook**: guided applications (the full code of this chapter, step by step) and twelve solved exercises.

> 🧭 **How to work with this chapter.** No mapping library is needed (neither `geopandas` nor `pykrige`): everything is written with NumPy, SciPy and matplotlib. This is deliberate. Computing a Moran's I yourself, or solving a kriging system yourself, is the best way to understand what the specialized libraries do afterwards. In return, the maps have **no base map** (that would mean downloading tiles): they are plots of coordinates, plain but honest. To keep the book readable, the simulations and plots run "behind the scenes": you read the results and the figures here, and the full code is in the workbook, chapter 9 (applications 9.1 to 9.7).

> 📦 **The data for this chapter.** The data are **simulated**, with fixed seeds, so that we know the truth and can check that the methods recover it. The setting is a **fictional region**: the cities, the zones and the coordinates are invented.
>
> - A **grid of 12 × 12 fictional zones** (144 zones, each 5 km on a side) with sales per capita that have a *known* spatial autocorrelation (file `data/ch09-zones.csv`), plus a control variable with no spatial structure at all.
> - **200 deliveries** in a square 100 km on a side, with a delivery time in days that varies continuously over space (file `data/ch09-deliveries.csv`).
> - **Point patterns** (customer addresses), simulated directly in the sections that use them.
> - The **coordinates of ten fictional cities** (A to J), written by hand, and the volume's `data/customers.csv` table for the number of customers per city.
>
> The generator for this chapter is in `build/data_ch09.py`; the workbook rebuilds it step by step.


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

```text
largest distance : City G - City J = 366 km
smallest distance: City H - City I = 89 km
symmetric matrix: True | zero diagonal: True
```

On a few pairs, let us measure the error made by two tempting shortcuts: (a) treating degrees as equal units ($111.2\times$ the Euclidean distance in degrees), and (b) flattening the map with the **equirectangular projection** centered on the mean latitude $\varphi_0$ of the cities, $x=R(\lambda-\lambda_0)\cos\varphi_0$ and $y=R(\varphi-\varphi_0)$, then taking the Euclidean distance.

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


![The ten fictional cities (orange points, labeled by their letter) and, for Cities A to E, the number of customers (blue disks, proportional area). Left: a degree of longitude is drawn as long as a degree of latitude, which stretches the map from east to west. Right: the aspect ratio 1/cos(φ) restores the proportions.](figures/ch09-city-map.png)

Two pieces of reading advice. The disks are proportional **in area**, not in radius: if we doubled the radius to show a doubled value, the eye would see an area four times larger, and the chart would lie. And the map on the left, which treats degrees as equal units (this is what `scatter(lon, lat)` does with `aspect="equal"`), distorts distances: the cities look farther apart from east to west than they really are.

The same principle applies to zones: to display one value per zone (areal data), we draw a colored grid (a "choropleth map" in the jargon). Two simulated datasets will run through the rest of the chapter.

| Dataset | File | Contents | Used in |
|---|---|---|---|
| **Zones** (areal) | `data/ch09-zones.csv` | a $12\times12$ grid of 144 fictional zones, each 5 km on a side; sales per capita with a *known* spatial autocorrelation, plus a control variable with no spatial structure at all | 9.2 |
| **Deliveries** (geostatistical) | `data/ch09-deliveries.csv` | 200 addresses in a square 100 km on a side, with the delivery time in days, which varies continuously over space | 9.3 |


![Left: sales per capita by zone (12 × 12 grid). Right: delivery times observed at 200 addresses in a square 100 km on a side.](figures/ch09-chapter-data.png)

The map on the left does not look like "salt and pepper": you can clearly see a patch of low sales in the southeast and patches of high sales in the center and the north. The map on the right is much harder to read: points of similar shades sit side by side, but others are mixed, and the eye hesitates between structure and chance. This is exactly why we need to **put a number** on the impression rather than trust it. But first, a word of caution about the drawing itself.

> ⚠️ **Maps lie easily.** Three classic traps: (1) **the palette**: a sequential ramp (light → dark) suits an ordered quantity, whereas a rainbow invents boundaries that do not exist; (2) **the classes**: cutting a continuous value into five "equal" steps or into quantiles changes the picture completely; (3) **the area**: a large, sparsely populated zone attracts the eye as much as a small, densely populated one. We will come back to the effect of zones in the workbook (the *modifiable areal unit problem*, exercise 9.7).

> ✅ **Key takeaways.**
> - Space breaks **independence**: nearby observations resemble each other, and the usual standard errors are too optimistic.
> - Three families: **geostatistical data** (values at points of a continuous field), **areal data** (one value per zone), **point patterns** (the positions are random). First ask yourself: *what is random?*
> - A degree of longitude is not worth a degree of latitude: $111.2\cos\varphi$ km versus 111.2 km. For distances on Earth, use **haversine** (or project into a local plane in kilometers).
> - A map without a base map is still useful: correct aspect ratio, symbols proportional **in area**, sequential palette.

> 📒 **Practice.** Workbook, chapter 9: application 9.1, exercises 9.1 and 9.2.


## 9.2 Spatial autocorrelation

> 💡 **Intuition.** The map of sales by zone (9.1) seems to be made of islands. To find out whether this impression is real, we ask a simple question: **does the value of a zone resemble the average of its neighbors?** If so, the values are *positively autocorrelated in space*. If neighboring zones are opposites (a high one surrounded by low ones), the autocorrelation is *negative*. If the neighborhood tells us nothing about the value, there is none. Moran's I turns this question into a number, and a permutation test tells us whether that number is larger than what chance would produce.

### 9.2.1 Defining "neighbor": the weight matrix

There is no "natural" notion of neighborhood: it is up to us to **choose** one, and this choice is written as a matrix $W$ of size $n\times n$, the **weight matrix** (or neighborhood matrix). Its entry $w_{ij}\ge0$ says how much zone $j$ counts as a neighbor of zone $i$, with $w_{ii}=0$ (a zone is not its own neighbor). The usual definitions:

- **Rook contiguity**: $w_{ij}=1$ if the zones share a border (a side); **queen contiguity**: if they share a border *or* a corner (on a grid: 4 neighbors versus 8).
- **$k$ nearest neighbors**: $w_{ij}=1$ if $j$ is one of the $k$ points closest to $i$. Convenient for points (addresses), but $W$ is no longer symmetric.
- **Distance band**: $w_{ij}=1$ if the distance between $i$ and $j$ does not exceed a threshold $d$.
- **Inverse distance**: $w_{ij}=1/d_{ij}^{\alpha}$, where close points weigh more.

We almost always **standardize** by row: we divide each row by its sum, so that $\sum_j w_{ij}=1$. Then $(Wz)_i$ is the **average** of the values of the neighbors of $i$, which makes the formulas readable. Let $S_0=\sum_{i,j}w_{ij}$ denote the sum of all the weights (equal to $n$ after row standardization).

Here is a tiny example that we will keep for the hand calculations: a $3\times3$ grid of nine zones numbered from 0 to 8 row by row, with rook contiguity.


The corners have 2 neighbors, the edges 3 and the center 4: in total, $S_0=24$ directed links, that is, 12 shared borders counted in both directions. To get the row-standardized version, we simply divide each row by its sum.


### 9.2.2 Moran's I

Let $y_1,\dots,y_n$ be the observed values, $\bar y$ their mean and $z_i=y_i-\bar y$ the **centered** values. **Moran's I** is

$$I=\frac{n}{S_0}\;\frac{\sum_{i}\sum_{j}w_{ij}\,z_i\,z_j}{\sum_i z_i^2}.$$

Let us read it piece by piece. The numerator $\sum_{ij}w_{ij}z_iz_j$ adds up, for each pair of neighbors, the **product** of their deviations from the mean: it is positive when the two neighbors are on the same side of the mean (both high or both low) and negative when they are on opposite sides. The denominator $\sum z_i^2$ is the total variance (up to a factor), which acts as a **normalization**: $I$ resembles a correlation coefficient between a zone and its neighbors. The factor $n/S_0$ compensates for the number of links.

> 💡 **A geometric reading.** With a row-standardized matrix ($S_0=n$), $I=\dfrac{z^\top Wz}{z^\top z}$. But $Wz$ is the vector of the **averages of the neighboring values**. So $I$ is exactly the **slope of the regression line** of "the average of my neighbors" on "my value": the *Moran scatter plot* ($Wz$ against $z$) shows what the index measures. A slope of 0.6 means: when a zone is 10 above the mean, its neighbors are, on average, 6 above it.

**Worked by hand.** On the $3\times3$ grid with binary weights ($S_0=24$), take the values 1 to 9 arranged row by row: a steady progression, hence neighbors that resemble each other.

$$\begin{pmatrix}1&2&3\\4&5&6\\7&8&9\end{pmatrix},\qquad \bar y=5,\qquad z=\begin{pmatrix}-4&-3&-2\\-1&0&1\\2&3&4\end{pmatrix},\qquad \sum z_i^2=60.$$

The sum $\sum_{ij}w_{ij}z_iz_j$ counts each border twice, once in each direction. Let us compute the 12 products across the borders, grouped by the direction in which the two neighbors are lined up.

- **Horizontal neighbors**: $(-4)(-3)=12$; $(-3)(-2)=6$; $(-1)(0)=0$; $(0)(1)=0$; $(2)(3)=6$; $(3)(4)=12$: total 36.
- **Vertical neighbors**: $(-4)(-1)=4$; $(-1)(2)=-2$; $(-3)(0)=0$; $(0)(3)=0$; $(-2)(1)=-2$; $(1)(4)=4$: total 4.

The sum over the borders is 40, so $\sum_{ij}w_{ij}z_iz_j=2\times40=80$ and

$$I=\frac{9}{24}\times\frac{80}{60}=0.5 .$$

Now the opposite arrangement, a **checkerboard**: 1s and 9s that alternate, so that every zone has only neighbors very different from itself. Here $\bar y=41/9$, the zones with a 1 have $z=-32/9$, those with a 9 have $z=+40/9$, and each border links a 1 to a 9 (product $-1280/81$). There are 12 borders, so $\sum_{ij}w_{ij}z_iz_j=-2\times12\times1280/81$, and $\sum z^2=11520/81$. Working it all out, $I=\frac{9}{24}\times\frac{-30720}{11520}=-1$: an almost maximal negative autocorrelation. Let us check both calculations, then the row-standardized version.

```python
def moran(y, W):
    """Moran's I of y for the weight matrix W (standardized or not)."""
    z = np.asarray(y, dtype=float) - np.mean(y)
    return len(z) / W.sum() * (z @ W @ z) / (z @ z)

progression = np.arange(1, 10)
checkerboard = np.array([1, 9, 1, 9, 1, 9, 1, 9, 1], dtype=float)
print("progression 1..9, binary weights      :", round(moran(progression, W3), 4))
print("checkerboard,     binary weights      :", round(moran(checkerboard, W3), 4))
print("progression 1..9, standardized weights:", round(moran(progression, W3s), 4))
print("E[I] without autocorrelation, n = 9   :", round(-1 / (9 - 1), 4))
```
<!--output-->
```text
progression 1..9, binary weights      : 0.5
checkerboard,     binary weights      : -1.0
progression 1..9, standardized weights: 0.5556
E[I] without autocorrelation, n = 9   : -0.125
```

The values 0.5 and −1 match our hand calculations. The standardized version gives a slightly different number: the **choice of $W$ is part of the model**, and it must be reported with the result.

> 📐 **What is $I$ worth when there is no autocorrelation?** Under the null hypothesis "the values are exchangeable" (no relation to position), any permutation of the $y_i$ over the zones is as plausible as any other. For $i\ne j$, $\mathbb E[z_iz_j]=\frac{1}{n(n-1)}\sum_{a\ne b}z_az_b=\frac{(\sum_a z_a)^2-\sum_a z_a^2}{n(n-1)}=-\frac{\sum_a z_a^2}{n(n-1)}$, because $\sum_a z_a=0$. Since $w_{ii}=0$, it follows that
>
> $$\mathbb E[I]=\frac{n}{S_0}\,\frac{\sum_{i\ne j}w_{ij}\,\mathbb E[z_iz_j]}{\sum z_i^2}=\frac{n}{S_0}\cdot S_0\cdot\frac{-1}{n(n-1)}=-\frac{1}{n-1}.$$
>
> This is not exactly 0 (the constraint "the mean of the $z$ is zero" induces a very slight negative correlation), but for $n=144$ zones, $-1/143\approx-0.007$: negligible. For $n=9$, the expected value is $-0.125$, which is far from negligible: we do **not compare** a small Moran's I to zero but to $-1/(n-1)$.

**Making sense of the observed value: two routes.** What value of $I$ counts as "large"? We need to know the distribution of $I$ under the null hypothesis.

1. **Normal approximation.** If we assume that the $y_i$ are normal, the variance of $I$ is known:
$$\operatorname{Var}(I)=\frac{n^2S_1-nS_2+3S_0^2}{(n^2-1)S_0^2}-\mathbb E[I]^2,$$
with $S_1=\frac12\sum_{ij}(w_{ij}+w_{ji})^2$ and $S_2=\sum_i\big(\sum_j w_{ij}+\sum_j w_{ji}\big)^2$. We then form $z_I=(I-\mathbb E[I])/\sqrt{\operatorname{Var}(I)}$ and compare it to a standard normal distribution.
2. **Permutations.** Simpler, and with no assumption about the distribution: we **shuffle** the values over the zones $B$ times, recompute $I$ each time, and see where the observed value falls among these $B$ values. This is the *permutation test* of volume I (section 3.7.4), applied to space. The one-sided p-value for positive autocorrelation is $\dfrac{1+\#\{I^*\ge I_{\text{obs}}\}}{B+1}$.

Let us apply them to our 144 zones, with queen contiguity (8 neighbors). The sales were produced by a **spatial autoregressive model** (SAR): we start from independent noise $e_i$ and propagate it through space with $z=(I-\rho W)^{-1}e$ (here $I$ is the identity matrix), so that each zone is a reflection of its neighbors, with strength $\rho=0.9$ (the generator is in `build/data_ch09.py`, and the workbook rebuilds it step by step in application 9.2).


We have two variables: `sales_per_capita` (structured in space) and `sales_noise` (independent noise, with **no** spatial structure; its mean and standard deviation are of the same order as those of the other variable, without being identical). This second variable is our *control*: a good index should see only chance in it.

```text
        variable       I      E[I]  std_dev       z  p_normal  p_permutation  sd_perm
sales_per_capita  0.6207 -0.006993  0.04429   14.17 6.802e-46         0.0001  0.04468
     sales_noise -0.0214 -0.006993  0.04429 -0.3253    0.6275         0.6132  0.04445
```

The structured variable has a clearly positive Moran's I and a p-value equal to the smallest one we can get with $B=9999$ permutations (never 0: the $+1$ in the numerator stands for the observed value itself). The control, on the other hand, is close to $-1/(n-1)$ and its p-value is high. Notice too that the standard deviation obtained by permutations is close to that of the normal formula: two routes, one conclusion.

> ⚠️ **Moran's I is not $\rho$.** We produced the data with $\rho=0.9$, yet $I\ne0.9$. The parameter $\rho$ of a SAR model and Moran's I measure dependence **on different scales**: $\rho$ governs how a shock spreads from one zone to the next, whereas $I$ summarizes the average resemblance between **direct** neighbors. Strong propagation ($\rho$ close to 1) produces large patches, but the resemblance between two immediate neighbors remains partial. Never compare $I$ to a probability or to a coefficient of the model.

The **Moran scatter plot** (the average of the neighbors against the value of the zone) and the histogram of the null distribution show more clearly what $I$ measures:


![Left: Moran scatter plot of sales per capita; the slope of the line is Moran's I. Right: distribution of I when the values are shuffled at random over the zones (null hypothesis), and the observed value.](figures/ch09-moran.png)

The slope of the scatter plot is **equal** to Moran's I, as announced. The histogram on the right shows the distribution of $I$ when the values are assigned at random: centered on a number close to zero, with a spread of about 0.05. The observed value is far to the right of this distribution: chance does not produce such an alignment.

**Sensitivity to the choice of $W$.** Does the result depend on our definition of the neighborhood? Let us recompute $I$ with five definitions, built from the **distances** between the centers of the zones, which is how one proceeds with arbitrary points in space.

```text
                definition  mean_neighbors     I  I_control  p_permutation
   rook (distance <= 5 km)           3.667 0.627     -0.034          0.001
queen (distance <= 7.1 km)           7.028 0.621     -0.021          0.001
                10 km band          10.361 0.572      0.009          0.001
       4 nearest neighbors           4.000 0.618     -0.013          0.001
       8 nearest neighbors           8.000 0.607      0.011          0.001
```

All the choices give a clearly positive index and the smallest possible p-value, and the control stays close to zero. But **the value of $I$ changes**: the wider the neighborhood, the more we mix zones that have little in common, and the lower the index. The rule to remember: a conclusion such as "there is autocorrelation" should not depend on the choice of $W$, whereas the **value** of $I$ only makes sense for a given $W$. So we always report the definition we chose.

### 9.2.3 Geary's C

Moran's I compares each zone **with the mean** (through the deviations $z_i$). Geary's C compares neighboring zones directly **with each other**:

$$C=\frac{n-1}{2S_0}\;\frac{\sum_{i}\sum_{j}w_{ij}\,(y_i-y_j)^2}{\sum_i z_i^2}.$$

The numerator is the sum of the squared **differences** between neighbors, which will be small if neighbors resemble each other. Without autocorrelation, $\mathbb E[C]=1$. A value **below 1** indicates positive autocorrelation; above 1, negative autocorrelation. The scale is therefore reversed compared with Moran. Geary's C is more sensitive to **local differences** (at the scale of a pair of neighbors), while Moran's I, which goes through the global mean, is more sensitive to the overall structure.

> 📐 **The link with the variogram (9.3).** The term $\frac12(y_i-y_j)^2$ is exactly the *semivariance* of a pair, the building block of the variogram. Geary's C is therefore, up to a normalization, an average of semivariances **over neighboring pairs** divided by the total variance. It is a first approximation of the variogram at a single distance.

```text
        variable      C  mean_perm  p_perm (small C)
sales_per_capita 0.3950     1.0033            0.0010
     sales_noise 0.9909     0.9997            0.4030
```

The two indices tell the same story: the structured variable has a $C$ well below 1, and the control is close to 1.

### 9.2.4 Where are the islands? Local indicators (LISA)

A single number for the whole map does not say **where** the islands are. **Local indicators of spatial association** (LISA) break Moran's I down into one contribution per zone:

$$I_i=\frac{z_i}{m_2}\sum_j w_{ij}\,z_j,\qquad m_2=\frac1n\sum_k z_k^2 .$$

With a row-standardized matrix, the sum of the $I_i$ is exactly $n\,I$. Each $I_i$ is positive when zone $i$ and its neighbors are on the same side of the mean. The sign of $z_i$ and that of the neighbors' average $(Wz)_i$ give the **four quadrants** of the Moran scatter plot:

- **HH**: a high zone surrounded by high zones (an **island of high values**);
- **LL**: a low zone surrounded by low zones (an island of low values);
- **HL / LH**: a high zone surrounded by low ones (or the reverse), which are local **outliers**.

To find out whether an $I_i$ is significant, we use a **conditional permutation**: we keep the value of zone $i$ fixed, shuffle the other values over the other zones, and recompute $I_i$. But beware: we are running **144 tests at once**. As in volume I (section 3.5.5), without a correction we would expect about 7 false positives (5% of 144) even on data with no structure; we will use the **Benjamini–Hochberg** procedure.

```text
        variable  sum_Ii/n  I_global  raw p<0.05  significant (BH)  HH  LL  HL  LH
sales_per_capita    0.6207    0.6207          49                35  11  22   0   2
     sales_noise   -0.0214   -0.0214           5                 0   0   0   0   0
```

The first column checks the property stated above: the mean of the $I_i$ is indeed the global Moran's I. On the control, 5 zones out of 144 (3%, roughly the 5% expected by chance) stand out with the raw p-value: this is the price of multiple testing. The Benjamini–Hochberg correction removes **all** of them (0 significant zones). On the structured variable, 49 zones are significant before correction and 35 after: 11 zones in islands of high values (HH), 22 in islands of low values (LL) and 2 outliers (LH). Let us look at the map of the significant zones.


![Map of the significant local Moran indicators (Benjamini–Hochberg at 5%). Left, sales per capita: islands of high (red) and low (blue) values. Right, the control without spatial structure: no zone is significant.](figures/ch09-lisa.png)

The map on the left **locates** the islands: the global index said *that there are some*, the local indicators say *where*. On the right, the control map is empty.

> ⚠️ **Two precautions.** (1) The local indicators are **not independent** (neighboring zones share neighbors), so the actual rate of false positives is poorly controlled even with the Benjamini–Hochberg correction: treat the flagged zones as **leads to investigate**, not as discoveries. (2) Zones **on the edge** of the map have fewer neighbors: their indicators are noisier (we measure this in the workbook, exercise 9.8).

### 9.2.5 Why it matters: the regression that sees relationships that do not exist

Back to the warning of 9.1.1: autocorrelation makes the usual standard errors **too small**. Let us measure this. We simulate **two variables with no link whatsoever** (two independent SAR spatial fields, with the same strength $\rho=0.9$ as above), regress one on the other by ordinary least squares and test the slope at the 5% level. If the method is honest, we should wrongly reject in about **5%** of cases. We repeat this 1,000 times.

```text
OLS: proportion of rejections at 5% although there is NO link: 0.459
variance of one zone: 3.9 | variance of the mean of 144 zones: 0.706 | if independent, it would be 0.027
effective number of independent observations: 5.5 out of 144
```

The result is unequivocal: instead of the promised 5%, the usual test wrongly rejects in **46%** of cases, almost one time in two. And for estimating a mean, our 144 zones are worth about **5.5 independent observations**: the variance of the mean is 0.71, versus 0.027 if the zones were independent. The usual test assumes independent errors; here they are not, and the standard error of the slope is underestimated by a large factor.

> 💡 **The remedy, in principle.** The dependence must be taken into account in the calculation. If we **knew** the covariance structure $\Sigma$ of the errors, we would apply **generalized least squares** (GLS), that is, least squares on *whitened* data. For our SAR model, the whitening is explicit: multiplying the vector $y$ by $(I-\rho W)$ "undoes" the propagation. Let us check that this restores the level of the test, assuming here that $\rho$ is known (the ideal case; in practice we estimate it).

```text
GLS with known rho: proportion of rejections at 5%: 0.053
Moran's I of the OLS residuals (first pair): 0.425 | permutation p-value: 0.001
```

With generalized least squares, the level of the test falls back to 5.3%, very close to the nominal 5%. And, as the last line shows, there is a simple **warning signal** for a real analysis: compute Moran's I on the **residuals** of the model. If it is significant, the errors are not independent and the usual standard errors should be discarded.

> 💡 **In practice.** We do not know $\rho$: we estimate it with a **spatial autoregressive model** (the *spatial lag* or the *spatial error model*, estimated by maximum likelihood), or we model the covariance with a variogram (section 9.3, universal kriging), or we use **standard errors that are robust by spatial blocks**. The exact tools are beyond the scope of this chapter, but the message is general: *if your observations are close together in space, test the autocorrelation of the residuals before reading your p-values.*

> ✅ **Key takeaways.**
> - To talk about autocorrelation, you must **define the neighborhood**: a weight matrix $W$ (contiguity, $k$ neighbors, distance band), almost always row-standardized. This choice is part of the result.
> - **Moran's I**: $I=\frac{n}{S_0}\frac{\sum w_{ij}z_iz_j}{\sum z_i^2}$. With a standardized $W$, it is the slope of "average of the neighbors" against "value of the zone". Under the null hypothesis, $\mathbb E[I]=-1/(n-1)$; we test it by **permutations**.
> - **Geary's C** ($\mathbb E[C]=1$, $C<1$ for positive autocorrelation) is more sensitive to local differences.
> - **Local indicators** (LISA) say *where* the islands (HH, LL) and the outliers (HL, LH) are; with 144 tests, you must **correct** (Benjamini–Hochberg).
> - Ignoring autocorrelation leads you to **reject wrongly** far more often than 5% of the time: test Moran's I on the residuals before believing a p-value.

> 📒 **Practice.** Workbook, chapter 9: applications 9.2 and 9.3, exercises 9.3, 9.4, 9.7, 9.8 and 9.9.


## 9.3 Variogram and kriging

> 💡 **Intuition.** The owner wants to promise a delivery time to a customer in a neighborhood where nobody has ever received a delivery. What can we say? Deliveries **close** to that address are informative, those far away are less so, and two deliveries next door to each other repeat themselves (they carry roughly the same information). The **variogram** measures how fast the resemblance between two measurements fades as the distance grows. **Kriging** uses it to build, at any point, the **best weighted average** of the neighboring measurements, with a **margin of error**.

### 9.3.1 From correlation between neighbors to a function of distance

In 9.2, the resemblance between neighbors was summarized by a single number (Moran's I) for a fixed definition of the neighborhood. In geostatistics, we describe the whole curve: *how resemblance depends on the distance $h$ between two points*.

The basic model writes the measurement at a point $s$ of the plane as the sum of a mean level, a field that varies smoothly and a measurement noise:

$$Z(s)=\mu+S(s)+\varepsilon(s).$$

We assume that the field is **stationary**: its mean $\mu$ is the same everywhere, and the dependence between two points depends only on the **vector** that separates them, not on where they are. (The minimal assumption, called *intrinsic*, only requires the **differences** $Z(s+h)-Z(s)$ to be stationary.) We then define the **semivariogram**

$$\gamma(h)=\tfrac12\,\mathbb E\big[(Z(s+h)-Z(s))^2\big],$$

half the mean squared difference between two measurements separated by $h$. It is zero at the origin ($\gamma(0)=0$) and usually increases with $h$: the farther apart two points are, the less they resemble each other. Three numbers describe the curve:

- the **nugget** $c_0$: the value of $\gamma$ just after 0. It combines the measurement noise and the variations at a scale smaller than the minimum distance between points. Even two very close measurements are not perfectly alike;
- the **sill**: the value of $\gamma$ once the curve levels off. It is the total variance of the process ($c_0+c$);
- the **range** $a$: the distance beyond which two points resemble each other no more than chance would have it: two points farther apart than the range are (almost) independent.

> 📐 **Link with the covariance.** If the process has finite variance $C(0)$ and covariance $C(h)=\operatorname{Cov}(Z(s),Z(s+h))$, then
> $$\gamma(h)=\tfrac12\operatorname{Var}\big(Z(s+h)-Z(s)\big)=\tfrac12\big[C(0)+C(0)-2C(h)\big]=C(0)-C(h).$$
> So the variogram is the covariance "turned upside down": $\gamma$ goes up when $C$ goes down, and the sill equals $C(0)$. The variogram is more general (it also exists when the variance is infinite) and it can be **computed directly from the data**, which explains why it is the standard tool.

**Worked by hand.** Four measurements on a line, at positions 0, 1, 2 and 3 km, with values 2, 3, 5 and 4. At a distance of 1 km there are three pairs (0-1, 1-2, 2-3), whose squared differences are $(3-2)^2=1$, $(5-3)^2=4$ and $(4-5)^2=1$: $\hat\gamma(1)=\frac{1+4+1}{2\times3}=1.0$. At 2 km, two pairs (0-2, 1-3): $\frac{(5-2)^2+(4-3)^2}{2\times2}=\frac{9+1}{4}=2.5$. At 3 km, a single pair: $\hat\gamma(3)=\frac{(4-2)^2}{2}=2.0$. The divisor is **twice the number of pairs**, hence the "semi" in the name.

### 9.3.2 The empirical variogram

With $n$ points, the classical estimator of the semivariance at distance $h$ is

$$\hat\gamma(h)=\frac{1}{2\,|N(h)|}\sum_{(i,j)\in N(h)}(z_i-z_j)^2,$$

where $N(h)$ is the set of pairs whose distance is "roughly" $h$ (we cut the distances into **bins** of fixed width) and $|N(h)|$ is their number. We programmed it (workbook, application 9.4) and first validated it on the four points above: here is its output, with the number of pairs in each bin.

```text
  h  gamma  pairs
1.0    1.0      3
2.0    2.5      2
3.0    2.0      1
```

The three rows match our hand calculations: 1.0, 2.5 and 2.0. Now for the 200 deliveries. They were produced by a generator (`build/data_ch09.py`, rebuilt in the workbook, application 9.4) whose settings are the **truth** we will try to recover (we will look at it only after the analysis): a stationary Gaussian random field with exponential covariance, observed with measurement noise. The 200 delivery times have a mean of 4.27 days and a variance of 1.21 days².


Let us compute the empirical variogram of these data, with 5 km bins up to 50 km (half the size of the domain: beyond that, pairs become scarce and depend on the shape of the domain; this is the usual rule of thumb).

```text
     h  gamma  pairs
 3.328  0.473    139
 7.817  0.784    384
12.655  1.057    683
17.572  1.265    849
22.550  1.250    992
27.537  1.190   1193
32.569  1.150   1278
37.539  1.211   1237
42.466  1.373   1332
47.408  1.426   1343
```

The table shows a variogram that **rises and then levels off**: the behavior expected of a stationary process. Notice too that the number of pairs grows with distance (there are many more distant pairs than close pairs), so that the first bins, precisely the ones that matter most for estimating the nugget, are also the least reliable.

> ⚠️ **The empirical variogram is noisy.** Each point $\hat\gamma(h)$ is an average of squared differences, an estimator that is sensitive to extreme values and strongly **correlated** from one bin to the next (the same points take part in many pairs). The choice of the bin width is a compromise: narrow bins give a detailed but noisy curve, while wide bins blur the shape near the origin. Robust estimators exist (Cressie–Hawkins, which uses the square root of the absolute differences), but the classical estimator remains the reference for roughly Gaussian data.

### 9.3.3 Variogram models and fitting

A set of 10 points cannot be used directly: we need a **function** $\gamma(h)$ for every distance $h$, and not just any function. It must guarantee that a variance computed with it is never negative (we say that $-\gamma$ must be *conditionally positive definite*). So we do not pick a curve at random: we use a family of **valid** models. Three are standard, where $c_0$ is the nugget, $c$ the partial sill (total sill $c_0+c$) and $a$ the range parameter:

| Model | $\gamma(h)$ for $h>0$ | Practical range | Shape near the origin |
|---|---|---|---|
| **Spherical** | $c_0+c\left(\frac{3h}{2a}-\frac{h^3}{2a^3}\right)$ if $h<a$, otherwise $c_0+c$ | $a$ (reached exactly) | linear |
| **Exponential** | $c_0+c\,(1-e^{-h/a})$ | $3a$ (95% of the sill) | linear |
| **Gaussian** | $c_0+c\,(1-e^{-(h/a)^2})$ | $\sqrt3\,a$ | **parabolic** (very smooth) |

The **practical range** is the distance at which the variogram reaches 95% of its sill. By convention it is $a$ for the spherical model (which reaches its sill exactly there), $3a$ for the exponential (which never quite reaches its sill) and $\sqrt 3\,a$ for the Gaussian. The behavior near the origin reflects how smooth the phenomenon is: a linear variogram corresponds to a continuous but rough field, a parabolic variogram to a very smooth field.

To fit a model, we look for the $(c_0,c,a)$ that bring the model close to the empirical points by **weighted least squares**. Bins with many pairs are more reliable, and those where $\gamma$ is small have a lower variance, hence the (Cressie) weights $|N(h)|/\gamma_{\text{model}}(h)^2$. Writing $N_k$ for the number of pairs in bin $k$, we minimize $\sum_k N_k\big(\hat\gamma_k/\gamma_k(\theta)-1\big)^2$.

```text
      model  nugget  partial_sill  total_sill  param_a  practical_range_km  criterion
  spherical   0.215         1.065       1.280   20.792              20.792     48.096
exponential   0.038         1.277       1.315    8.136              24.407     47.196
   Gaussian   0.390         0.893       1.283   10.436              18.075     48.425
```

The three models suggest similar **total sills** (between 1.28 and 1.32), but different splits between nugget and range: the exponential model finds an almost zero nugget and a practical range of about 24 km, the Gaussian a nugget of 0.39 and a range of 18 km. Their fitting **criteria** are very close (47.2 for the exponential, 48.1 and 48.4 for the other two): the exponential is slightly better, but **the data cannot settle** which shape is right. Let us look at them on the figure.


![Empirical variogram (points, whose size grows with the number of pairs) and three fitted models. The dashed line is the empirical variance of the data, close to the sill.](figures/ch09-variogram.png)

> 🧪 **The ground truth.** The data are simulated, so we know the right answer. It is a field with exponential covariance $C(h)=1.0\,e^{-h/12}$, that is, a partial sill $c=1.0$ and a parameter $a=12$ (practical range 36 km), observed with a **nugget** of $0.4$ (total sill $1.4$). Compare this with the "exponential" row of the table: the **total sill** is recovered well (1.32 versus 1.4), but the **nugget** is badly underestimated (0.04 versus 0.4), and so is the **practical range** (24 km versus 36 km). What is easy to estimate is the total variance; what is hard is how it splits between measurement noise and spatial dependence. What follows shows that this is not a quirk of our draw.

**Is this fit typical?** A single series of 200 measurements is a single draw; it is fair to wonder what would happen with other draws of the same process. Let us run the experiment: we repeat the simulation with 30 different seeds, refit the exponential model each time and look at the spread of the estimated parameters.

```text
                 truth  median  10th pct  90th pct
nugget             0.4    0.35      0.10      0.54
partial_sill       1.0    1.04      0.78      1.38
param_a           12.0    9.64      5.29     17.33
practical_range   36.0   28.92     15.88     52.00
total_sill         1.4    1.38      1.05      1.63
```

> ⚠️ **What to remember from this experiment.** Over 30 draws, the total sill is estimated fairly precisely (median 1.38 for a true value of 1.4), but the nugget varies from 0.10 to 0.54 (between the 10th and the 90th percentile) and the practical range from 16 to 52 km, for true values of 0.4 and 36 km. The **median** of the practical range (29 km) is itself below the truth: the fit tends to underestimate it. The nugget of our draw (0.04) is in the lower tail of the distribution; its range (24 km), a little below the median, is quite ordinary. So even with 200 points, the variogram parameters are **imprecise**: the nugget and the range are especially hard to identify, because both are decided in the very first distance bins, which contain few pairs. This is not a flaw in the program, it is the nature of the problem. Two practical consequences: (1) never present a fitted variogram as an established fact, and (2) as we will see, **kriging** predictions are fortunately not very sensitive to small errors in the variogram.

### 9.3.4 Kriging: the best weighted average

We want to predict $Z(s_0)$ at a point $s_0$ where we have not measured. Let us look for a predictor in the form of a **weighted average** of the $n$ measurements:

$$\hat Z(s_0)=\sum_{i=1}^n\lambda_i\,Z(s_i),\qquad \sum_i\lambda_i=1.$$

The constraint $\sum\lambda_i=1$ guarantees that the predictor is **unbiased** when the mean $\mu$ is constant *but unknown* (this is **ordinary kriging**): $\mathbb E[\hat Z]=\mu\sum\lambda_i=\mu$. Among all possible weights, we want those that **minimize the mean squared error** $\mathbb E[(\hat Z(s_0)-Z(s_0))^2]$.

> 📐 **Derivation.** Thanks to the constraint, the error can be rewritten $Z(s_0)-\hat Z(s_0)=\sum_i\lambda_i\big(Z(s_0)-Z(s_i)\big)$: it is a combination of **increments**, whose moments we know from the variogram. For two increments $a=Z(s_0)-Z(s_i)$ and $b=Z(s_0)-Z(s_j)$, we have $ab=\tfrac12\big[a^2+b^2-(a-b)^2\big]$ and $a-b=Z(s_j)-Z(s_i)$, so $\mathbb E[ab]=\gamma_{i0}+\gamma_{j0}-\gamma_{ij}$, writing $\gamma_{ij}=\gamma(\|s_i-s_j\|)$. Using $\sum\lambda=1$, it follows that
>
> $$\sigma_K^2(\lambda)=\sum_i\sum_j\lambda_i\lambda_j(\gamma_{i0}+\gamma_{j0}-\gamma_{ij})=2\sum_i\lambda_i\gamma_{i0}-\sum_i\sum_j\lambda_i\lambda_j\gamma_{ij}=2\lambda^\top\gamma_0-\lambda^\top\Gamma\lambda,$$
>
> where $\Gamma=(\gamma_{ij})$ and $\gamma_0=(\gamma_{i0})_i$. We minimize under the constraint $\mathbf 1^\top\lambda=1$ with a **Lagrange multiplier** $m$ (as in volume I, section 1.3.5): $\mathcal L=2\lambda^\top\gamma_0-\lambda^\top\Gamma\lambda-2m(\mathbf 1^\top\lambda-1)$. Setting the gradient in $\lambda$ to zero: $\gamma_0-\Gamma\lambda-m\mathbf 1=0$. So the system to solve is
>
> $$\begin{pmatrix}\Gamma&\mathbf 1\\\mathbf 1^\top&0\end{pmatrix}\begin{pmatrix}\lambda\\m\end{pmatrix}=\begin{pmatrix}\gamma_0\\1\end{pmatrix},\qquad\boxed{\hat Z(s_0)=\lambda^\top Z},\qquad\boxed{\sigma_K^2=\lambda^\top\gamma_0+m}.$$
>
> (For the variance: $\Gamma\lambda=\gamma_0-m\mathbf 1$ gives $\lambda^\top\Gamma\lambda=\lambda^\top\gamma_0-m$, so $\sigma_K^2=2\lambda^\top\gamma_0-(\lambda^\top\gamma_0-m)=\lambda^\top\gamma_0+m$.)

Three things to notice in this system. (1) The weights depend **on the distances between the measurement points** (the matrix $\Gamma$, which knows that two neighboring points are redundant) *and* on the distance from each point to the target ($\gamma_0$): this is more than simple inverse-distance weighting. (2) The kriging variance $\sigma_K^2$ depends **only on the geometry and the variogram**, not on the measured values. (3) The system is linear, of size $(n+1)$: a single call to `numpy.linalg.solve`.

**Worked by hand.** Take the simplest case: one dimension, a **linear** variogram $\gamma(h)=h$, two measurement points at $x=0$ (value 10) and $x=3$ (value 16), and a target at $x=1$. Then $\Gamma=\begin{pmatrix}0&3\\3&0\end{pmatrix}$ and $\gamma_0=(1,2)^\top$. The system reads $3\lambda_2+m=1$, $3\lambda_1+m=2$, $\lambda_1+\lambda_2=1$. Subtracting the first equation from the second, $3(\lambda_1-\lambda_2)=1$, so $\lambda_1=\tfrac23$, $\lambda_2=\tfrac13$ and $m=0$. The prediction is $\tfrac23\times10+\tfrac13\times16=12$ and the variance $\lambda^\top\gamma_0+m=\tfrac23+\tfrac23+0=\tfrac43$. This result carries a lesson: **in this particular case, kriging is linear interpolation** (from 10 to 16 over three km, hence 12 at 1 km). Let us check it in a few lines: the bordered system is built by blocks and solved in a single call.


```python
x, z1, x0 = np.array([0.0, 3.0]), np.array([10.0, 16.0]), 1.0           # two measurements, one target
gam = lambda h: np.abs(h)                                                 # linear variogram  γ(h) = h
A = np.block([[gam(x[:, None] - x[None, :]), np.ones((2, 1))],            # bordered matrix  [[Γ, 1], [1ᵀ, 0]]
              [np.ones((1, 2)), np.zeros((1, 1))]])
sol = np.linalg.solve(A, np.append(gam(x - x0), 1.0))                     # right-hand side  (γ0, 1)
lam, m = sol[:2], sol[2]
print("weights:", lam.round(4), "| prediction:", round(float(lam @ z1), 4), "| variance:", round(float(lam @ gam(x - x0) + m), 4))
```
<!--output-->
```text
weights: [0.6667 0.3333] | prediction: 12.0 | variance: 1.3333
```

We recover the weights $\frac23,\frac13$, the prediction 12 and the variance $\frac43$ of the hand calculation. Back to the deliveries, with the fitted **exponential** model. Let us first predict at one specific point, for example the address $(40,\,60)$, and examine the weights.

```text
prediction at (40, 60): 4.75 days | kriging standard deviation: 0.77 days
sum of the weights: 1.0 | negative weights: 29 out of 200 | smallest: -0.026 | largest: 0.532
 distance_km  weight  delivery_days
       2.724   0.532          4.753
       4.740   0.158          4.849
       6.420   0.105          3.997
       8.405   0.102          5.156
      11.762   0.054          5.439
      11.745   0.032          3.196
```

The largest weights go to the deliveries **closest** to the target (the largest, 0.53, belongs to the one 2.7 km away), they sum to 1, and 29 of the 200 weights are **negative** (but very small, as the smallest of them shows): this is not an anomaly. When one point hides others behind it (the *screening effect*), kriging can give a slightly negative weight to the hidden point. An ordinary average would never do that.

> 💡 **Kriging is an exact interpolator.** If the target is one of the measurement points, the system gives weight 1 to that point and 0 to the others: the prediction returns the measurement and the variance is zero. This is true here even with a nugget, because we treat it as a property of the measurement (the measured point is known). If instead the nugget represents noise that we want to *filter out*, we use a variant that smooths instead of interpolating (not covered here).

### 9.3.5 A prediction map and an uncertainty map

Let us now predict at each of the 625 points of a regular grid (the `truth` dataset also contains the **true** field at these points, thanks to the simulation) and compare three methods: the **global mean**, **inverse distance squared** weighting (IDW, a weighted average without a variogram) and kriging.

```text
RMSE against the TRUE field on the 625 grid points:
  global mean        : 0.916
  inverse distance^2 : 0.671
  ordinary kriging   : 0.645
kriging standard deviation: from 0.35 to 1.08 days (mean 0.77)
```

Let us draw the true field, the kriging prediction and the kriging standard deviation.


![From left to right: the true field of delivery times (known because it is simulated), the ordinary kriging prediction from the 200 measurements, and the standard deviation of the kriging error (the black dots are the 200 measured deliveries). Uncertainty is low near the measurements and rises in the areas far from them.](figures/ch09-kriging.png)

Against the true field, kriging has a root mean squared error of 0.645 days, versus 0.916 for the global mean (30% less) and 0.671 for inverse distance: IDW does almost as well (a 4% gap), a reminder that a well-chosen weighted average is already a good predictor. The decisive advantage of kriging is not there, but in the map on the right. The map in the center reproduces the large structures of the true field, only smoother (kriging is an average: it **smooths**, and so it underestimates the extremes). The map on the right is specific to kriging: it says **where the prediction is reliable**, before a single delivery has been made there. In practice, this is the map that guides the choice of the **next measurement points**: we go and measure where the uncertainty is greatest.

What does this uncertainty depend on? Let us measure it: for each grid point, we take the distance to the nearest measurement point and look at how the kriging standard deviation changes with it, then we compare the points close to an edge of the domain with the others.

```text
correlation between the kriging standard deviation and the distance to the nearest point: 0.924
  grid points 0-2 km from a measurement: 145 points, mean standard deviation 0.59 days
  grid points 2-4 km from a measurement: 252 points, mean standard deviation 0.77 days
  grid points 4-6 km from a measurement: 173 points, mean standard deviation 0.87 days
  grid points 6-10 km from a measurement:  54 points, mean standard deviation 0.97 days
mean standard deviation within 8 km of an edge: 0.779 | in the interior: 0.770
```

The kriging standard deviation is almost an increasing function of the distance to the nearest measurement (correlation of 0.92): from 0.59 days within 2 km of a measurement to 0.97 days between 6 and 10 km. No **edge effect** appears here (0.78 days near the edges versus 0.77 in the interior): with 200 points spread uniformly over the square, the edges are covered as well as the center. It would show up with a sparser sample, or one concentrated in the center, where the points on the edge would have neighbors on one side only.

### 9.3.6 Evaluating honestly: cross-validation

Comparing with the true field is possible only on simulated data. In a real study, we evaluate by **cross-validation**: we set aside part of the measurements, predict them with the rest, and compare. Our file contains a `fold` column (five folds of 40 points). To be honest, we must **refit the variogram for each fold, on the training data only**: otherwise the variogram would have "seen" the points to be predicted.

```text
         RMSE (days)  mean bias
mean           1.097      0.000
IDW            0.994      0.040
kriging        0.969      0.023

standardized kriging residuals: mean = -0.021, variance = 1.710  (target: 0 and 1)
coverage of the 95% kriging intervals: 0.895
```

Three readings. **(1)** The three methods are compared on **the same** 200 predictions: kriging has the smallest error (0.969 days), ahead of IDW (0.994), which is itself better than the global mean (1.097). The advantage of kriging over IDW is slim (2.5%): on this dataset, the quality of the point predictions does not clearly separate the two. **(2)** Kriging also provides an **error standard deviation**. We check it with the *standardized* residuals $(z-\hat z)/\sigma_K$, which should have a mean close to 0 and a variance close to 1 if the error bars are well calibrated, and with the **coverage** of the intervals $\hat z\pm1.96\,\sigma_K$. The mean of the standardized residuals is indeed close to 0 (−0.02), but their **variance is 1.71** and the coverage is only 89.5% instead of 95%. **(3)** So the error bars are **too optimistic**: too narrow by a factor of $\sqrt{1.71}\approx1.3$. The cause is the one we saw when fitting: a variogram estimated with too small a nugget (0.04 instead of 0.4) claims a prediction more precise than it really is. Kriging gives **good predictions** even with an approximate variogram, but its **error bars** inherit all the uncertainty of the variogram.

> 💡 **A remark on the error measure.** Our target in this validation is the **noisy measurement** $Z$ (what we would observe), which contains the nugget. Part of the error is therefore irreducible, however good the model: even perfect kriging cannot predict measurement noise. This is why the cross-validation RMSE is higher than the one computed above against the noise-free field.

**An alternative without a variogram: spline smoothing.** We can also predict the delivery time as a smooth function $f(x,y)$ of the coordinates, with a **thin plate spline**, as `mgcv` does in R (the generalized additive model of section 2.5 of this volume). The same cross-validation protocol, with the same folds, was applied to a spline (the R code is in the workbook, application 9.4):


The spline has an error of 0.974 days, almost identical to that of kriging (0.969), which is no surprise: both are **linear smoothers** of the same type, and kriging with an exponential variogram has a similar interpretation. The specific advantages of kriging are (1) an **explicit model of the dependence** (nugget and range, which can be interpreted), and (2) built-in **prediction variances** (the spline provides them too, through its standard errors, under other assumptions).

### 9.3.7 The limits: trend, anisotropy, extrapolation

**If the mean is not constant.** The variogram assumes a stationary process. If the mean varies over space (a **trend**: for example, delivery times increase with the distance from the warehouse), the empirical variogram **keeps rising without ever leveling off**, because distant pairs also differ in their mean level. Let us illustrate this by adding to the delivery times a linear trend of $0.04$ days per km toward the east, then removing it by regression before computing the variogram.

```text
trend estimated by regression:  [ 4.325e+00  4.200e-02 -3.000e-03] (constant, slope in x, slope in y)
   h  no_trend  with_trend  trend_removed
 7.8      0.78        0.84           0.78
17.6      1.27        1.41           1.27
27.5      1.19        1.50           1.19
37.5      1.21        1.79           1.22
47.4      1.43        2.36           1.42
57.4      1.35        2.64           1.35
67.4      1.21        3.29           1.19
```

**If the phenomenon depends on direction** (*anisotropy*): a delivery time may vary faster along a main road than across it. We detect this by computing **directional** variograms (keeping only the pairs oriented in a given direction, within an angular tolerance). If they differ, a single variogram is not suitable.


![Left: variogram of the delivery times without a trend (green, almost hidden under the blue), with an added linear trend (red, which does not level off), and after removing the trend by regression (blue). Right: east-west and north-south directional variograms, compared with the variogram for all directions combined.](figures/ch09-variogram-limits.png)

On the left, the trend left in the data pushes the variogram far above the sill (from 0.84 to 3.29 between 8 and 67 km), whereas removing the trend by regression gives back a curve almost identical to the one without a trend. The regression also recovers the added trend: a slope of 0.042 days per km toward the east, for a true value of 0.04, and an almost zero slope (−0.003) toward the north. On the right, the two directions **do not overlap**: the north-south curve lies above the east-west curve at every distance. Should we see **anisotropy** in this? With real data, we cannot tell right away: directional variograms are computed on narrow angular sectors, hence on **fewer pairs**, and they are noisy. The right approach is to **calibrate** what chance alone produces. Let us summarize the gap by an average ratio $\gamma_{\text{N-S}}/\gamma_{\text{E-W}}$ over the distance bins, then compute the same ratio on 60 simulated **isotropic** datasets (the same process, 60 other seeds).

```text
observed N-S / E-W ratio: 1.243
ratio on 60 isotropic datasets: median 1.020, 10th-90th percentiles 0.908 - 1.167
share of isotropic datasets with a ratio at least as large: 0.050
```

The observed ratio (1.24) is in the upper tail of what chance produces under isotropy (median 1.02; 80% of the datasets between 0.91 and 1.17): about 5% of the isotropic datasets reach or exceed it. So this is a **borderline** case: too marked to be ordinary, not marked enough to conclude. Here we *know*, by construction, that the field is isotropic: the observed gap is an accident of this draw. With real data we would have hesitated, and the cautious answer would be to compare models with and without anisotropy (for example by cross-validation) rather than trust a chart.

> ⚠️ **Four warnings.**
> 1. **Stationarity.** If there is a trend, you must model it (universal kriging: trend by regression and kriged residual) or remove it. Removing a trend by ordinary regression can slightly underestimate the semivariance at large distances (here, the curve of the residuals almost coincides with that of the process without a trend).
> 2. **Anisotropy.** Check it on directional variograms before assuming that a single range is suitable.
> 3. **Extrapolation.** Kriging is an **interpolator**: far from any measurement, or outside the envelope of the measured points, the prediction returns to the mean and the variance rises toward the sill (we have just seen the standard deviation grow with the distance to the nearest measurement). Do not promise a delivery time in an area that no measurement surrounds.
> 4. **Variogram estimated, not known.** The kriging variance assumes that the variogram is **known**. As we saw in the experiment with 30 seeds, it is in fact estimated with great uncertainty: the kriging standard deviation is therefore rather optimistic, which the cross-validation of 9.3.6 confirmed (variance of the standardized residuals of 1.71 instead of 1).

> ✅ **Key takeaways.**
> - The **semivariogram** $\gamma(h)=\frac12\mathbb E[(Z(s+h)-Z(s))^2]$ describes how resemblance fades with distance; for a process with finite variance, $\gamma(h)=C(0)-C(h)$. Its parameters: **nugget** (noise and micro-variations), **sill** (total variance), **range** (decorrelation distance).
> - We estimate $\gamma$ by distance bins (the **empirical variogram**, with the number of pairs), then **fit a valid model** (spherical, exponential, Gaussian) by weighted least squares. The nugget and the range are imprecise, even with 200 points.
> - **Ordinary kriging** is the best linear unbiased predictor: we solve $\begin{pmatrix}\Gamma&\mathbf 1\\\mathbf 1^\top&0\end{pmatrix}\binom{\lambda}{m}=\binom{\gamma_0}{1}$, the prediction is $\lambda^\top z$ and the variance $\lambda^\top\gamma_0+m$.
> - We **validate** it by cross-validation, *refitting the variogram for each fold*, and check the error bars with the standardized residuals and the coverage.
> - Limits: **stationarity** (trend), **anisotropy**, **extrapolation**, and a variogram that is an estimate, not a truth.

> 📒 **Practice.** Workbook, chapter 9: applications 9.4 and 9.5, exercises 9.5, 9.6 and 9.11.


## 9.4 Point processes

> 💡 **Intuition.** So far, the locations were given (the 144 zones, the delivery addresses chosen by the customers) and it was the **value** that was random. Now the **positions** themselves are the phenomenon: where do the shop's customers live? Are they scattered at random, **clustered** in neighborhoods (an ad, word of mouth), or surprisingly **well spaced** (each one choosing an address away from the others)? To answer, we compare what we observe with what **complete randomness** would produce.

### 9.4.1 Complete randomness: the spatial Poisson process

To recognize a departure from randomness, we must first define randomness. A point pattern shows **complete spatial randomness** (CSR) when it is a **homogeneous Poisson process** with intensity $\lambda$ (the average number of points per km²):

1. the number of points in a region $B$ follows a Poisson distribution with mean $\lambda\,|B|$, where $|B|$ is the area of the region;
2. the numbers of points in **disjoint** regions are independent;
3. given the total number of points $n$ in the window, the points are **independent and uniform** over the window.

Property 3 is the most useful in practice: producing a random pattern on a window means drawing $n$ uniform points. CSR is our **null hypothesis**: no attraction or repulsion between points, and the same density everywhere. The two typical departures are **clustering** (points gathered in groups) and **regularity** (points that repel each other, with a minimum distance between them).

Let us produce three patterns in the same $10\times10$ km window (100 km²) around the shop, with 75 to 100 customer addresses each (the number of points in the clustered one is itself random):

- a **random** pattern (CSR) of 100 uniform points;
- a **clustered** pattern, from a **Thomas** process: "centers" (neighborhoods, followers of the same influencer) fall at random, then each center generates a Poisson number of customers, spread around it according to a normal distribution;
- a **regular** pattern, by **sequential inhibition**: we draw uniform points one after another, rejecting those that would fall less than $0.7$ km from a point already accepted.


The generator of the Thomas process shows the clustering mechanism well; the other two, which are simpler, are rebuilt in the workbook (application 9.6).

```python
def thomas_pattern(kappa, mu, sigma, rng):
    """Thomas clusters: Poisson centers (density kappa), mu offspring on average, spread sigma."""
    margin = 3 * sigma                                           # centers are also generated outside the window
    n_centers = rng.poisson(kappa * (SIDE + 2 * margin) ** 2)
    centers = rng.uniform(-margin, SIDE + margin, size=(n_centers, 2))
    nb = rng.poisson(mu, size=n_centers)
    pts = np.repeat(centers, nb, axis=0) + rng.normal(0, sigma, size=(nb.sum(), 2))
    return pts[((pts >= 0) & (pts <= SIDE)).all(axis=1)]         # keep only what falls inside the window
```

We then draw the three patterns (fixed seed) and plot them:

```text
random (CSR)             n = 100 points  (estimated intensity 1.00 per km²)
clustered (Thomas)       n =  75 points  (estimated intensity 0.75 per km²)
regular (inhibition)     n = 100 points  (estimated intensity 1.00 per km²)
figure saved
```

![Three point patterns in a 10 km × 10 km window: complete randomness (left), Thomas clusters (center), regular by inhibition (right).](figures/ch09-point-patterns.png)

The differences are visible to the naked eye: clumps and gaps in the center, very even spacing on the right, and, under complete randomness on the left, a surprising mixture of small groups and gaps: **random does not mean regular**. This is a classic pitfall: we tend to see clustering in a perfectly random pattern, because points that happen to fall close together catch the eye. Hence the need for tests.

### 9.4.2 The quadrat test

The simplest method: divide the window into $m$ equal cells and **count** the points in each cell. Under CSR, given the number $n$ of points, the counts follow a multinomial distribution with equal probabilities: each cell has the same mean $\bar c=n/m$, and we expect a variance close to the mean (a property of the Poisson distribution). We form the Pearson statistic

$$\chi^2=\sum_{k=1}^m\frac{(c_k-\bar c)^2}{\bar c},\qquad\text{approximately }\chi^2_{m-1}\text{ under CSR}$$

(a reasonable approximation when $\bar c$ is at least about 5). Note that it equals $(m-1)$ times the **index of dispersion** $\text{VMR}=s^2/\bar c$ (the variance-to-mean ratio). A **large** value of $\chi^2$ indicates **clustering** (some cells far more populated than others), a **small** value indicates **regularity** (counts that are too even).

> 💡 **Worked by hand.** Four cells containing 1, 1, 1 and 9 points: $\bar c=3$, so $\chi^2=\frac{(-2)^2+(-2)^2+(-2)^2+6^2}{3}=\frac{12+36}{3}=16$ with 3 degrees of freedom: far beyond what chance produces (the critical value at 5% is 7.81). Four cells with 3 points each: $\chi^2=0$, perfect regularity. So the statistic measures how unequal the counts are.

```text
example (1, 1, 1, 9): 16.0 | chi2(3) critical value at 5%: 7.81
                      chi2  df    VMR  p_clustered (large chi2)  p_regular (small chi2)
random (CSR)           8.8  15 0.5867                    0.8877                  0.1123
clustered (Thomas)   143.7  15  9.578                 4.342e-23                       1
regular (inhibition)     4  15 0.2667                    0.9977                0.002263

counts per cell of the clustered pattern (4 x 4):
[[ 1  0  1 11]
 [19  0  0  0]
 [12  2 14  1]
 [ 0  0  0 14]]
```

The test separates the three cases well: the **clustered** pattern has a very high statistic (VMR well above 1, tiny p-value for clustering), the **regular** pattern a very low one (VMR far below 1, very small p-value for regularity) and the **random** pattern an ordinary value.

> ⚠️ **The limits of the quadrat test.** (1) The result depends on the **size of the cells**: a cluster 1 km across can go unnoticed with 5 km cells. It is a test **at a single scale**. (2) It keeps only the counts and throws away the **position** information inside each cell. (3) The $\chi^2$ distribution is only an approximation when the counts are small. The **distance**-based methods that follow do not have these defects.

### 9.4.3 The nearest neighbor: the Clark–Evans index

For each point, let $d_i$ be the distance to its **nearest neighbor**. Under CSR with intensity $\lambda$, the probability that the nearest neighbor of a point is **beyond** the distance $r$ is the probability of finding **no** point in a disk of area $\pi r^2$, that is (a Poisson distribution with mean $\lambda\pi r^2$, evaluated at 0):

$$\mathbb P(d>r)=e^{-\lambda\pi r^2}\quad\Longrightarrow\quad G(r)=\mathbb P(d\le r)=1-e^{-\lambda\pi r^2}.$$

From this we get the mean nearest-neighbor distance, $\mathbb E[d]=\int_0^\infty e^{-\lambda\pi r^2}\,dr=\dfrac{1}{2\sqrt\lambda}$, and its variance, $\operatorname{Var}(d)=\dfrac{4-\pi}{4\pi\lambda}$. The **Clark–Evans index** compares the observed mean distance with that of chance:

$$R=\frac{\bar d_{\text{obs}}}{1/(2\sqrt{\hat\lambda})},\qquad \hat\lambda=\frac nA,$$

with $R=1$ for randomness, $R<1$ for clustering (neighbors are closer than expected) and $R>1$ for regularity. Since $\bar d$ is a mean of $n$ distances (assumed to be roughly independent), we obtain an approximately normal test $z=(\bar d-\mathbb E[d])/\sqrt{\operatorname{Var}(d)/n}$.

> ⚠️ **The edge effect.** This formula assumes an infinite plane. In a **finite window**, a point near the edge has fewer possible neighbors (there is nothing beyond), so its nearest neighbor is farther away on average: $\bar d$ is **overestimated** and $R$ is biased upward, which can lead us to conclude wrongly that the pattern is regular. Donnelly (1978) proposed a correction for a window of perimeter $P$: $\mathbb E[\bar d]=0.5\sqrt{A/n}+(0.0514+0.041/\sqrt n)\,P/n$ and $\operatorname{Var}(\bar d)=0.070\,A/n^2+0.037\,P\sqrt{A/n^5}$. Instead of taking it on trust, **let us check it by simulation**: we simulate 4,000 CSR patterns of 100 points in our window and compare the mean and the standard deviation of $\bar d$ with the two formulas.

```text
                                 mean of d    std dev of d
simulation (4000 CSR patterns)      0.5224          0.0288
naive formula (infinite plane)      0.5000          0.0261
Donnelly formula                    0.5222          0.0291
```

The naive formula underestimates the mean (0.500 versus 0.522 simulated: a gap of a little over 4%) and the standard deviation; Donnelly's matches the simulation closely. Let us apply the Clark–Evans index to the three patterns with both versions, and add a third route that avoids any formula: a **Monte Carlo p-value**. We simulate $B=999$ CSR patterns of the same size in the **same window** and see where our $\bar d$ falls: the edge effect is taken into account automatically, since the simulated patterns suffer from it too.

```text
                       n  mean_d  R (naive)  R (Donnelly)  z (Donnelly)  p (Donnelly)  p (Monte Carlo)
random (CSR)         100  0.5353      1.071         1.025        0.4506        0.6523            0.628
clustered (Thomas)    75  0.2026     0.3509        0.3336        -10.28     8.252e-25            0.002
regular (inhibition) 100   0.829      1.658         1.587         10.53     6.024e-26            0.002
```

The three routes agree for the clustered pattern (R far below 1) and for the regular pattern (R above 1). For the random pattern, the naive R is a little above 1 and might suggest slight regularity: this is the edge bias. Donnelly's correction brings it back close to 1.

**The whole $G$ function.** The Clark–Evans index summarizes all the distances by their mean. We can instead look at the **empirical cumulative distribution function** of the $d_i$, $\hat G(r)=\frac1n\#\{i:d_i\le r\}$, and compare it with the theoretical curve $1-e^{-\lambda\pi r^2}$, together with a **Monte Carlo envelope**: a band that, at each $r$, contains 95% of the curves obtained on simulated CSR patterns. If our curve leaves the band, complete randomness is called into question. A curve $\hat G$ that **rises faster** than chance indicates neighbors closer than expected (clustering); a curve that rises **more slowly** indicates repulsion.

```text
             pattern  share of r outside envelope
        random (CSR)                        0.000
  clustered (Thomas)                        0.741
regular (inhibition)                        0.531
```

![G function (share of points whose nearest neighbor is within r) for the three patterns, with the Monte Carlo envelope (gray band, 499 CSR patterns of the same size) and the theoretical curve for the infinite plane (dashed).](figures/ch09-G-function.png)

The random pattern stays inside the band; the clustered one rises much faster (its neighbors are close); the regular one is **zero** up to the inhibition distance (0.7 km), then rises sharply. Notice that the band is slightly shifted from the theoretical curve: it includes the edge effect. The band, not the dashed curve, is what you should look at.

### 9.4.4 Ripley's $K$ function

The $G$ function looks only at the **first** neighbor, hence at the smallest scale. To study several scales at once, Ripley proposed the $K$ function: $K(r)$ is the **average number of additional points** found within distance $r$ of a typical point, **divided by the intensity** $\lambda$:

$$K(r)=\frac1\lambda\;\mathbb E\big[\#\{\text{other points at distance}\le r\text{ from a typical point}\}\big].$$

Under CSR, the other points are distributed as a Poisson process, independently of the typical point (Slivnyak's property): the average number of other points in a disk of area $\pi r^2$ is $\lambda\pi r^2$, so

$$K_{\text{CSR}}(r)=\pi r^2.$$

In a clustered pattern, a typical point has **more** neighbors than expected at small distances: $K(r)>\pi r^2$. In a regular pattern, it has **fewer**: $K(r)<\pi r^2$. We prefer to plot the "stabilized" version $\;L(r)-r=\sqrt{K(r)/\pi}-r$, which is 0 under CSR and whose variance is roughly constant in $r$. The naive estimator is $\hat K(r)=\dfrac{A}{n(n-1)}\sum_{i\ne j}\mathbf 1\{d_{ij}\le r\}$.

> 💡 **Worked by hand.** Four addresses in the unit window ($A=1$): $(0.1,\ 0.1)$, $(0.2,\ 0.1)$, $(0.8,\ 0.8)$, $(0.85,\ 0.9)$. The first two are $0.1$ apart, the last two $\sqrt{0.05^2+0.1^2}\approx0.112$ apart, and all the other pairs more than $0.9$ apart. For $r=0.2$, there are 2 close pairs, hence 4 ordered pairs $(i,j)$ with $i\ne j$: $\hat K(0.2)=\frac{1}{4\times3}\times4=0.333$, whereas $\pi r^2=0.126$: the pattern is clearly clustered at this scale.

> ⚠️ **The edge effect, again.** A point close to the edge has part of its disk outside the window: we automatically see fewer neighbors there, and the naive estimator **underestimates** $K$ at large distances. The simplest correction is the **border method** (*reduced sample*): for a distance $r$, we count only around the points located at least $r$ from the edge (their disks lie entirely inside the window), that is, $n_r$ points:
> $$\hat K(r)=\frac{A}{(n-1)\,n_r}\sum_{i:\,b_i\ge r}\#\{j\ne i:\ d_{ij}\le r\},$$
> where $b_i$ is the distance from $i$ to the edge. It is almost unbiased, at the cost of losing data as $r$ grows: so we limit $r$ to about a quarter of the side of the window.

```text
K(0.2) of the hand example: 0.3333 | pi r^2 = 0.1257
at r = 2 km  ->  pi r^2 = 12.57 | mean without correction: 10.42 | mean with correction: 12.30
```

Without correction, the estimator clearly underestimates $K$ at 2 km: 10.4 on average instead of $\pi r^2=12.6$, which is 17% too low. With the border method, we get 12.3: a gap of only 2%. On to the application: we compare the curve $\hat L(r)-r$ of each pattern with an envelope obtained from 499 CSR patterns of the same size. For a **global** test (rather than a "pointwise" one), we use the statistic $T=\max_r|\hat L(r)-r|$, compared with its distribution under CSR.

```text
             pattern  observed T  simulated T (median)  global p (Monte Carlo)  mean L-r
        random (CSR)       0.092                0.1002                   0.672  -0.03473
  clustered (Thomas)       1.095                 0.133                   0.002    0.7666
regular (inhibition)         0.7                0.1023                   0.002   -0.2289
```

![Ripley's L(r) − r function for the three patterns, with the Monte Carlo envelope (gray band) obtained from 499 random patterns of the same size. Above 0: clustering; below: regularity.](figures/ch09-ripley.png)

Here is how to read it. The **random** pattern stays inside the band at all distances, and its global p-value is ordinary. The **clustered** pattern lies far above the band over the whole range, with a characteristic shape: the gap widens up to a **maximum around 1 km**, a scale of a few times the spread $\sigma=0.4$ km of the clusters, then shrinks as the disk of radius $r$ reaches beyond the cluster into sparser areas, where neighbors are no longer "in excess". The **regular** pattern is below the band at small distances, with a **minimum exactly at the inhibition distance** (0.7 km). This is no coincidence: as long as $r<0.7$ km, no pair of points is within $r$, so $\hat K(r)=0$ and $L(r)-r=-r$ (the descending line in the figure); beyond 0.7 km, neighbors appear and the curve climbs back toward the band.

> ⚠️ **Pointwise envelope ≠ global test.** A 95% band *at each $r$* is exceeded somewhere with a probability well above 5% if we look at many distances (this is the same problem as multiple testing). To **conclude**, use the **global** p-value of the statistic $T$; the band is there to **show** at which scales the departure occurs.

### 9.4.5 Beware: clustering or varying density?

Everything so far assumes that the **intensity is homogeneous**. This is the main pitfall of point processes. Imagine that customers tend to live near the shop, at the center of the window, because housing is denser there. Even if each of them chose an address **without regard to the others** (no interaction), the pattern will look clustered: many points in the center, few on the outskirts. The $K$ function does not distinguish **clustering** (points attract each other) from an **intensity that varies** (points pile up where the density is high).

```text
pattern with varying density, WITHOUT interaction: T = 0.687 | global CSR p = 0.002
counts per cell (4 x 4):
[[ 3  8  2  1]
 [ 4 13 15  7]
 [ 5 10 11  6]
 [ 1  8  5  1]]
```

![Left: 100 addresses independent of one another, but with a density that decreases from the center to the edges. Right: the function L(r) − r leaves the envelope of complete randomness, even though there is no interaction between the points.](figures/ch09-inhomogeneous.png)

The test rejects complete randomness although **no point attracts the others**. The apparent clustering is entirely due to the variation in density. The remedy is to compare not with a homogeneous CSR but with an **inhomogeneous Poisson process** with estimated intensity $\hat\lambda(s)$ (by kernel smoothing, for example), and to use the **inhomogeneous $K$** function of Baddeley, Møller and Waagepetersen. It is not covered in this chapter (we have not implemented it); remember the principle: **we can speak of clustering between points only after accounting for the varying density**. This distinction between a *first-order effect* (the intensity) and a *second-order effect* (the interaction) is at the heart of point pattern modeling.

> 💡 **Back to the owner's question.** To know whether local customers are **really** clustered around the shop, the owner cannot rely on a $K$ test alone: the first question is whether the population density varies, that is, whether residents themselves are more numerous near the shop. A customer pattern that simply reproduces the distribution of the **population** says nothing about customer behavior. The useful comparison is with residents who are **not customers** (a "control" pattern) or with a population density map.

> ✅ **Key takeaways.**
> - A **point pattern** is a phenomenon whose **positions** are random. The reference is **complete spatial randomness**: a homogeneous Poisson process (Poisson counts, independence between disjoint regions, uniform points given their number).
> - **Quadrats**: $\chi^2=\sum(c_k-\bar c)^2/\bar c$ (approximately $\chi^2_{m-1}$); simple, but depends on the size of the cells.
> - **Nearest neighbor**: $G(r)=1-e^{-\lambda\pi r^2}$ under CSR, $\mathbb E[d]=1/(2\sqrt\lambda)$; Clark–Evans index $R<1$ for clustering, $R>1$ for regularity. A finite window biases $R$ (**edge effect**): correct it (Donnelly) or, better, use a **Monte Carlo p-value** in the same window.
> - **Ripley's $K$ function**: $K_{\text{CSR}}(r)=\pi r^2$; $L(r)-r$ above 0 for clustering, below for regularity; an **edge correction** is essential; use a **global** test, not a pointwise band.
> - **A varying intensity mimics clustering**: before concluding that there is an interaction, account for the density.

> 📒 **Practice.** Workbook, chapter 9: applications 9.6 and 9.7, exercises 9.10 and 9.12.


## Chapter 9 summary

You can now:

- distinguish the **three families** of spatial data (geostatistical, areal, point patterns) by asking *what is random?*;
- locate a point and **measure a distance** correctly (haversine, local projection), and draw an honest map without a base map;
- **define a neighborhood** with a weight matrix, measure **autocorrelation** with **Moran's I** and **Geary's C**, test them by **permutations**, and locate the islands with local indicators (LISA) while **correcting** for multiple testing;
- explain why ignoring autocorrelation leads you to **reject wrongly** (46% of false positives instead of 5% in our simulation), and test for it on the **residuals** of a model;
- estimate and fit a **variogram** (nugget, sill, range), know its uncertainties, and **predict by kriging** with an error variance, validating by **cross-validation**;
- study a **point pattern** with quadrats, nearest neighbors and **Ripley's $K$ function**, with a **Monte Carlo envelope** and an **edge correction**.

This chapter has also gathered the **limits** that come back at every step:

| Limit | Where it appears | Precaution |
|---|---|---|
| **Edge effect** | nearest neighbor (bias of $R$), $K$ function, local indicators | correction (Donnelly, border method), Monte Carlo envelope in the same window, examine the edges separately |
| **Modifiable areal unit problem** | correlations and indices computed on zones | state the partition, try several scales, do not carry conclusions over to individuals |
| **Non-stationarity** | variogram, kriging | remove or model the trend (universal kriging) |
| **Anisotropy** | variogram | directional variograms, **calibrated** by simulation |
| **Varying density** | $K$ function | inhomogeneous $K$; do not confuse first and second order |
| **Variogram estimated, not known** | kriging error bars | cross-validation with refitting, caution with the intervals |

> ✅ **If you remember only one idea.** *Space is not just one more column in the table: it changes the nature of the information.* Neighboring observations are not independent, so: define the neighborhood, measure the dependence, check it in the residuals, and give your results an honest uncertainty.

> 🧭 **Going further** (beyond this chapter): spatial regression models (*spatial lag* and *spatial error*, by maximum likelihood), universal kriging and cokriging, Bayesian geostatistical models, the inhomogeneous $K$ function and log-Gaussian Cox models for point patterns, spatio-temporal statistics. These extensions rest on exactly the three ideas you have just practiced: a **neighborhood**, a **dependence function** and a **comparison with a well-defined randomness**.

> 📒 **Practice.** Workbook, chapter 9: applications 9.1 to 9.7 and exercises 9.1 to 9.12.
