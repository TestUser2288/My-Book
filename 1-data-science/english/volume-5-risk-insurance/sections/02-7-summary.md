## Chapter 2 summary

You can now:

- **decompose** the cost of a contract into a frequency and a severity, estimate a frequency **on the exposure** (and not on the number of contracts), recognize **overdispersion** and model it with a negative binomial (Poisson–Gamma);
- **describe** asymmetric amounts (Gamma for the body, generalized Pareto for the tail), measure the weight of large claims, **cap** them and pool their cost, and rebuild the **annual claims cost** of a portfolio with the collective risk model;
- **build a tariff**: pure premium $=E[N\mid x]\,E[X\mid x]$ with two GLMs (or one Tweedie), loadings $(\pi+F)/(1-\tau-m)$, readable relativities, then **validate it out of time** (ordered Lorenz curve, Gini and its interval, reading by tenths) and measure the price of a tariff that is too coarse (**adverse selection**);
- **set reserves** with a triangle and the *chain ladder*, choose a **tail**, and **judge** a reserve **in hindsight** against the actual payments;
- (optional) read the **deviance** and the tests of a GLM, choose the shape of the variables, **regularize**, balance experience and prior with Bühlmann–Straub **credibility**, compare a GLM with boosting;
- (optional) estimate a reserve **with its uncertainty** (Bornhuetter–Ferguson, Cape Cod, Mack, ODP bootstrap), diagnose a **calendar shock** with the residuals by diagonal;
- (optional) analyze a **health** portfolio: concentration of costs, adverse selection and moral hazard, morbidity table, risk pooling.

The following table sums up **what we measured**, with the programmed truth when we know it:

| Question | Measured result | Truth or reference |
|---|---|---|
| Annual frequency (auto) | 6.61% | about 6.5% |
| Heterogeneity $\alpha$ (negative binomial) | 0.47 ± 0.09 | 0.4 |
| Share of the cost due to claims > \$100,000 | 53% for 1.6% of the claims | programmed Pareto tail |
| 99.5% quantile of the annual claims cost | \$23.9M (mean \$17.1M) | plausible floor |
| Gini of the full tariff, 2024 | 0.18 (flat: 0.02) | noise of a random tariff: ± 0.04 |
| Loss ratio of a flat tariff after adverse selection | 114% | 97% before |
| Liability reserve by chain ladder, without tail | \$230.2M | actual: \$242.1M |
| Liability reserve by chain ladder, with extrapolated tail | \$249.3M | actual: \$242.1M |
| Mack's error on the total reserve (liability) | \$5.4M | the actual error is much larger |
| Property reserve (quick development) | \$31.9M | actual: \$32.3M |
| "Premium" level against "basic" (health) | raw ×2.1, adjusted ×1.48 | selection and moral hazard in equal parts |

Three ideas reach beyond this chapter. **First, the quality of an insurance model is decided in the tails and the assumptions**, not in the likelihood: the annual claims cost depends on a few claims, the reserve on the tail of the triangle. **Second, a risk figure always comes with its uncertainty and an out-of-time validation**: a Gini without an interval, a reserve without a prediction error, a 99.5% quantile without a word about its fragility are not results. **Finally, a tariff and a reserve are decisions**: they commit money, create subsidies between policyholders, expose the insurer to adverse selection, and their "right" value is known only years later.

> 📒 **Practice.** Workbook, chapter 2: applications 2.1 to 2.9 (counting and exposure, negative binomial, Pareto tail, collective risk model, frequency and severity GLMs, validation and adverse selection, chain ladder, Bornhuetter–Ferguson/Mack/bootstrap, health) and exercises 2.1 to 2.14.

Chapter 3 takes up the **annual claims cost** and its tails from another angle: that of **risk measures** (value at risk, expected loss beyond the threshold) and **stress tests**, which serve a bank just as well as a mutual insurer.
