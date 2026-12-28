## Chapter 5 summary

You can now:

- **go from deaths to rates and probabilities**: $m_x=D_x/E_x$ (Poisson estimator, relative precision $1/\sqrt{D}$), $q_x=1-e^{-m_x}$, and build a **table** ($\ell_x$, $d_x$, $L_x$, $e_x$); tell a **period table** from a **cohort table**, and say why the former underestimates lifetimes when mortality is falling;
- **smooth and extend** a table with the **Gompertz–Makeham** law (mortality doubles every $\ln 2/c$ years), knowing that extrapolation is an assumption;
- **measure selection** with an **actual-to-expected ratio** and its exact Poisson interval (0.765 with [0.713, 0.818] on this portfolio, for a programmed value of 0.75), and know that cutting too finely produces nothing but noise;
- **discount** uncertain cash flows: death benefit $A_x$, life annuity $\ddot a_x$, relation $A_x=1-d\,\ddot a_x$, **pure premium** from the equivalence principle, prospective and retrospective **policy reserve**, Thiele's recursion;
- **measure the sensitivity** of a contract to the table and to the technical rate, and understand that **falling mortality helps death contracts and hurts annuities**;
- **fit a Lee–Carter model** ($\ln m_{x,t}=a_x+b_xk_t$) by SVD, readjust $k_t$, **project** $k_t$ with a random walk with drift, **validate it out of time**, and recognize what inflates the estimated standard deviation (transitory shocks, estimation error);
- **put a number on longevity risk**: cost of an annuity under the period table or the cohort table, 99.5% quantile, and the difference between **individual risk** (which can be pooled) and **trend risk** (which cannot).

The next table sums up **what we measured** on the women of the simulated population (simulated data, technical rate of 2% taken for illustration):

| Question | Result |
|---|---|
| Life expectancy at birth / at age 65, 2019 table | 74.39 years / 14.45 years |
| Years lived from 60 to 100 (counting years begun): 1980 period, 1920 cohort, 2019 period | 15.90 / 16.71 / 18.71 |
| Mortality of the insured relative to the population (A/E) | 0.765 |
| Annual premium for \$1,000: 20-year term at age 40 | \$4.59 |
| Cost of an annuity of \$1 per year at age 65: period, projected cohort | \$12.65, \$13.03 |
| Annuity at age 65: effect of mortality 20% lower | +9.1% |
| Drift of $k_t$, estimated / true | -1.286 / -1.2 |
| Life expectancy at age 65 in 2049 (projected median) | 16.17 years |

The common thread of the chapter fits in one sentence: **a life table is an assumption about the future disguised as a table of figures**. We can estimate the level of mortality with remarkable precision (a population of several million people), but the price of a long-term contract depends on **the trend**, which no observation guarantees, and the resulting risk cannot be diversified away. Chapter 6 presents the transfer of such a risk (reinsurance) and chapter 7 the way an insurer adjusts its investments to its commitments.

> 📒 **Practice.** Workbook, chapter 5: applications 5.1 to 5.8 (period table, smoothing and graduation, actual-to-expected ratio, actuarial values, reserves, Lee–Carter, longevity risk, out-of-time validation) and exercises 5.1 to 5.12.
