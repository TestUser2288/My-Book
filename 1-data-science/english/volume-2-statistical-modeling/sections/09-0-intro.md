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
