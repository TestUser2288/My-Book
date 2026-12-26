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
